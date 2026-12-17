from collections import Counter
from itertools import product
from statistics import median
from time import perf_counter

from tourismo.planning import Trip, plan
from tourismo.store import DATA, read_json


def objective(result, places, interests):
    if result["status"] != "ok":
        return None
    visits = sum(bool(step["visit"] and interests.intersection(places[step["id"]]["interests"]))
                 for step in result["steps"])
    return visits, -sum(step["walk"] for step in result["steps"])


def main():
    network = read_json(DATA / "network.json")
    places = network["places"]
    counts = Counter()
    times = []
    interests = {"architecture", "histoire"}
    for departure, hours, speed in product(places, range(1, 7), (3, 4, 5)):
        trip = Trip(departure=departure, day="2026-12-23", start="10:00", hours=hours,
                    speed=speed, interests=sorted(interests))
        start = perf_counter()
        exact = plan(trip, network)
        times.append(1000 * (perf_counter() - start))
        heuristic = plan(trip, network, "ortools")
        a, b = [objective(route, places, interests) for route in (exact, heuristic)]
        if a is None or b is None:
            counts[exact["status"], heuristic["status"]] += 1
        else:
            counts["equal" if a == b else "exact" if a > b else "ortools"] += 1
    print(counts, "median_ms", median(times), "max_ms", max(times))


if __name__ == "__main__":
    main()
