"""Tests du formulaire Streamlit de B avec le contrat HTTP existant."""

from datetime import date, datetime, time, timezone
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from tourismo.streamlit_client import Api, ApiError
from tourismo.streamlit_trip import build_payload, trip_totals


PLACES = {
    "bab-mansour": {"name": "Bab Mansour", "position": [33.89, -5.56]},
    "dar-jamai": {"name": "Dar Jamaï", "position": [33.89, -5.57]},
}


def test_payload_and_totals():
    payload = build_payload("bab-mansour", "dar-jamai", date(2026, 11, 22),
                            time(10), 3, 4, ["Architecture"], ["dar-jamai"])
    assert payload == {
        "departure": "bab-mansour", "arrival": "dar-jamai", "day": "2026-11-22",
        "start": "10:00", "hours": 3, "speed": 4,
        "interests": ["architecture"], "required": ["dar-jamai"],
    }
    assert trip_totals({"steps": [{"walk": 10, "wait": 20, "visit": 40},
                                  {"walk": 5, "wait": 0, "visit": 0}]}) == {
        "walk": 15, "wait": 20, "visit": 40,
    }


@pytest.fixture
def app(monkeypatch):
    responses = []
    requests = []

    def get(_self, path, **_params):
        if path == "/places":
            return PLACES
        if path == "/catalog":
            return []
        raise AssertionError(path)

    def post(_self, path, **kwargs):
        assert path == "/itineraries"
        requests.append(kwargs["json"])
        outcome = responses.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    monkeypatch.setattr(Api, "get", get)
    monkeypatch.setattr(Api, "post", post)
    ui = AppTest.from_file(Path(__file__).resolve().parents[1] / "streamlit_app.py").run()
    assert not ui.exception
    ui.segmented_control[0].set_value("Promenade").run()
    assert not ui.exception
    return ui, responses, requests


def test_default_date_uses_meknes_calendar(app, monkeypatch):
    ui, _responses, _requests = app

    class FixedClock(datetime):
        @classmethod
        def now(cls, tz=None):
            instant = datetime(2026, 7, 1, 23, 30, tzinfo=timezone.utc)
            return instant.astimezone(tz) if tz else instant.replace(tzinfo=None)

    monkeypatch.setattr("tourismo.streamlit_trip.datetime", FixedClock)
    ui.run()
    assert not ui.exception
    assert ui.date_input[0].value == date(2026, 7, 2)


def test_success_unknown_opening_and_departure_reset(app):
    ui, responses, requests = app
    ui.session_state.trip_selected_departure = "bab-mansour"
    ui.session_state.trip_selected_arrival = "dar-jamai"
    ui.date_input[0].set_value(date(2026, 11, 22))
    responses.append({
        "status": "ok", "minutes": 160,
        "steps": [{"id": "dar-jamai", "name": "Dar Jamaï", "walk": 12,
                   "wait": 108, "visit": 40,
                   "start": "2026-11-22T12:00:00+00:00", "end": "2026-11-22T12:40:00+00:00"}],
        "warnings": ["Ouverture inconnue pour Dar Jamaï."],
    })
    ui.button(key="FormSubmitter:lot7_trip_form-Calculer la promenade").click().run()
    assert not ui.exception
    assert requests[-1]["departure"] == "bab-mansour"
    assert requests[-1]["arrival"] == "dar-jamai"
    assert any("Total : 160 min" in item.value for item in ui.markdown)
    assert any("Dar Jamaï — début 12:00, fin 12:40" in item.value for item in ui.markdown)
    assert any("attente 108 min" in item.value for item in ui.markdown)
    assert any("Ouverture inconnue" in item.value for item in ui.warning)

    ui.session_state.trip_revision = 1
    ui.session_state.trip_departure_id = "dar-jamai"
    ui.run()
    assert ui.session_state.trip_result is None
    assert ui.session_state.trip_selected_departure == "dar-jamai"


@pytest.mark.parametrize("outcome,expected", [
    ({"status": "infeasible", "reason": "Budget insuffisant.", "steps": [], "warnings": []}, "Budget insuffisant."),
    (ApiError("Connexion au service impossible."), "Connexion au service impossible."),
])
def test_refusal_or_error_clears_old_result(app, outcome, expected):
    ui, responses, _requests = app
    ui.session_state.trip_result = {"status": "ok", "minutes": 160, "steps": [], "warnings": []}
    responses.append(outcome)
    ui.button(key="FormSubmitter:lot7_trip_form-Calculer la promenade").click().run()
    assert not ui.exception
    assert ui.session_state.trip_result is None or ui.session_state.trip_result["status"] != "ok"
    assert not any("Total : 160 min" in item.value for item in ui.markdown)
    assert any(expected in item.value for item in [*ui.warning, *ui.error])
