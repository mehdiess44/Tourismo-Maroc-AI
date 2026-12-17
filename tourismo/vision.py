from functools import lru_cache
from hashlib import file_digest
from math import isfinite
from io import BytesIO
import os
from pathlib import Path
from threading import Lock

from PIL import Image, ImageOps

from tourismo.store import ARTIFACTS, read_json

MAX_BYTES = 5 * 1024 * 1024
MAX_PIXELS = 16_000_000
inference_lock = Lock()


def decode(content):
    if len(content) > MAX_BYTES:
        raise ValueError("La photo dépasse 5 Mio.")
    try:
        with Image.open(BytesIO(content)) as image:
            if image.format not in {"JPEG", "PNG", "WEBP"} or image.width * image.height > MAX_PIXELS:
                raise ValueError("Utilisez une photo JPEG, PNG ou WebP de 16 mégapixels maximum.")
            return ImageOps.exif_transpose(image).convert("RGB")
    except (OSError, SyntaxError, Image.DecompressionBombError) as error:
        raise ValueError("Impossible de lire cette photo.") from error


@lru_cache(maxsize=1)
def load_model():
    config = read_json(ARTIFACTS / "vision.json")
    if not config:
        raise ValueError("Galerie visuelle vide.")
    model_path = ARTIFACTS / "vision.onnx"
    with model_path.open("rb") as stream:
        config["model_version"] = "sha256:" + file_digest(stream, "sha256").hexdigest()
    import onnxruntime

    options = onnxruntime.SessionOptions()
    options.intra_op_num_threads = 2
    options.inter_op_num_threads = 1
    session = onnxruntime.InferenceSession(
        str(model_path), sess_options=options,
        providers=["CPUExecutionProvider"],
    )
    return config, session


def preprocess(image, config):
    import numpy as np

    shape = (config["size"], config["size"])
    pixels = np.asarray(ImageOps.fit(image, shape, method=Image.Resampling.BICUBIC), dtype="float32") / 255
    values = (pixels - np.asarray(config["mean"], dtype="float32")) / np.asarray(config["std"], dtype="float32")
    return values.transpose(2, 0, 1)[None]


def scores(image, config, session):
    import numpy as np

    output = session.run(None, {session.get_inputs()[0].name: preprocess(image, config)})[0].ravel()
    if config["method"] == "clip":
        vector = output / max(np.linalg.norm(output), 1e-12)
        return np.asarray(config["gallery"], dtype="float32") @ vector
    return output


def distinct_scores(values, config, eligible):
    best = {}
    for identifier, value in zip(config["labels"], values, strict=True):
        if not isfinite(value):
            raise ValueError("Similarité invalide.")
        if identifier in eligible:
            best[identifier] = max(best.get(identifier, float("-inf")), float(value))
    return sorted(best.items(), key=lambda pair: (-pair[1], pair[0]))


def rank(values, config, kind, eligible, threshold=None):
    ordered = distinct_scores(values, config, eligible)
    cutoff = config["thresholds"].get(kind) if threshold is None else threshold
    margin = config.get("margins", {}).get(kind, 0.01)
    if config.get("ranking") == "top2":
        import numpy as np
        refs = np.asarray(values, dtype="float32")
        labels = config["labels"]
        grouped = {}
        for label, value in zip(labels, refs, strict=True):
            if label in eligible:
                grouped.setdefault(label, []).append(float(value))
        ordered = sorted(((label, sum(sorted(v, reverse=True)[:2]) / min(2, len(v)))
                          for label, v in grouped.items()), key=lambda pair: (-pair[1], pair[0]))
    if ordered and cutoff is not None:
        key, score = ordered[0]
        # Similarities are float32; tolerate representation noise at a frozen
        # boundary while preserving the actual score and threshold semantics.
        epsilon = 1e-7
        if score + epsilon >= cutoff and (len(ordered) == 1 or score - ordered[1][1] + epsilon >= max(margin, 1e-12)):
            return {"status": "candidate", "candidates": [{"id": key, "score": score, "rank": 1}]}
    return {"status": "uncertain", "candidates": []}


def recognize(image, kind, eligible):
    with inference_lock:
        try:
            config, session = load_model()
            model_version = config.get("model_version")
            configured = os.getenv("TOURISMO_VISION_CANDIDATE")
            candidate_gallery = Path(configured) if configured else None
            if candidate_gallery is not None and candidate_gallery.is_file():
                candidate = read_json(candidate_gallery)
                candidate["model_version"] = model_version or candidate.get("model_version")
                config = candidate
            result = rank(scores(image, config, session), config, kind, eligible)
            result["model_version"] = config.get("model_version")
            return result
        except Exception:
            if hasattr(load_model, "cache_clear"):
                load_model.cache_clear()
            return {"status": "unavailable", "model_version": None, "candidates": []}
