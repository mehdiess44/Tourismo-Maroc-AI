"""Independent checks of selected published responses; no solver execution."""

from copy import deepcopy
import json
from pathlib import Path

import pytest

from scripts.lot6_b_validate import validate


ROOT = Path(__file__).resolve().parents[1]
PUBLISHED = json.loads((ROOT / "data/lot-6/resultats-a.json").read_text(encoding="utf-8"))
PILOT = json.loads((ROOT / "data/network.json").read_text(encoding="utf-8"))


def published_case(group, case_id, strategy):
    case = next(item for item in PUBLISHED[group] if item["id"] == case_id)
    return case["request"], case["strategies"][strategy]["response"], case["network"] or PILOT


@pytest.mark.parametrize("case_id", ["temoin-arrivee-simple", "temoin-arrivee-visitee"])
@pytest.mark.parametrize("strategy", ["geographic", "network", "personalized"])
def test_published_witnesses(case_id, strategy):
    request, response, network = published_case("witnesses", case_id, strategy)
    outcome = validate(request, response, network)
    assert outcome["violations"] == []
    if case_id == "temoin-arrivee-visitee":
        assert [step["id"] for step in response["steps"]].count("dar-jamai") == 1
        assert response["steps"][-1]["id"] == "dar-jamai"
        assert response["steps"][-1]["visit"] == 40
        assert response["minutes"] <= request["hours"] * 60
        assert "dar-jamai" in outcome["unknown_openings"]


@pytest.mark.parametrize("case_id", ["attente-permise", "horaire-inconnu"])
def test_published_controlled_cases(case_id):
    request, response, network = published_case("controlled", case_id, "network")
    outcome = validate(request, response, network)
    assert outcome["violations"] == []
    if case_id == "attente-permise":
        assert response["steps"][0]["wait"] > 0
        assert outcome["unknown_openings"] == []
    else:
        assert "bou-inania" in outcome["unknown_openings"]


def test_falsification_shortened_walk_is_rejected():
    request, response, network = published_case("witnesses", "temoin-arrivee-visitee", "personalized")
    tampered = deepcopy(response)
    tampered["steps"][0]["walk"] -= 1
    outcome = validate(request, tampered, network)
    assert any("marche annoncée" in problem for problem in outcome["violations"])


def test_falsification_missing_required_visit_is_rejected():
    request, response, network = published_case("witnesses", "temoin-arrivee-visitee", "personalized")
    tampered = deepcopy(response)
    tampered["steps"][-1]["visit"] = 0
    outcome = validate(request, tampered, network)
    assert any("Visite obligatoire manquante : dar-jamai" in problem
               for problem in outcome["violations"])


def test_reversed_geometry_is_rejected():
    request, response, network = published_case("witnesses", "temoin-arrivee-visitee", "personalized")
    tampered = deepcopy(response)
    tampered["geometry"] = list(reversed(tampered["geometry"]))
    assert any("Géométrie globale ou orientation" in problem
               for problem in validate(request, tampered, network)["violations"])


def test_full_opening_window_is_required():
    request, response, network = published_case("controlled", "attente-permise", "network")
    changed_network = deepcopy(network)
    start = response["steps"][0]["start"]
    hour, minute = map(int, start[11:16].split(":"))
    end_before_visit_finishes = hour * 60 + minute + response["steps"][0]["visit"] - 1
    changed_network["places"]["bou-inania"]["hours"][request["day"]] = [[hour * 60, end_before_visit_finishes]]
    assert any("visite entière hors plage" in problem
               for problem in validate(request, response, changed_network)["violations"])


def test_repeated_stop_is_rejected():
    request, response, network = published_case("witnesses", "temoin-arrivee-visitee", "personalized")
    tampered = deepcopy(response)
    tampered["steps"].insert(1, deepcopy(tampered["steps"][0]))
    assert any("étape répétée" in problem
               for problem in validate(request, tampered, network)["violations"])


def test_budget_is_enforced():
    request, response, network = published_case("witnesses", "temoin-arrivee-visitee", "personalized")
    shorter_request = request | {"hours": 2}
    assert any("Budget dépassé" in problem
               for problem in validate(shorter_request, response, network)["violations"])


def test_unknown_opening_warning_is_required():
    request, response, network = published_case("witnesses", "temoin-arrivee-visitee", "personalized")
    tampered = deepcopy(response)
    tampered["warnings"].remove("Ouverture inconnue pour Dar Jamaï.")
    assert any("avertissement d'ouverture inconnue absent" in problem
               for problem in validate(request, tampered, network)["violations"])
