"""Train and compare eight-site candidates on train and validation only."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import importlib.metadata
import json
import math
from pathlib import Path

import numpy as np

from scripts.audit_phase2c_reserve import DATA, IMAGES, ROOT, read, save
from scripts.compare_vision import digest, image, session
from scripts.ridge_clip_v2 import ALPHAS, fit_ridge, grouped_folds, macro_f1, predict
from scripts.ridge_clip_v2_augment import VARIANTS, augment
from scripts.vision_calibration import calibrate, summarize
from tourismo.store import ARTIFACTS, ROOT as REPO
from tourismo.vision import clip_embedding
from tourismo.vision_fusion import fuse, normalize_embedding

BASE = REPO / "configs/vision-meknes-ridge-v2.json"
WEIGHTS = (.50, .75, .90)
MODES = ("reserve", "group", "prototypes", "multi_view")


def embeddings(rows, n_views, config, runtime):
    if any(row["partition"] == "test" for row in rows):
        raise ValueError("The historical test partition is sealed.")
    cache = ROOT / "embeddings"
    cache.mkdir(parents=True, exist_ok=True)
    fingerprint = {
        "model": digest(ARTIFACTS / "vision.onnx"),
        "preprocess": {key: config.get(key) for key in ("size", "mean", "std", "embedding_mode")},
        "code": [digest(REPO / path) for path in (
            "tourismo/vision.py", "tourismo/vision_fusion.py", "scripts/ridge_clip_v2_augment.py")],
        "versions": {name: importlib.metadata.version(name) for name in ("numpy", "pillow", "onnxruntime")},
        "transforms": list(VARIANTS[:n_views-1]),
    }
    arrays = []
    for row in rows:
        source = IMAGES / (row["id"] + ".jpg")
        if digest(source) != row["sha256"]:
            raise ValueError(row["id"])
        key = sha256(json.dumps(dict(fingerprint, id=row["id"], photo=row["sha256"]),
                                sort_keys=True).encode()).hexdigest()
        path = cache / (key + ".npy")
        if path.exists():
            values = np.load(path, allow_pickle=False)
        else:
            photo = image(IMAGES, row)
            views = [photo] + [augment(photo, name) for name in VARIANTS[:n_views-1]]
            values = np.stack([clip_embedding(view, config, runtime) for view in views])
            tmp = path.with_suffix(".tmp")
            with tmp.open("wb") as stream:
                np.save(stream, values, allow_pickle=False)
            tmp.replace(path)
        if values.shape != (n_views, 512) or not np.isfinite(values).all() or not np.allclose(
            np.linalg.norm(values, axis=1), 1, atol=1e-4
        ):
            raise ValueError(f"Invalid embedding {row['id']}")
        arrays.append(values)
    return np.stack(arrays).astype(np.float64)


def author_weights(rows):
    groups = Counter((r["label"], r["group"]) for r in rows)
    groups_per_label = Counter(label for label, _ in groups)
    return np.array([1 / (groups_per_label[r["label"]] * groups[r["label"], r["group"]]) for r in rows])


def grouped_ridge(rows, vectors, y, labels, weighted):
    folds = grouped_folds(rows)
    n_views = vectors.shape[1]
    trials = []
    for alpha in ALPHAS:
        predictions = np.full(len(y), -1)
        by_fold = []
        for fold in sorted(set(folds)):
            train, hold = folds != fold, folds == fold
            per_original = author_weights([r for r, keep in zip(rows, train) if keep]) if weighted else None
            fitted = fit_ridge(vectors[train].reshape(-1, 512), np.repeat(y[train], n_views), alpha, labels,
                               None if per_original is None else np.repeat(per_original / n_views, n_views))
            predictions[hold] = predict(fitted, vectors[hold, 0]).argmax(axis=1)
            by_fold.append(dict(fold=int(fold), observations=int(hold.sum()),
                                groups=len({r["group"] for r, keep in zip(rows, hold) if keep}),
                                macro_f1=macro_f1(y[hold], predictions[hold], len(labels))))
        trials.append(dict(alpha=alpha, macro_f1=macro_f1(y, predictions, len(labels)),
                           accuracy=float(np.mean(y == predictions)), folds=by_fold))
    best = max(trials, key=lambda trial: (trial["macro_f1"], trial["accuracy"], -trial["alpha"]))
    weights = np.repeat(author_weights(rows) / n_views, n_views) if weighted else None
    return fit_ridge(vectors.reshape(-1, 512), np.repeat(y, n_views), best["alpha"], labels, weights), best, trials


def prototypes(rows, vectors, labels):
    gallery, names = [], []
    for label in labels:
        groups = sorted({r["group"] for r in rows if r["label"] == label})
        centers = np.stack([normalize_embedding(vectors[
            [r["label"] == label and r["group"] == g for r in rows]].mean(axis=0)) for g in groups])
        if len(centers) < 2:
            anchors = centers
        else:
            similarity = centers @ centers.T
            first, second = np.unravel_index(similarity.argmin(), similarity.shape)
            anchors = centers[[first, second]]
            for _ in range(8):
                assignment = (centers @ anchors.T).argmax(axis=1)
                if len(set(assignment)) < 2:
                    anchors = normalize_embedding(centers.mean(axis=0))[None]
                    break
                updated = np.stack([normalize_embedding(centers[assignment == i].mean(axis=0)) for i in range(2)])
                if np.allclose(anchors, updated, atol=1e-12):
                    break
                anchors = updated
        gallery.extend(anchors)
        names.extend([label] * len(anchors))
    return np.stack(gallery), names


def similarity_by_class(vectors, gallery, names, labels):
    sim = vectors @ np.asarray(gallery).T
    return np.column_stack([sim[:, np.asarray(names) == label].max(axis=1) for label in labels])


def evaluate_config(config, vectors, truth, labels):
    sim = similarity_by_class(vectors, config["clip_gallery"], config["clip_reference_labels"], labels)
    ridge = config["ridge"]
    scores = fuse(predict({k: np.asarray(v) for k, v in ridge.items() if k not in ("labels", "alpha")}, vectors),
                  sim, config["fusion_weight"])
    order = np.argsort(-scores, axis=1, kind="stable")
    index = np.arange(len(truth))
    cutoffs = config["thresholds"]["monument"]
    pred, top, gap = order[:, 0], scores[index, order[:, 0]], scores[index, order[:, 0]] - scores[index, order[:, 1]]
    sim_win = sim[index, pred]
    accepted = ((top + 1e-7 >= cutoffs["score"]) & (gap > 1e-7) &
                (gap + 1e-7 >= cutoffs["margin"]) & (sim_win + 1e-7 >= cutoffs["clip_similarity"]))
    metrics = summarize(accepted, pred, truth, labels, list(cutoffs.values()))
    metrics["top1"] = float(np.mean(pred[truth >= 0] == truth[truth >= 0]))
    return metrics, [labels[k] if a else None for k, a in zip(pred, accepted)]


def selection_key(metrics):
    return (metrics["unknown_false_accepts"] == 0, metrics["wrong_known_answers"] == 0,
            metrics["min_class_coverage"], metrics["macro_f1"], metrics["known_coverage"])


def experiment(mode, reference, train, val, runtime, vectors, val_vectors):
    labels = reference["class_labels"]
    y = np.array([labels.index(r["label"]) for r in train])
    truth = np.array([labels.index(r["label"]) if r["label"] else -1 for r in val])
    fitted, cv, trials = grouped_ridge(train, vectors, y, labels, mode != "reserve")
    if mode in ("prototypes", "multi_view"):
        gallery, names = prototypes(train, vectors[:, 0], labels)
    else:
        gallery, names = vectors[:, 0], [r["label"] for r in train]
    ridge_scores = predict(fitted, val_vectors)
    similarities = similarity_by_class(val_vectors, gallery, names, labels)
    alternatives = []
    for weight in WEIGHTS:
        fused = fuse(ridge_scores, similarities, weight)
        metrics, frontier, grid, *_ = calibrate(fused, similarities, truth, labels, runtime=True)
        alternatives.append(dict(weight=weight, validation=metrics, frontier=frontier, grid_size=grid))
    best = max(alternatives, key=lambda item: selection_key(item["validation"]))
    m = best["validation"]
    config = dict(reference, clip_gallery=gallery.tolist(), clip_reference_labels=names,
                  reference_ids=[r["id"] for r in train], ridge={k: v.tolist() if isinstance(v, np.ndarray) else v
                                                                  for k, v in fitted.items()},
                  fusion_weight=best["weight"], thresholds={"monument": {
                      "score": m["ridge_threshold"], "margin": m["margin_threshold"],
                      "clip_similarity": m["clip_similarity_threshold"]}},
                  experiment=mode, embedding_mode="multi_view" if mode == "multi_view" else "single",
                  calibration={"partition": "validation", "alpha": cv["alpha"]})
    config["ridge"]["alpha"] = cv["alpha"]
    metrics, predictions = evaluate_config(config, val_vectors, truth, labels)
    if selection_key(metrics) != selection_key(m):
        raise ValueError("Calibration and scoring disagree")
    return dict(mode=mode, validation=metrics, predictions=dict(zip([r["id"] for r in val], predictions)),
                cv=trials, training=dict(originals=len(train), views=int(np.prod(vectors.shape[:2])),
                                         groups=len({r["group"] for r in train})),
                sweeps=alternatives, config=config)


def main(modes):
    strict = read(DATA / "manifest.json")
    amended = read(ROOT / "reserve/manifest.json")
    if amended[:len(strict)] != strict or any(r["partition"] != "train" for r in amended[len(strict):]):
        raise ValueError("Manifest preserves the frozen partitions and only permits train additions")
    train = [r for r in amended if r["partition"] == "train"]
    non_train_groups = {r["group"] for r in strict if r["partition"] != "train"}
    if {r["group"] for r in train} & non_train_groups:
        raise ValueError("Training data leaks into held-out groups")
    val = [r for r in strict if r["partition"] == "validation"]
    if len(val) != 70:
        raise ValueError("Expected the frozen 70-image validation set")
    out = ROOT / "experiments"
    out.mkdir(parents=True, exist_ok=True)
    reference = read(BASE)
    runtime = session(ARTIFACTS / "vision.onnx")
    truth = np.array([reference["class_labels"].index(r["label"]) if r["label"] else -1 for r in val])
    xv = embeddings(val, 1, reference, runtime)[:, 0]
    baseline, decisions = evaluate_config(reference, xv, truth, reference["class_labels"])
    if (baseline["answered"], baseline["wrong_known_answers"], baseline["unknown_false_accepts"]) != (31, 0, 0):
        raise ValueError("Frozen V2 baseline did not reproduce")
    save(out / "v2.json", dict(mode="v2", validation=baseline, predictions=dict(zip([r["id"] for r in val], decisions))))
    print("v2", selection_key(baseline), flush=True)
    if any(mode != "multi_view" for mode in modes):
        xt = embeddings(train, 5, reference, runtime)
    for mode in modes:
        if mode == "multi_view":
            params = dict(reference, embedding_mode="multi_view")
            xt = embeddings(train, 5, params, runtime)
            xv = embeddings(val, 1, params, runtime)[:, 0]
        result = experiment(mode, reference, train, val, runtime, xt, xv)
        save(out / (mode + ".json"), result)
        print(mode, selection_key(result["validation"]), result["validation"]["top1"], flush=True)


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--modes", nargs="+", choices=MODES, default=list(MODES[:3]))
    main(parser.parse_args().modes)
