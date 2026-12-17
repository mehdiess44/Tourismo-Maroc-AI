"""Validation-only CLIP diagnostics and exhaustive abstention calibration.

This command deliberately loads train and validation rows only. It never reads
the test partition or its photos. All cache and result files are written under
workspace-data and must remain untracked.
"""
import argparse
import csv
import hashlib
import json
import math
from itertools import product
from pathlib import Path
from statistics import median
from time import perf_counter

import numpy as np

from scripts.compare_vision import digest, image, inspect, save, session
from tourismo.store import ARTIFACTS, DATA, ROOT
from tourismo.vision import preprocess

PREPROCESS = {"size": 224, "mean": [.48145466, .4578275, .40821073],
              "std": [.26862954, .26130258, .27577711]}
METHODS = ("max", "top2", "top3", "centroid")


def cache_key(manifest, model):
    payload = {"manifest": digest(manifest), "model": digest(model), "preprocess": PREPROCESS,
               "embedding_output": "image_embeds", "version": 2}
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest(), payload


def embeddings(rows, directory, runtime, config):
    out = []
    for row in rows:
        start = perf_counter()
        pixels = preprocess(image(directory, row), config)
        vector = runtime.run(["image_embeds"], {runtime.get_inputs()[0].name: pixels})[0].ravel().astype("float32")
        norm = np.linalg.norm(vector)
        if not np.isfinite(norm) or norm <= 0:
            raise ValueError(f"Embedding invalide: {row['id']}")
        out.append((vector / norm, 1000 * (perf_counter() - start)))
    return out


def score_rows(train, validation, train_vecs, val_vecs, val_latencies):
    labels = sorted({r["label"] for r in train})
    members = {label: [train_vecs[i] for i, r in enumerate(train) if r["label"] == label]
               for label in labels}
    centers = {}
    for label, vecs in members.items():
        center = np.mean(vecs, axis=0)
        centers[label] = center / np.linalg.norm(center)
    all_scores = {method: [] for method in METHODS}
    for row, v, ms in zip(validation, val_vecs, val_latencies):
        method_scores = {}
        for method in METHODS:
            per_label = {}
            for label, refs in members.items():
                similarities = sorted((float(ref @ v) for ref in refs), reverse=True)
                if method == "max": value = similarities[0]
                elif method == "top2": value = sum(similarities[:2]) / min(2, len(similarities))
                elif method == "top3": value = sum(similarities[:3]) / min(3, len(similarities))
                else: value = float(centers[label] @ v)
                per_label[label] = value
            ranked = sorted(per_label.items(), key=lambda pair: (-pair[1], pair[0]))
            method_scores[method] = ranked
            all_scores[method].append({"id": row["id"], "truth": row["label"], "group": row["group"],
                                       "pred1": ranked[0][0], "score1": ranked[0][1],
                                       "pred2": ranked[1][0], "score2": ranked[1][1],
                                       "margin": ranked[0][1] - ranked[1][1], "latency_ms": ms,
                                       "correct_top1": row["label"] is not None and ranked[0][0] == row["label"]})
    return labels, all_scores


def summarize(rows, labels, threshold=None, margin=None):
    keys = labels + [None]
    cm = [[0 for _ in keys] for _ in keys]
    class_stats = {}
    accepted_known = []
    for row in rows:
        accepted = threshold is None or (row["score1"] >= threshold and row["margin"] >= margin)
        pred = row["pred1"] if accepted else None
        cm[keys.index(row["truth"])][keys.index(pred)] += 1
        if row["truth"] is not None and accepted:
            accepted_known.append(row)
    for i, label in enumerate(labels):
        tp = cm[i][i]; support = sum(cm[i]); predicted = sum(line[i] for line in cm)
        class_stats[label] = {"support": support, "correct": tp, "answered": support - cm[i][-1],
                              "errors": sum(cm[i]) - tp - cm[i][-1],
                              "abstentions": cm[i][-1],
                              "precision": tp / predicted if predicted else None,
                              "recall": tp / support if support else None,
                              "f1": 2 * tp / (support + predicted) if support + predicted else 0,
                              "coverage": (support - cm[i][-1]) / support if support else None}
    unknown_n = sum(cm[-1]); unknown_fp = unknown_n - cm[-1][-1]
    known_n = sum(sum(cm[i]) for i in range(len(labels)))
    correct_known = sum(cm[i][i] for i in range(len(labels)))
    macro = sum(x["f1"] for x in class_stats.values()) / len(labels)
    return {"confusion": cm, "labels": keys, "classes": class_stats, "known_count": known_n,
            "unknown_count": unknown_n, "unknown_false_accepts": unknown_fp,
            "unknown_false_accept_rate": unknown_fp / unknown_n if unknown_n else None,
            "known_coverage": len(accepted_known) / known_n if known_n else None,
            "answered_precision": sum(r["pred1"] == r["truth"] for r in accepted_known) / len(accepted_known) if accepted_known else None,
            "known_top1_accuracy": correct_known / known_n if known_n else None,
            "macro_f1": macro}


