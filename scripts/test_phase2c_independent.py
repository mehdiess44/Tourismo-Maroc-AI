"""Evaluate a sealed, separately sourced test set in one pass."""
import argparse
import json
import re
from collections import Counter
from math import ceil, comb
from pathlib import Path
from statistics import median
from time import perf_counter

import numpy as np

from scripts.audit_phase2c_reserve import DATA, IMAGES, author_key, read, save, source_key
from scripts.audit_dataset import measure, similar
from scripts.compare_vision import digest, image, session
from scripts.vision_calibration import summarize
from tourismo.store import ARTIFACTS, ROOT
from tourismo.vision import rank, scores
from tourismo.vision_candidate import code_digest, load_candidate


RUNTIME_FILES = ("tourismo/vision.py", "tourismo/vision_candidate.py", "tourismo/vision_fusion.py",
                 "scripts/test_phase2c_independent.py", "scripts/vision_calibration.py")


def seal(config, manifest, target):
    model_sha = digest(ARTIFACTS / "vision.onnx")
    load_candidate(config.resolve(), model_sha)
    lock = dict(test_manifest_sha256=digest(manifest), config_sha256=digest(config),
                config_lock_sha256=digest(config.with_suffix(".lock.json")), model_sha256=model_sha,
                code_sha256={path: code_digest(ROOT / path) for path in RUNTIME_FILES})
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("x", encoding="utf8") as f:
        json.dump(lock, f, indent=2)
        f.write("\n")


def upper_95(successes, n):
    """One-sided exact binomial upper bound."""
    if n == 0 or successes == n:
        return 1.0
    low, high = successes / n, 1.0
    for _ in range(44):
        p = (low + high) / 2
        cdf = sum(comb(n, k) * p**k * (1 - p)**(n - k) for k in range(successes + 1))
        if cdf > .05:
            low = p
        else:
            high = p
    return high


def evaluate(config_path, freeze_path, manifest, directory, output):
    freeze = read(freeze_path)
    model = ARTIFACTS / "vision.onnx"
    paths = {str(manifest): freeze["test_manifest_sha256"], str(config_path): freeze["config_sha256"],
             str(config_path.with_suffix(".lock.json")): freeze["config_lock_sha256"],
             str(model): freeze["model_sha256"]}
    code = freeze["code_sha256"]
    if set(code) != set(RUNTIME_FILES):
        raise ValueError("Le verrou du test doit inclure l’inférence et l’évaluateur.")
    if (any(digest(Path(path)) != want for path, want in paths.items()) or
            any(code_digest(ROOT / path) != want for path, want in code.items())):
        raise ValueError("Les empreintes du test indépendant sont invalides.")
    config, identity = load_candidate(config_path.resolve(), freeze["model_sha256"])
    labels = sorted(config["class_labels"])
    rows = read(manifest)
    historical = read(DATA / "manifest.json") + read(DATA / "reserve.json")
    def key(row):
        return row["id"], row["sha256"], row["group"], author_key(row), source_key(row["source"])

    past = [set(col) for col in zip(*(key(r) for r in historical))]
    seen = [set(), set(), set(), set(), set()]
    support = Counter(r["label"] for r in rows)
    if set(support) != {None, *labels}:
        raise ValueError("Le nouveau lot doit couvrir les huit monuments et le hors catalogue.")
    audited, test_ids = [], set()
    for r in historical:
        info = dict(id=r["id"], flags=[])
        measure(IMAGES / (r["id"] + ".jpg"), info)
        if info["sha256"] != r["sha256"]:
            raise ValueError(r["id"])
        audited.append(info)
    for r in rows:
        if (r["partition"] != "test" or not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", r["id"]) or
                not all(r.get(k) for k in ("author", "group", "license", "source", "sha256"))):
            raise ValueError("Chaque observation de test doit avoir une provenance et une licence.")
        if any(v in group for v, group in zip(key(r), past)) or any(v in group for v, group in zip(key(r), seen)):
            raise ValueError("Photo, auteur ou groupe non indépendant.")
        for field, value in zip(seen, key(r)):
            field.add(value)
        info = dict(id=r["id"], flags=[])
        measure(directory / (r["id"] + ".jpg"), info)
        if info["sha256"] != r["sha256"]:
            raise ValueError(r["id"])
        test_ids.add(r["id"])
        audited.append(info)
    if any(test_ids.intersection(pair["ids"]) for pair in similar(audited)):
        raise ValueError("Quasi-doublon avec le corpus historique ou dans le test indépendant.")

    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        raise FileExistsError(output)
    with (output.parent / (freeze["test_manifest_sha256"] + ".started")).open("x", encoding="utf8") as marker:
        json_sha = digest(freeze_path)
        marker.write(json_sha + "\n")
    runtime = session(model)
    # Warm up with a historical validation photo before measuring the test.
    warm = next(r for r in historical if r["partition"] == "validation")
    scores(image(IMAGES, warm), config, runtime)
    y, top, accepted, latency = [], [], [], []
    for r in rows:
        photo = image(directory, r)
        start = perf_counter()
        result = rank(scores(photo, config, runtime), config, "monument", set(labels))
        latency.append((perf_counter() - start) * 1000)
        result_ids = result["candidates"]
        accepted.append(bool(result_ids))
        top.append(labels.index(result_ids[0]["id"]) if result_ids else 0)
        y.append(labels.index(r["label"]) if r["label"] else -1)
    metrics = summarize(np.array(accepted), np.array(top), np.array(y), labels, (0, 0, 0))
    for key in ("ridge_threshold", "margin_threshold", "clip_similarity_threshold", "goal_pass"):
        metrics.pop(key)
    n = support[None]
    metrics.update(identity=identity, unknown_count=n, unknown_far=metrics["unknown_false_accepts"] / n,
                   unknown_far_upper_95=upper_95(metrics["unknown_false_accepts"], n),
                   median_ms=median(latency), p95_ms=sorted(latency)[ceil(.95 * len(latency)) - 1],
                   freeze_sha256=json_sha)
    matrix = np.asarray(metrics["confusion"])
    for i, label in enumerate(labels):
        hits = int(matrix[i, i])
        predicted = int(matrix[:, i].sum())
        k = metrics["classes"][label]["answers"]
        metrics["classes"][label].update(
            precision_lower_95=1 - upper_95(predicted - hits, predicted),
            coverage_lower_95=1 - upper_95(support[label] - k, support[label]),
        )
    save(output, metrics)
    print(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seal", action="store_true")
    for name in ("config", "freeze", "manifest"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--images", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.seal:
        seal(args.config, args.manifest, args.freeze)
    else:
        if args.images is None or args.output is None:
            parser.error("--images and --output are required for evaluation")
        evaluate(args.config, args.freeze, args.manifest, args.images, args.output)
