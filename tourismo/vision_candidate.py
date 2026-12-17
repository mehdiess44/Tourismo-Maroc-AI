"""Verify the optional monument classifier and expose its identity."""
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from tourismo.store import DATA, ROOT, read_json


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def code_digest(path):
    return sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


@lru_cache(maxsize=4)
def load_candidate(path, model_sha256):
    path = Path(path)
    raw = path.read_bytes()
    config = json.loads(raw)
    lock = read_json(path.with_suffix(".lock.json"))
    actual = sha256(raw).hexdigest()
    expected = lock.get("candidate_config_sha256") or lock.get("candidate_gallery_sha256")
    model = lock.get("onnx_model_sha256") or lock.get("model_sha256")
    manifest = ROOT / lock.get("manifest_path", "data/vision-final/manifest.json")
    if expected != actual or model_sha256 != model or digest(manifest) != lock.get("manifest_sha256"):
        raise ValueError("Empreinte du candidat, de CLIP ou du manifeste incorrecte.")
    if "code_sha256" in lock:
        for part in ("tourismo/vision.py", "tourismo/vision_candidate.py", "tourismo/vision_fusion.py"):
            if code_digest(ROOT / part) != lock["code_sha256"].get(part):
                raise ValueError("Le runtime ne correspond pas au verrou du candidat.")
    catalog_labels = {row["id"] for row in read_json(DATA / "catalog.json") if row["kind"] == "monument"}
    method = config.get("method")
    if method == "ridge_clip_v2":
        labels = config["class_labels"]
        references = config["clip_reference_labels"]
        vectors = np.asarray(config["clip_gallery"])
        model_data = config["ridge"]
        dimensions = {"coef": (512, len(labels)), "mean": (512,), "target_mean": (len(labels),)}
        if len(labels) != len(catalog_labels) or set(labels) != catalog_labels or model_data["labels"] != labels:
            raise ValueError("Classificateur incomplet.")
        for field, shape in dimensions.items():
            value = np.asarray(model_data[field])
            if value.shape != shape or not np.isfinite(value).all():
                raise ValueError("Coefficients Ridge invalides.")
        cutoffs = config["thresholds"]["monument"]
        weight = config["fusion_weight"]
        if (not 0 <= weight <= 1 or cutoffs["margin"] < 0 or
                not np.isfinite([cutoffs[k] for k in ("score", "margin", "clip_similarity")]).all()):
            raise ValueError("Seuils de vision invalides.")
        classifier, score_type = "ridge_clip_fusion", "standardized_fusion"
    elif method == "clip" and config.get("ranking") == "top2":
        references = config["labels"]
        vectors = np.asarray(config["gallery"])
        if not np.isfinite([config["thresholds"]["monument"], config["margins"]["monument"]]).all():
            raise ValueError("Seuils de vision invalides.")
        classifier, score_type = "clip_top2", "cosine_top2_mean"
    else:
        raise ValueError("Classificateur de monument non pris en charge.")
    if config.get("embedding_mode", "single") not in ("single", "multi_view"):
        raise ValueError("Mode de prétraitement inconnu.")
    if (set(references) != catalog_labels or vectors.shape != (len(references), 512) or
            not np.isfinite(vectors).all() or not np.allclose(np.linalg.norm(vectors, axis=1), 1, atol=1e-4) or
            config["size"] != 224 or np.shape(config["mean"]) != (3,) or np.shape(config["std"]) != (3,) or
            not np.isfinite(config["mean"]).all() or not np.isfinite(config["std"]).all() or
            not np.all(np.asarray(config["std"]) > 0)):
        raise ValueError("Galerie visuelle invalide.")
    return config, {"candidate_version": "sha256:" + actual, "classifier": classifier,
                    "score_type": score_type}
