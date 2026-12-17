"""Select a candidate, prepare its demo and hash the delivered inputs."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import shutil
import subprocess

from scripts.audit_phase2c_reserve import DATA, IMAGES, ROOT, read, save
from scripts.compare_vision import digest
from scripts.phase2c import BASE, MODES, selection_key
from tourismo.store import ARTIFACTS, ROOT as REPO
from tourismo.vision_candidate import code_digest

DEMO_FIELDS = ("id", "label", "title", "author", "license", "source", "transformations", "sha256")


def choose():
    baseline = read(ROOT / "experiments/v2.json")
    candidates = [baseline]
    floor = baseline["validation"]
    for name in MODES:
        path = ROOT / "experiments" / (name + ".json")
        if not path.exists():
            continue
        item = read(path)
        m = item["validation"]
        if (m["unknown_false_accepts"] == 0 and m["wrong_known_answers"] == 0 and
                m["min_class_coverage"] >= floor["min_class_coverage"] and
                m["known_coverage"] >= floor["known_coverage"]):
            candidates.append(item)
    # For equal rejection and coverage, prefer one inference and then raw accuracy.
    return max(candidates, key=lambda item: (
        selection_key(item["validation"]), item["mode"] != "multi_view", item["validation"]["top1"]))


def freeze(output, force_v2=False):
    output.mkdir(parents=True, exist_ok=True)
    item = read(ROOT / "experiments/v2.json") if force_v2 else choose()
    mode = item["mode"]
    config_path = REPO / "configs/vision-meknes-final.json"
    config = item.get("config") or read(BASE)
    config_path.write_bytes((json.dumps(config, separators=(",", ":"), allow_nan=False) + "\n").encode())
    source_manifest = DATA / "manifest.json" if mode == "v2" else DATA / "phase2c-training-manifest.json"
    if mode != "v2":
        source_manifest.write_bytes((ROOT / "reserve/manifest.json").read_bytes())
    training = [r for r in read(source_manifest) if r["partition"] == "train"]
    validation = [r for r in read(DATA / "manifest.json") if r["partition"] == "validation"]
    code = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip()
    paths = ("tourismo/vision.py", "tourismo/vision_fusion.py", "tourismo/vision_candidate.py",
             "scripts/phase2c.py", "scripts/vision_calibration.py", "scripts/freeze_phase2c.py")
    lock = dict(code_commit=code, manifest_path=source_manifest.relative_to(REPO).as_posix(),
                manifest_sha256=digest(source_manifest), candidate_config_sha256=digest(config_path),
                strict_manifest_sha256=digest(DATA / "manifest.json"), onnx_model_sha256=digest(ARTIFACTS / "vision.onnx"),
                validation=item["validation"], test_partition_scored=False, method=mode,
                train_references={r["id"]: r["group"] for r in training},
                configuration={key: config.get(key) for key in ("size", "mean", "std", "preprocess_mode", "embedding_mode",
                                                                 "fusion_weight", "thresholds", "calibration")},
                code_sha256={p: code_digest(REPO / p) for p in paths})
    save(config_path.with_suffix(".lock.json"), lock)
    save(output / "winner.json", {k: v for k, v in item.items() if k not in ("config", "sweeps")})
    demo = output / "demo"
    groups = Counter()
    (demo / "credits.csv").parent.mkdir(parents=True, exist_ok=True)
    with (demo / "credits.csv").open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, DEMO_FIELDS, extrasaction="ignore")
        writer.writeheader()
        for r in validation:
            predicted = item["predictions"][r["id"]]
            category = r["label"] if predicted == r["label"] and predicted else (
                "hors-catalogue" if r["label"] is None and predicted is None else
                "abstentions" if predicted is None else None)
            if category is None or groups[category] >= 2:
                continue
            sub = demo / category
            sub.mkdir(exist_ok=True)
            image = IMAGES / (r["id"] + ".jpg")
            if digest(image) != r["sha256"]:
                raise ValueError(image)
            shutil.copyfile(image, sub / image.name)
            writer.writerow(r)
            groups[category] += 1
    if not set(config["class_labels"]) <= set(groups):
        raise ValueError("Missing accepted example in a class")
    (demo / "README.md").write_text(
        "# Démonstration de Meknès\n\n"
        "Les images viennent de la validation déjà utilisée pour choisir les seuils. "
        "Utiliser un dossier par site et un exemple hors catalogue. Conserver les crédits de credits.csv.\n",
        encoding="utf8")
    print(json.dumps({"selected": mode, "config_sha256": lock["candidate_config_sha256"],
                      "demo_classes": len(groups.keys() - {"hors-catalogue", "abstentions"})}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT)
    parser.add_argument("--v2", action="store_true")
    args = parser.parse_args()
    freeze(args.output, args.v2)