def exhaustive(rows, labels):
    # Every change in predictions is induced by a threshold at an observed
    # score and a margin at an observed top-1 minus top-2 gap.
    thresholds = sorted({float(r["score1"]) for r in rows} | {math.nextafter(max(r["score1"] for r in rows), math.inf)})
    margins = sorted({float(r["margin"]) for r in rows} | {math.nextafter(max(r["margin"] for r in rows), math.inf)})
    candidates = []
    for threshold, margin in product(thresholds, margins):
        m = summarize(rows, labels, threshold, margin)
        byclass = m["classes"]
        class_coverage = [v["coverage"] for v in byclass.values()]
        class_precision = [v["precision"] if v["precision"] is not None else 0 for v in byclass.values()]
        lat = [r["latency_ms"] for r in rows]
        candidates.append({"threshold": threshold, "margin": margin, **m,
                           "min_class_coverage": min(class_coverage),
                           "min_class_precision": min(class_precision),
                           "median_latency_ms": median(lat),
                           "goal_pass": min(class_coverage) >= .70 and min(class_precision) >= .95
                                        and m["unknown_false_accept_rate"] <= .02})
    pareto = []
    for c in candidates:
        dominated = any((d["known_coverage"] >= c["known_coverage"] and
                         (d["answered_precision"] or 0) >= (c["answered_precision"] or 0) and
                         d["unknown_false_accepts"] <= c["unknown_false_accepts"] and
                         (d["known_coverage"] > c["known_coverage"] or
                          (d["answered_precision"] or 0) > (c["answered_precision"] or 0) or
                          d["unknown_false_accepts"] < c["unknown_false_accepts"])) for d in candidates)
        if not dominated: pareto.append(c)
    successful = [c for c in candidates if c["goal_pass"]]
    pool = successful or candidates
    # Conservative fallback: false accepts first, incorrect answers second,
    # then weakest-class recall/coverage, macro-F1 and total coverage.
    winner = max(pool, key=lambda c: (-c["unknown_false_accepts"],
                                     -sum(v["errors"] for v in c["classes"].values()),
                                     min((v["recall"] or 0) for v in c["classes"].values()),
                                     c["macro_f1"], c["known_coverage"], -c["threshold"], -c["margin"]))
    return winner, pareto, len(candidates)


def read_vectors(cache, train, validation):
    """Read the exact frozen rows in manifest order."""
    vectors = []
    with np.load(cache, allow_pickle=False) as data:
        for key, rows in (("train", train), ("validation", validation)):
            vector = data[key]
            if (data[key + "_ids"].tolist() != [r["id"] for r in rows]
                    or vector.shape != (len(rows), 512) or not np.isfinite(vector).all()):
                raise ValueError(f"Embedding cache does not match {key}: {cache}")
            vectors.append(vector)
    return tuple(vectors)


