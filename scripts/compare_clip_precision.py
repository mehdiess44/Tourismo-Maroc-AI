"""Compare the two matched CLIP ONNX encoders on the frozen validation set."""
import argparse
import json
import multiprocessing
import platform
import subprocess
import sys
from pathlib import Path
from statistics import median
from time import perf_counter

import onnxruntime
import psutil

from scripts.compare_vision import clip_gallery, digest, evaluate, inspect, predictions, session
from tourismo.store import ARTIFACTS, DATA, ROOT, read_json

REVISION = "6b7c523703ae26e39be4b03774966f8571c7f523"
HASHES = {"float32": "fd6e1402a588279d1723c7534d4bcba5bc0b14b47dfab0e46f8c47b8270d7d40",
          "quantized": "583fd1110a514667812fee7d684952aaf82a99b959760c8d7dca7e0ab9839299"}
MANIFEST = DATA / "lot-4/manifest.json"


def peak_mib():
    if sys.platform == "win32":
        return psutil.Process().memory_info().peak_wset / 1024**2
    import resource
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return peak / (1024**2 if sys.platform == "darwin" else 1024)


def measure(variant, path):
    if digest(path) != HASHES[variant]:
        raise ValueError(f"Fichier ONNX inattendu pour {variant}.")
    rows, eligible = inspect(MANIFEST)
    images = ROOT / "workspace-data/lot-4/images"
    started = perf_counter()
    runtime = session(path)
    load_seconds = perf_counter() - started
    config = clip_gallery([row for row in rows if row["partition"] == "train"], images, runtime)
    deployed = read_json(ARTIFACTS / "vision.json")
    if config["reference_ids"] != deployed["reference_ids"]:
        raise ValueError("La galerie ne correspond pas au gel.")
    cutoff = deployed["thresholds"]["monument"]
    records, timings = [], []
    for row in rows:
        if row["partition"] == "validation":
            started = perf_counter()
            records.extend(predictions([row], images, config, runtime, eligible))
            timings.append(round(perf_counter() - started, 6))
    metrics = evaluate(records, cutoff, sorted(eligible["monument"]) + [None])
    return {"sha256": HASHES[variant], "bytes": path.stat().st_size, "threshold": cutoff,
            "gallery_ids": config["reference_ids"], "metrics": metrics, "load_seconds": load_seconds,
            "warm_seconds": timings, "warm_median_seconds": median(timings), "peak_mib": peak_mib()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choisir un fichier de sortie neuf.")
    # One fresh interpreter per encoder, measured sequentially on the same CPU.
    with multiprocessing.get_context("spawn").Pool(1, maxtasksperchild=1) as pool:
        reference, quantized = pool.starmap(measure, [("float32", args.reference),
                                                     ("quantized", ARTIFACTS / "vision.onnx")], chunksize=1)
    differences = []
    for a, b in zip(reference["metrics"]["predictions"], quantized["metrics"]["predictions"], strict=True):
        if a["id"] != b["id"]:
            raise ValueError("Les images ne correspondent pas.")
        differences.append({"id": a["id"], "score_delta_quantized_minus_float": b["score"] - a["score"],
                            "candidate_changed": a["candidate"] != b["candidate"],
                            "decision_changed": a["prediction"] != b["prediction"]})
    result = {"git_sha": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
              "upstream_revision": REVISION, "manifest_sha256": digest(MANIFEST),
              "platform": platform.platform(), "cpu": platform.processor(), "onnxruntime": onnxruntime.__version__,
              "provider": "CPUExecutionProvider", "threads_intra_inter": [2, 1],
              "float32": reference, "quantized": quantized, "differences": differences}
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2, ensure_ascii=False, allow_nan=False)
        stream.write("\n")


if __name__ == "__main__":
    main()
