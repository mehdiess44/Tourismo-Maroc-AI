"""Record the three strategies on the fixed Lot 6 requests."""
import argparse
from copy import deepcopy
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path
import subprocess
from time import perf_counter

from tourismo.planning import SEARCH_SOLUTION_LIMIT, SEARCH_TIME_MS, Trip, plan
from tourismo.store import DATA, ROOT, read_json

STRATEGIES = ("geographic", "network", "personalized")


def simulated_network(network, settings, case):
    ids = settings["place_ids"]
    places = {identifier: deepcopy(network["places"][identifier]) for identifier in ids}
    for place in places.values():
        place["hours"] = {}
    if case["hours"] is not None:
        places[settings["opening_place"]]["hours"][case["request"]["day"]] = case["hours"]
    paths = {
        origin: {
            target: {
                "meters": settings["meters_per_leg"],
                "geometry": [places[origin]["position"], places[target]["position"]],
            }
            for target in ids if target != origin
        }
        for origin in ids
    }
    return {"places": places, "paths": paths}


def observe(case, network, strategy):
    trip = Trip.model_validate(case["request"])
    start = perf_counter()
    result = plan(trip, network, strategy)
    elapsed = round((perf_counter() - start) * 1000, 2)
    steps = result["steps"]
    visits = [step["id"] for step in steps if step["visit"]]
    tags = [set(network["places"][identifier]["interests"]) for identifier in visits]
    metrics = {
        "duration": result.get("minutes"),
        "walking": sum(step["walk"] for step in steps),
        "waiting": sum(step["wait"] for step in steps),
        "visiting": sum(step["visit"] for step in steps),
        "visits": visits,
        "visit_count": len(visits),
        "interest_matches": sum(bool(set(trip.interests) & group) for group in tags),
        "distinct_interests": len(set().union(*tags)),
        "compute_ms": elapsed,
    }
    expected = case["expected"]
    violations = []
    if result["status"] != expected["status"]:
        violations.append(f"Statut attendu {expected['status']}, reçu {result['status']}.")
    if result["status"] == "ok":
        finish = steps[-1]["end"][11:16]
        seen = [step["id"] for step in steps]
        if seen[-1] != trip.arrival or len(seen) != len(set(seen)):
            violations.append("Destination ou unicité des étapes.")
        if set(trip.required) - set(visits):
            violations.append("Visite obligatoire manquante.")
        if (metrics["duration"] != metrics["walking"] + metrics["waiting"] + metrics["visiting"]
                or metrics["duration"] > trip.hours * 60):
            violations.append("Total des durées ou budget.")
        actual = {"minutes": metrics["duration"], "finish": finish,
                  "arrival_visit": steps[-1]["visit"], **metrics}
        for key in ("minutes", "walking", "waiting", "visiting", "finish", "arrival_visit"):
            if key in expected and expected[key] != actual[key]:
                violations.append(f"{key} attendu {expected[key]}, reçu {actual[key]}.")
        if "finish_by" in expected and finish > expected["finish_by"]:
            violations.append("Heure limite dépassée.")
        if "unknown" in expected:
            name = network["places"][expected["unknown"]]["name"]
            if not any(name in warning and "inconnue" in warning for warning in result["warnings"]):
                violations.append(f"Avertissement d’ouverture absent pour {name}.")
    return {"response": result, "metrics": metrics, "expectation_violations": violations}


def evaluate(network_path, scenarios_path):
    network = read_json(network_path)
    scenarios = read_json(scenarios_path)
    output = {
        "git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "network_sha256": sha256(network_path.read_bytes()).hexdigest(),
        "scenarios_sha256": sha256(scenarios_path.read_bytes()).hexdigest(),
        "network_source": network.get("source"),
        "latest_element_timestamp": network.get("latest_element_timestamp"),
        "solver": {"ortools": version("ortools"), "time_limit_ms": SEARCH_TIME_MS,
                   "solution_limit": SEARCH_SOLUTION_LIMIT, "first_solution": "PARALLEL_CHEAPEST_INSERTION"},
    }
    for group in ("references", "controlled", "witnesses"):
        results = []
        for case in scenarios[group]:
            model = simulated_network(network, scenarios["simulation"], case) if group == "controlled" else network
            results.append({
                "id": case["id"], "request": case["request"], "expected": case["expected"],
                "network": model if group == "controlled" else None,
                "strategies": {strategy: observe(case, model, strategy) for strategy in STRATEGIES},
            })
        output[group] = results
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--network", type=Path, default=DATA / "network.json")
    parser.add_argument("--scenarios", type=Path, default=DATA / "lot-6" / "scenarios.json")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = json.dumps(evaluate(args.network, args.scenarios), ensure_ascii=False, indent=2) + "\n"
    if args.output:
        with args.output.open("x", encoding="utf-8") as stream:
            stream.write(report)
    else:
        print(report, end="")
