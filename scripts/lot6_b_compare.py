"""Compare A/B published and replayed responses; validate B without the solver."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from statistics import median

from scripts.lot6_b_validate import validate


ROOT = Path(__file__).resolve().parents[1]
GROUPS = ("references", "controlled", "witnesses")
STRATEGIES = ("geographic", "network", "personalized")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def compare(a, b, pilot):
    differences = []
    validations = []
    counts = {}
    timings = {}
    for field in ("network_sha256", "scenarios_sha256", "network_source", "latest_element_timestamp", "solver"):
        if a[field] != b[field]:
            differences.append({"scope": "metadata", "field": field, "a": a[field], "b": b[field]})
    for group in GROUPS:
        by_id = {case["id"]: case for case in a[group]}
        counts[group] = len(b[group]) * len(STRATEGIES)
        if set(by_id) != {case["id"] for case in b[group]}:
            differences.append({"scope": group, "field": "case_ids"})
        timings[group] = {}
        for strategy in STRATEGIES:
            a_times, b_times = [], []
            for case_b in b[group]:
                identifier = case_b["id"]
                case_a = by_id.get(identifier)
                if case_a is None:
                    continue
                for field in ("request", "expected", "network"):
                    if case_a[field] != case_b[field]:
                        differences.append({"scope": f"{group}/{identifier}", "field": field})
                observed_a = case_a["strategies"][strategy]
                observed_b = case_b["strategies"][strategy]
                a_times.append(observed_a["metrics"]["compute_ms"])
                b_times.append(observed_b["metrics"]["compute_ms"])
                for field in ("response", "expectation_violations"):
                    if observed_a[field] != observed_b[field]:
                        differences.append({"scope": f"{group}/{identifier}/{strategy}", "field": field,
                                            "a": observed_a[field] if field != "response" else None,
                                            "b": observed_b[field] if field != "response" else None})
                for field, value_b in observed_b["metrics"].items():
                    if field != "compute_ms" and observed_a["metrics"].get(field) != value_b:
                        differences.append({"scope": f"{group}/{identifier}/{strategy}", "field": f"metrics.{field}",
                                            "a": observed_a["metrics"].get(field), "b": value_b})
                if observed_b["response"]["status"] == "ok":
                    outcome = validate(case_b["request"], observed_b["response"], case_b["network"] or pilot)
                    validations.append({"group": group, "case": identifier, "strategy": strategy, **outcome})
            timings[group][strategy] = {"a_median_ms": round(median(a_times), 2),
                                        "b_median_ms": round(median(b_times), 2)}
    witness = next(case for case in b["witnesses"] if case["id"] == "temoin-arrivee-visitee")
    dar = {}
    for strategy in STRATEGIES:
        response = witness["strategies"][strategy]["response"]
        steps = response["steps"]
        dar[strategy] = {"occurrences": sum(step["id"] == "dar-jamai" for step in steps),
                         "last": steps[-1]["id"] == "dar-jamai",
                         "visit_minutes": steps[-1]["visit"],
                         "duration_minutes": response["minutes"]}
    return {"commit_a": a["git_commit"], "commit_b": b["git_commit"],
            "network_sha256": b["network_sha256"], "scenarios_sha256": b["scenarios_sha256"],
            "counts": counts, "result_differences_excluding_compute_ms": differences,
            "timings": timings, "validated_accepted": len(validations),
            "validation_violations": [entry for entry in validations if entry["violations"]],
            "unknown_opening_responses": sum(bool(entry["unknown_openings"]) for entry in validations),
            "dar_jamai_required_witness": dar}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--a", type=Path, default=ROOT / "data/lot-6/resultats-a.json")
    parser.add_argument("--b", type=Path, default=ROOT / "data/lot-6/resultats-b.json")
    parser.add_argument("--network", type=Path, default=ROOT / "data/network.json")
    parser.add_argument("--scenarios", type=Path, default=ROOT / "data/lot-6/scenarios.json")
    parser.add_argument("--output", type=Path, default=ROOT / "data/lot-6/controle-b.json")
    args = parser.parse_args()
    a, b, pilot = read(args.a), read(args.b), read(args.network)
    if sha256(args.network.read_bytes()).hexdigest() != b["network_sha256"]:
        parser.error("Empreinte du réseau B différente du fichier local")
    if sha256(args.scenarios.read_bytes()).hexdigest() != b["scenarios_sha256"]:
        parser.error("Empreinte des scénarios B différente du fichier local")
    report = compare(a, b, pilot)
    with args.output.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"counts": report["counts"], "differences": len(report["result_differences_excluding_compute_ms"]),
                      "validated_accepted": report["validated_accepted"],
                      "validation_violations": len(report["validation_violations"]),
                      "unknown_opening_responses": report["unknown_opening_responses"]}, ensure_ascii=False))
    raise SystemExit(bool(report["result_differences_excluding_compute_ms"] or report["validation_violations"]))


if __name__ == "__main__":
    main()
