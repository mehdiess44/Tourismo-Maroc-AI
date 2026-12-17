from functools import lru_cache
from hashlib import file_digest
from math import isfinite
from io import BytesIO
import os
from pathlib import Path
from threading import Lock

from PIL import Image, ImageOps

from tourismo.store import ARTIFACTS, read_json
from tourismo.vision_candidate import load_candidate
from tourismo.vision_fusion import fuse, normalize_embedding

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
    from PIL import Image

    shape = (config["size"], config["size"])
    if config.get("preprocess_mode") == "contain":
        resized = ImageOps.contain(image, shape, method=Image.Resampling.BICUBIC)
        fill = tuple(round(255 * value) for value in config["mean"])
        canvas = Image.new("RGB", shape, fill)
        canvas.paste(resized, ((shape[0] - resized.width) // 2, (shape[1] - resized.height) // 2))
        image = canvas
    pixels = np.asarray(ImageOps.fit(image, shape, method=Image.Resampling.BICUBIC), dtype="float32") / 255
    values = (pixels - np.asarray(config["mean"], dtype="float32")) / np.asarray(config["std"], dtype="float32")
    return values.transpose(2, 0, 1)[None]


def clip_embedding(image, config, session):
    inputs = session.get_inputs()[0].name
    first = normalize_embedding(session.run(["image_embeds"], {inputs: preprocess(image, config)})[0].ravel())
    if config.get("embedding_mode") != "multi_view":
        return first
    second = normalize_embedding(session.run(["image_embeds"], {inputs: preprocess(
        image, dict(config, preprocess_mode="contain"))})[0].ravel())
    return normalize_embedding(first + second)


def scores(image, config, session):
    import numpy as np

    if config.get("method") == "ridge_clip_v2":
        vector64 = clip_embedding(image, config, session).astype("float64")
        model = config["ridge"]
        return {"ridge": (vector64 - np.asarray(model["mean"], dtype="float64")) @ np.asarray(model["coef"], dtype="float64") + np.asarray(model["target_mean"], dtype="float64"),
                "clip": np.asarray(config["clip_gallery"], dtype="float64") @ vector64}
    output = session.run(None, {session.get_inputs()[0].name: preprocess(image, config)})[0].ravel()
    if config["method"] == "clip":
        return np.asarray(config["gallery"], dtype="float32") @ normalize_embedding(output)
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
    if config.get("method") == "ridge_clip_v2":
        import numpy as np
        labels = config["class_labels"]
        ridge = np.asarray(values["ridge"], dtype="float64").ravel()
        clip_values = np.asarray(values["clip"], dtype="float64").ravel()
        if len(ridge) != len(labels) or not np.isfinite(ridge).all() or not np.isfinite(clip_values).all():
            raise ValueError("Scores Ridge/CLIP invalides.")
        eligible_labels = [(label, float(ridge[i])) for i, label in enumerate(labels) if label in eligible]
        ordered = sorted(eligible_labels, key=lambda pair: (-pair[1], pair[0]))
        if not ordered:
            return {"status": "uncertain", "candidates": []}
        label, value = ordered[0]
        gap = value - ordered[1][1] if len(ordered) > 1 else float("inf")
        clip_labels = config["clip_reference_labels"]
        clip_by_class = {}
        for ref_label, sim in zip(clip_labels, clip_values, strict=True):
            if ref_label in eligible:
                clip_by_class[ref_label] = max(clip_by_class.get(ref_label, float("-inf")), float(sim))
        score = value
        if config.get("fusion_weight") is not None:
            clip_by_class = {key: val for key, val in clip_by_class.items() if key in eligible}
            active = [label for label in labels if label in eligible]
            ridge_by_class = dict(ordered)
            ordered_clip = np.asarray([clip_by_class.get(label, float("nan")) for label in active], dtype="float64")
            ordered_ridge = np.asarray([ridge_by_class[label] for label in active], dtype="float64")
            if not np.isfinite(ordered_clip).all():
                raise ValueError("Similarité CLIP manquante.")
            fused = fuse(ordered_ridge, ordered_clip, config["fusion_weight"])
            fused_order = sorted(zip(active, fused), key=lambda pair: (-pair[1], pair[0]))
            label, score = fused_order[0]
            gap = score - fused_order[1][1] if len(fused_order) > 1 else float("inf")
        cutoff = config["thresholds"][kind]["score"] if config.get("fusion_weight") is not None else config["thresholds"][kind]["ridge"]
        if threshold is not None: cutoff = threshold
        margin = config["thresholds"][kind]["margin"]
        similarity = config["thresholds"][kind]["clip_similarity"]
        epsilon = 1e-7
        if len(ordered) > 1 and gap <= epsilon:
            return {"status": "uncertain", "candidates": []}
        if score + epsilon >= cutoff and gap + epsilon >= margin and clip_by_class.get(label, float("-inf")) + epsilon >= similarity:
            return {"status": "candidate", "candidates": [{"id": label, "score": score, "rank": 1}]}
        return {"status": "uncertain", "candidates": []}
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


def active_candidate(model_version):
    configured = os.getenv("TOURISMO_VISION_CANDIDATE")
    if not configured:
        return None, {}
    return load_candidate(Path(configured).resolve(), model_version.removeprefix("sha256:"))


def recognize(image, kind, eligible):
    with inference_lock:
        try:
            base, session = load_model()
            model_version = base.get("model_version")
            candidate, identity = active_candidate(model_version) if kind == "monument" else (None, {})
            config = candidate if candidate is not None else base
            result = rank(scores(image, config, session), config, kind, eligible)
            return dict(result, model_version=model_version, **identity)
        except Exception:
            if hasattr(load_model, "cache_clear"):
                load_model.cache_clear()
            result = {"status": "unavailable", "model_version": None, "candidates": []}
            if kind == "monument" and os.getenv("TOURISMO_VISION_CANDIDATE"):
                result["detail"] = "Candidat de reconnaissance indisponible. Vérifiez la configuration et son verrou."
            return result
