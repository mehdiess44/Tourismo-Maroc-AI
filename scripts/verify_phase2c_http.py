"""Compare a served candidate with its frozen validation decisions."""
import argparse
import json
from math import ceil
from pathlib import Path
from statistics import median
from time import perf_counter

import requests

from scripts.audit_phase2c_reserve import DATA, IMAGES, read, save
from scripts.compare_vision import digest


def verify(url, config, results):
    health = requests.get(f"{url}/health", timeout=10)
    health.raise_for_status()
    identity = health.json()["vision"]
    if identity["candidate_version"] != "sha256:" + digest(config):
        raise ValueError("Le serveur n’utilise pas le candidat attendu.")
    expected = read(results)["predictions"]
    rows = [r for r in read(DATA / "manifest.json") if r["partition"] == "validation"]
    if set(expected) != {r["id"] for r in rows}:
        raise ValueError("Les décisions attendues ne couvrent pas la validation.")

    def recognize(row):
        path = IMAGES / (row["id"] + ".jpg")
        if digest(path) != row["sha256"]:
            raise ValueError(path)
        data = path.read_bytes()
        start = perf_counter()
        response = requests.post(f"{url}/recognitions", data={"kind": "monument"},
                                 files={"photo": (path.name, data, "image/jpeg")}, timeout=10)
        elapsed = (perf_counter() - start) * 1000
        response.raise_for_status()
        payload = response.json()
        if payload.get("candidate_version") != identity["candidate_version"]:
            raise ValueError("Le candidat a changé pendant la recette.")
        return payload, elapsed

    recognize(rows[0])
    times, differences = [], []
    for row in rows:
        payload, elapsed = recognize(row)
        times.append(elapsed)
        items = payload["candidates"]
        if len(items) > 1 or payload["status"] not in ("candidate", "uncertain"):
            raise ValueError(payload)
        decision = items[0]["id"] if items else None
        if (payload["status"] == "candidate") != bool(items):
            raise ValueError(payload)
        if decision != expected[row["id"]]:
            differences.append({"id": row["id"], "expected": expected[row["id"]], "observed": decision})
    invalid = requests.post(f"{url}/recognitions", data={"kind": "monument"},
                            files={"photo": ("invalid.jpg", b"bad image", "image/jpeg")}, timeout=10)
    if invalid.status_code != 422:
        raise ValueError(f"Expected 422 for invalid image, got {invalid.status_code}")
    report = dict(checked=len(times), mismatches=differences, median_ms=median(times),
                  p95_ms=sorted(times)[ceil(.95 * len(times)) - 1], identity=identity, invalid_image=422)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--results", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()
    result = verify(args.url.rstrip("/"), args.config, args.results)
    save(args.report, result)
    print(json.dumps(result, indent=2))
    if result["mismatches"]:
        raise SystemExit(1)
