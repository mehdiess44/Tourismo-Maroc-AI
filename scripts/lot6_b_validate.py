"""Independent, read-only validator for published POST /itineraries responses.

This module deliberately imports neither the planner nor OR-Tools.
"""

import argparse
from datetime import date, datetime, time, timedelta
import json
from math import ceil
from pathlib import Path
from zoneinfo import ZoneInfo


ROOT = Path(__file__).resolve().parents[1]
LOCAL_ZONE = ZoneInfo("Africa/Casablanca")


def _clock(value):
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("horodatage sans fuseau")
    return parsed


def validate(request, response, network):
    """Return certain violations and unresolved opening warnings; never call a solver."""
    violations = []
    unknown_openings = []
    places = network["places"]
    paths = network["paths"]
    try:
        origin = datetime.combine(date.fromisoformat(request["day"]),
                                  time.fromisoformat(request["start"]), tzinfo=LOCAL_ZONE)
        speed = request["speed"]
        budget = request["hours"] * 60
        departure, destination = request["departure"], request["arrival"]
        required = request.get("required", [])
    except (KeyError, TypeError, ValueError) as error:
        return {"violations": [f"Demande illisible : {error}"], "unknown_openings": []}
    if speed <= 0 or budget < 0:
        return {"violations": ["Vitesse ou budget invalide."], "unknown_openings": []}
    if departure not in places or destination not in places:
        return {"violations": ["Départ ou destination absent du réseau."], "unknown_openings": []}
    if response.get("status") != "ok":
        return {"violations": ["La réponse n'est pas un parcours accepté."], "unknown_openings": []}

    steps = response.get("steps")
    if not isinstance(steps, list) or not steps:
        return {"violations": ["Parcours accepté sans étapes."], "unknown_openings": []}
    if response.get("departure_position") != places[departure]["position"]:
        violations.append("Position de départ incohérente avec le réseau.")
    if steps[-1].get("id") != destination:
        violations.append("Destination finale incorrecte.")

    seen = set()
    visited = set()
    previous_id = departure
    previous_end = origin
    expected_geometry = []
    for index, step in enumerate(steps, 1):
        identifier = step.get("id")
        label = f"Étape {index} ({identifier})"
        if identifier in seen:
            violations.append(f"{label} : étape répétée.")
        seen.add(identifier)
        if identifier not in places:
            violations.append(f"{label} : lieu absent du réseau.")
            continue
        place = places[identifier]
        if step.get("name") != place["name"]:
            violations.append(f"{label} : nom incohérent.")
        if step.get("position") != place["position"]:
            violations.append(f"{label} : position incohérente.")
        edge = paths.get(previous_id, {}).get(identifier)
        if edge is None:
            violations.append(f"{label} : liaison {previous_id} → {identifier} absente du réseau.")
            previous_id = identifier
            continue
        if not isinstance(edge.get("meters"), (int, float)) or edge["meters"] < 0:
            violations.append(f"{label} : distance de liaison invalide.")
            previous_id = identifier
            continue
        walking = ceil(edge["meters"] * 60 / (speed * 1000))
        if step.get("walk") != walking:
            violations.append(f"{label} : marche annoncée {step.get('walk')} min ; calcul {walking} min pour {edge['meters']} m.")
        leg_geometry = edge.get("geometry", [])
        if (not leg_geometry or leg_geometry[0] != places[previous_id]["position"]
                or leg_geometry[-1] != place["position"]):
            violations.append(f"{label} : géométrie de liaison ou sens incohérent avec ses extrémités.")
        expected_geometry.extend(leg_geometry)
        wait = step.get("wait")
        visit = step.get("visit")
        if not isinstance(wait, int) or wait < 0 or not isinstance(visit, int) or visit < 0:
            violations.append(f"{label} : attente ou durée de visite invalide.")
            previous_id = identifier
            continue
        if visit not in (0, place["minutes"]):
            violations.append(f"{label} : visite annoncée {visit} min ; durée du lieu {place['minutes']} min.")
        if index < len(steps) and visit == 0:
            violations.append(f"{label} : arrêt intermédiaire sans visite.")
        if index == len(steps) and identifier not in required and visit != 0:
            violations.append(f"{label} : visite de destination non demandée.")
        if visit == 0 and wait:
            violations.append(f"{label} : attente sans visite.")
        if visit:
            visited.add(identifier)
        arrived = previous_end + timedelta(minutes=walking)
        started = arrived + timedelta(minutes=wait)
        ended = started + timedelta(minutes=visit)
        try:
            recorded_start = _clock(step["start"])
            recorded_end = _clock(step["end"])
            if recorded_start != started:
                violations.append(f"{label} : début annoncé {step['start']} ; calcul {started.isoformat()}.")
            if recorded_end != ended:
                violations.append(f"{label} : fin annoncée {step['end']} ; calcul {ended.isoformat()}.")
        except (KeyError, TypeError, ValueError) as error:
            violations.append(f"{label} : horodatage invalide ({error}).")
        if visit:
            intervals = place.get("hours", {}).get(origin.date().isoformat())
            if intervals is None:
                unknown_openings.append(identifier)
                expected_warning = f"Ouverture inconnue pour {place['name']}."
                if expected_warning not in response.get("warnings", []):
                    violations.append(f"{label} : avertissement d'ouverture inconnue absent.")
            else:
                midnight = origin.replace(hour=0, minute=0, second=0, microsecond=0)
                within = any(midnight + timedelta(minutes=lo) <= started
                             and ended <= midnight + timedelta(minutes=hi)
                             for lo, hi in intervals)
                if not within:
                    violations.append(f"{label} : visite entière hors plage d'ouverture connue.")
        previous_end = ended
        previous_id = identifier

    for identifier in set(required) - visited:
        violations.append(f"Visite obligatoire manquante : {identifier}.")
    if response.get("geometry") != expected_geometry:
        violations.append("Géométrie globale ou orientation différente des liaisons du réseau.")
    elapsed = int((previous_end - origin).total_seconds() / 60)
    if response.get("minutes") != elapsed:
        violations.append(f"Durée totale annoncée {response.get('minutes')} min ; calcul {elapsed} min.")
    if elapsed > budget:
        violations.append(f"Budget dépassé : {elapsed} min pour {budget} min disponibles.")
    if previous_end.date() != origin.date():
        violations.append("Parcours terminé après le jour du départ.")
    return {"violations": violations, "unknown_openings": unknown_openings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=ROOT / "data/lot-6/resultats-a.json")
    parser.add_argument("--network", type=Path, default=ROOT / "data/network.json")
    parser.add_argument("--group", choices=("references", "controlled", "witnesses"), default="witnesses")
    parser.add_argument("--case", default="temoin-arrivee-visitee")
    parser.add_argument("--strategy", choices=("geographic", "network", "personalized"), default="personalized")
    args = parser.parse_args()
    published = json.loads(args.results.read_text(encoding="utf-8"))
    pilot = json.loads(args.network.read_text(encoding="utf-8"))
    case = next((item for item in published[args.group] if item["id"] == args.case), None)
    if case is None:
        parser.error(f"Cas absent : {args.case}")
    result = validate(case["request"], case["strategies"][args.strategy]["response"], case["network"] or pilot)
    print(json.dumps({"group": args.group, "case": args.case, "strategy": args.strategy, **result},
                     ensure_ascii=False, indent=2))
    raise SystemExit(1 if result["violations"] else 0)


if __name__ == "__main__":
    main()
