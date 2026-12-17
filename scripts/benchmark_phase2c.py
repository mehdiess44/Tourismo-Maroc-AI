"""Measure preprocessing, ONNX and ranking on the frozen validation photos."""
import argparse
from math import ceil
from statistics import median
from time import perf_counter

import psutil

from scripts.audit_phase2c_reserve import DATA, IMAGES, ROOT, read, save
from scripts.compare_vision import image, session
from tourismo.store import ARTIFACTS, ROOT as REPO
from tourismo.vision import rank, scores


def benchmark(name):
    experiment = read(ROOT / "experiments" / (name + ".json"))
    config = experiment.get("config") or read(REPO / "configs/vision-meknes-ridge-v2.json")
    labels = set(config["class_labels"])
    rows = [r for r in read(DATA / "manifest.json") if r["partition"] == "validation"]
    runtime = session(ARTIFACTS / "vision.onnx")
    rank(scores(image(IMAGES, rows[0]), config, runtime), config, "monument", labels)
    timings = []
    process = psutil.Process()
    peak = process.memory_info().rss
    for r in rows:
        photo = image(IMAGES, r)
        start = perf_counter()
        rank(scores(photo, config, runtime), config, "monument", labels)
        timings.append((perf_counter() - start) * 1000)
        peak = max(peak, process.memory_info().rss)
    result = dict(images=len(rows), median_ms=median(timings), p95_ms=sorted(timings)[ceil(.95*len(timings))-1],
                  max_sampled_rss_mib=round(peak/1048576, 1))
    save(ROOT / "experiments" / ("benchmark-" + name + ".json"), result)
    print(name, result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("name", choices=("v2", "reserve", "group", "prototypes", "multi_view"))
    benchmark(parser.parse_args().name)
