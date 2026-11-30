"""Read-only geometric audit of the Lot 6 pilot network, independent of the solver."""

import json
from math import asin, cos, radians, sin, sqrt
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def meters(a, b):
    lat1, lon1, lat2, lon2 = map(radians, (*a, *b))
    q = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 12_742_000 * asin(min(1, sqrt(q)))


def main():
    network = json.loads((ROOT / "data/network.json").read_text(encoding="utf-8"))
    streets = json.loads((ROOT / "data/streets.geojson").read_text(encoding="utf-8"))
    catalog = json.loads((ROOT / "data/catalog.json").read_text(encoding="utf-8"))
    poi = json.loads((ROOT / "data/poi.json").read_text(encoding="utf-8"))
    places, paths = network["places"], network["paths"]
    monument_ids = {entry["id"] for entry in catalog if entry["kind"] == "monument"}
    errors = []
    if set(places) != set(poi) or set(places) != monument_ids:
        errors.append("place IDs differ between network, POI and monument catalog")
    if set(paths) != set(places):
        errors.append("missing path origin")

    street_edges = set()
    for feature in streets["features"]:
        coordinates = feature["geometry"]["coordinates"]
        if feature["geometry"]["type"] != "LineString" or len(coordinates) != 2:
            errors.append("unexpected street feature geometry")
            continue
        a, b = (tuple(point[::-1]) for point in coordinates)
        street_edges.add(frozenset((a, b)))
        if not all(-90 <= lat <= 90 and -180 <= lon <= 180 for lat, lon in (a, b)):
            errors.append("street coordinate outside latitude/longitude bounds")

    lengths = []
    detours = []
    missing_edges = set()
    for origin, destinations in paths.items():
        if set(destinations) != set(places):
            errors.append(f"incomplete destinations from {origin}")
        for destination, item in destinations.items():
            geometry = [tuple(p) for p in item["geometry"]]
            if not geometry or geometry[0] != tuple(places[origin]["position"]):
                errors.append(f"wrong starting point: {origin} -> {destination}")
            if not geometry or geometry[-1] != tuple(places[destination]["position"]):
                errors.append(f"wrong ending point: {origin} -> {destination}")
            length = sum(meters(a, b) for a, b in zip(geometry, geometry[1:]))
            delta = round(length - item["meters"], 4)
            lengths.append((abs(delta), origin, destination, item["meters"], round(length, 4)))
            if abs(delta) > 0.011:
                errors.append(f"distance mismatch: {origin} -> {destination}: {delta} m")
            for a, b in zip(geometry, geometry[1:]):
                if frozenset((a, b)) not in street_edges:
                    missing_edges.add((origin, destination, a, b))
            if origin != destination:
                reverse = paths.get(destination, {}).get(origin)
                if reverse and abs(reverse["meters"] - item["meters"]) > 0.011:
                    errors.append(f"asymmetric distance: {origin} <-> {destination}")
                if reverse and list(reversed(geometry)) != [tuple(p) for p in reverse["geometry"]]:
                    errors.append(f"asymmetric geometry: {origin} <-> {destination}")
                direct = meters(places[origin]["position"], places[destination]["position"])
                detours.append((round(item["meters"] / direct, 2) if direct else 1, origin, destination, round(direct, 2), item["meters"]))
    if missing_edges:
        errors.append(f"{len(missing_edges)} path segments absent from streets.geojson")
    for identifier, place in places.items():
        if place["osm_node"] != poi[identifier]["osm_node"]:
            errors.append(f"OSM node mismatch: {identifier}")
    print(json.dumps({
        "places": len(places), "directed_paths": sum(map(len, paths.values())),
        "nonself_paths": sum(a != b for a, v in paths.items() for b in v),
        "street_features": len(streets["features"]), "distinct_undirected_street_edges": len(street_edges),
        "max_distance_rounding_error_m": max(lengths)[0],
        "longest_paths_m": sorted(((v["meters"], a, b) for a, row in paths.items() for b, v in row.items()), reverse=True)[:5],
        "largest_detours": sorted(detours, reverse=True)[:8],
        "missing_geojson_edges": len(missing_edges), "errors": errors,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