def baseline_vectors(manifest, model, train, validation):
    key, _ = cache_key(manifest, model)
    cache = ROOT / "workspace-data/phase2/diagnostics" / f"embeddings-{key}.npz"
    return read_vectors(cache, train, validation)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=DATA / "vision-final/manifest.json")
    parser.add_argument("--images", type=Path, default=ROOT / "workspace-data/vision-final/images")
    parser.add_argument("--output", type=Path, default=ROOT / "workspace-data/phase2/diagnostics")
    args = parser.parse_args()
    all_rows, kinds = inspect(args.manifest)
    # This explicit filter is the only row selection used by this tool.
    rows = [r for r in all_rows if r["partition"] in {"train", "validation"}]
    train = [r for r in rows if r["partition"] == "train"]
    validation = [r for r in rows if r["partition"] == "validation"]
    if len(train) != 123 or len(validation) != 70 or sum(r["label"] is None for r in validation) != 20:
        raise ValueError("Train/validation effectifs inattendus; aucun calcul lancé.")
    args.output.mkdir(parents=True, exist_ok=True)
    model = ARTIFACTS / "vision.onnx"
    key, fingerprint = cache_key(args.manifest, model)
    cache = args.output / f"embeddings-{key}.npz"
    runtime = session(model)
    if cache.exists():
        train_vecs, val_vecs = read_vectors(cache, train, validation)
    else:
        train_vecs = np.stack([v for v, _ in embeddings(train, args.images, runtime, PREPROCESS)])
        val_vecs = np.stack([v for v, _ in embeddings(validation, args.images, runtime, PREPROCESS)])
        np.savez_compressed(cache, train=train_vecs, validation=val_vecs,
                            train_ids=[r["id"] for r in train], validation_ids=[r["id"] for r in validation])
    val_latencies = np.array([ms for _, ms in embeddings(validation, args.images, runtime, PREPROCESS)])
    labels, scored = score_rows(train, validation, train_vecs, val_vecs, val_latencies)
    results = {"schema": 1, "method": {}, "cache_fingerprint": fingerprint,
               "partitions": {"train": len(train), "validation": len(validation), "validation_unknown": sum(r["label"] is None for r in validation), "test_scored": False},
               "training_references": {label: {"images": sum(r["label"] == label for r in train),
                                                "groups": len({r["group"] for r in train if r["label"] == label}),
                                                "validation_images": sum(r["label"] == label for r in validation),
                                                "validation_groups": len({r["group"] for r in validation if r["label"] == label}),
                                                "additional_references_to_18": max(0, 18-sum(r["label"] == label for r in train))}
                                      for label in labels}}
    diag_rows = []
    for method in METHODS:
        rows_method = scored[method]
        raw = summarize(rows_method, labels)
        winner, pareto, grid = exhaustive(rows_method, labels)
        results["method"][method] = {"top1_before_abstention": raw, "grid_size": grid,
                                     "selected": winner, "pareto_count": len(pareto),
                                     "pareto": pareto,
                                     "validation_embedding_median_ms": median(r["latency_ms"] for r in rows_method),
                                     "validation_embedding_p95_ms": sorted(r["latency_ms"] for r in rows_method)[math.ceil(.95*len(rows_method))-1]}
        threshold, margin = winner["threshold"], winner["margin"]
        for row in rows_method:
            accepted = row["score1"] >= threshold and row["margin"] >= margin
            reason = "accepted" if accepted else ("below_threshold" if row["score1"] < threshold else "margin_too_small")
            diag_rows.append({"method": method, **row, "decision": row["pred1"] if accepted else "abstain",
                              "abstention_reason": "" if accepted else reason,
                              "correct_but_rejected": bool(row["truth"] is not None and row["correct_top1"] and not accepted),
                              "wrong_top1": bool(row["truth"] is not None and not row["correct_top1"])})
    save(args.output / "diagnostics.json", results)
    fields = list(diag_rows[0])
    with (args.output / "per-image.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader(); writer.writerows(diag_rows)
    print(json.dumps({m: {"raw_top1": results["method"][m]["top1_before_abstention"]["known_top1_accuracy"],
                          "selected_coverage": results["method"][m]["selected"]["known_coverage"],
                          "min_class_coverage": results["method"][m]["selected"]["min_class_coverage"],
                          "precision": results["method"][m]["selected"]["answered_precision"],
                          "unknown_fp": results["method"][m]["selected"]["unknown_false_accepts"],
                          "passes": results["method"][m]["selected"]["goal_pass"]} for m in METHODS}, indent=2))


if __name__ == "__main__":
    main()
