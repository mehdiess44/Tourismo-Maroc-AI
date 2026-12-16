import argparse
from itertools import product
from math import ceil
from pathlib import Path
from statistics import median
from time import perf_counter

from scripts.compare_vision import clip_gallery, digest, image, inspect, save, session
from tourismo.store import ARTIFACTS, DATA, ROOT, read_json
from tourismo.vision import distinct_scores, scores


def observe(rows, directory, config, runtime):
    result = []
    for row in rows:
        photo = image(directory, row)
        start = perf_counter()
        ranking = distinct_scores(scores(photo, config, runtime), config, set(config["labels"]))
        elapsed = 1000 * (perf_counter() - start)
        (label, score), (_, second) = ranking[:2]
        result.append((row["label"], label, score, score - second, elapsed))
    return result


def metrics(rows, labels, threshold, margin):
    keys = sorted(labels) + [None]
    matrix = [[0] * len(keys) for _ in keys]
    for truth, label, score, gap, _ in rows:
        choice = label if score >= threshold and gap >= margin else None
        matrix[keys.index(truth)][keys.index(choice)] += 1
    classes = {}
    for i, key in enumerate(keys[:-1]):
        hits = matrix[i][i]
        n = sum(matrix[i])
        predicted = sum(line[i] for line in matrix)
        classes[key] = dict(n=n, predicted=predicted, precision=hits / predicted if predicted else None,
                            recall=hits / n, f1=2 * hits / (n + predicted), response=1 - matrix[i][-1] / n)
    rejected = sum(line[-1] for line in matrix)
    return dict(labels=keys, confusion=matrix, classes=classes, n=len(rows), abstention=rejected / len(rows),
                response=1 - rejected / len(rows), unknown_fp=1 - matrix[-1][-1] / sum(matrix[-1]))


def calibrate(rows, labels):
    def quality(pair):
        m = metrics(rows, labels, *pair)
        classes = list(m["classes"].values())
        return (-m["unknown_fp"], -sum(c["predicted"] - round(c["recall"] * c["n"]) for c in classes),
                min(c["recall"] for c in classes), sum(c["f1"] for c in classes), *pair)
    thresholds = {round(row[2] - 0.000005, 5) for row in rows} | {1.01}
    margins = [n / 100 for n in range(1, 21)]
    return max(product(thresholds, margins), key=quality)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["prepare", "test"])
    parser.add_argument("output", type=Path)
    parser.add_argument("--manifest", type=Path, default=DATA / "lot-4/manifest.json")
    parser.add_argument("--images", type=Path, default=ROOT / "workspace-data/lot-4/images")
    args = parser.parse_args()
    rows, kinds = inspect(args.manifest)
    labels = kinds["monument"]
    if len(labels) < 2 or set(kinds) != {"monument"}:
        raise ValueError("Deux monuments au moins sont requis.")
    model = ARTIFACTS / "vision.onnx"
    runtime = session(model)
    gallery = args.output / "vision.json"
    lock = args.output / "lock.json"
    sources = [r["source"].split("?")[0] for r in rows]
    if len(set(sources)) != len(rows):
        raise ValueError("Source dupliquée.")
    hashes = dict(manifest=digest(args.manifest), model=digest(model))
    if args.stage == "prepare":
        args.output.mkdir(parents=True, exist_ok=False)
        config = clip_gallery([r for r in rows if r["partition"] == "train"], args.images, runtime)
        validation = observe([r for r in rows if r["partition"] == "validation"], args.images, config, runtime)
        threshold, margin = calibrate(validation, labels)
        config["thresholds"]["monument"] = threshold
        config["margins"] = {"monument": margin}
        save(gallery, config)
        gallery.write_bytes(gallery.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
        save(lock, dict(hashes, gallery=digest(gallery)))
        save(args.output / "validation.json", metrics(validation, labels, threshold, margin))
        return
    if read_json(lock) != dict(hashes, gallery=digest(gallery)):
        raise ValueError("Gel de campagne modifié.")
    config = read_json(gallery)
    test = [r for r in rows if r["partition"] == "test"]
    results = observe(test, args.images, config, runtime)
    times = sorted(r[-1] for r in results)
    report = metrics(results, labels, config["thresholds"]["monument"], config["margins"]["monument"])
    report.update(groups=len({r["group"] for r in test}), median_ms=median(times),
                  p95_ms=times[ceil(.95 * len(times)) - 1], hashes=read_json(lock))
    save(args.output / "test.json", report)


if __name__ == "__main__":
    main()
