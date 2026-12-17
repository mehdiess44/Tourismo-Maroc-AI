from copy import deepcopy
from io import BytesIO
import json

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from tourismo.api import app
from tourismo.planning import Trip, plan
from tourismo.store import DATA, read_json

client = TestClient(app)
network = read_json(DATA / "network.json")
base = {"departure": "bab-mansour", "arrival": "dar-jamai", "day": "2026-11-22",
        "start": "10:00", "hours": 3, "speed": 4, "interests": ["architecture"]}


@pytest.mark.parametrize("empty_gallery", [None, {}])
def test_empty_gallery_is_unavailable_then_recovers_without_restart(monkeypatch, tmp_path, empty_gallery):
    import onnxruntime
    from tourismo import vision

    monkeypatch.setattr(vision, "ARTIFACTS", tmp_path)
    for name in ("TOURISMO_DATABASE_URL", "TOURISMO_DATABASE_URL_FILE", "TOURISMO_REQUIRE_DATABASE"):
        monkeypatch.delenv(name, raising=False)
    (tmp_path / "vision.onnx").write_bytes(b"isolated-inference-fixture")
    gallery = tmp_path / "vision.json"
    gallery.write_text(json.dumps(empty_gallery), encoding="utf-8")
    sessions = []
    def fake_session(*args, **kwargs):
        sessions.append(object())
        return sessions[-1]
    monkeypatch.setattr(onnxruntime, "InferenceSession", fake_session)
    monkeypatch.setattr(vision, "scores", lambda *args: [0.9])
    image = BytesIO()
    Image.new("RGB", (16, 16), "red").save(image, "PNG")
    isolated = TestClient(app, raise_server_exceptions=False)
    def send():
        return isolated.post("/recognitions", data={"kind": "monument"},
                             files={"photo": ("synthetic.png", image.getvalue(), "image/png")})
    vision.load_model.cache_clear()
    try:
        response = send()
        assert response.status_code == 200
        assert response.json() == {"status": "unavailable", "model_version": None, "candidates": []}
        assert sessions == []
        assert len(isolated.get("/catalog").json()) == 12
        gallery.write_text(json.dumps({"labels": ["bab-mansour"], "thresholds": {"monument": 0.8}}), encoding="utf-8")
        response = send()  # Pas de cache_clear ni de redémarrage après rétablissement.
        assert response.status_code == 200
        assert response.json()["status"] == "candidate"
        assert response.json()["candidates"][0]["id"] == "bab-mansour"
        assert len(sessions) == 1
    finally:
        vision.load_model.cache_clear()


def test_recognition_returns_rank_and_loaded_model_version(monkeypatch):
    from tourismo import vision

    config = {"labels": ["bab-mansour", "heri-es-souani"], "thresholds": {"monument": 0.8},
              "model_version": "sha256:test"}
    monkeypatch.setattr(vision, "load_model", lambda: (config, object()))
    monkeypatch.setattr(vision, "scores", lambda *args: [0.5, 0.9])
    result = vision.recognize(None, "monument", set(config["labels"]))
    assert result["model_version"] == config["model_version"]
    assert [(row["id"], row["rank"]) for row in result["candidates"]] == [
        ("heri-es-souani", 1)]


def test_recognition_handles_missing_onnx(monkeypatch, tmp_path):
    from tourismo import vision

    monkeypatch.setattr(vision, "ARTIFACTS", tmp_path)
    (tmp_path / "vision.json").write_text("{}", encoding="utf-8")
    vision.load_model.cache_clear()
    assert vision.recognize(None, "monument", set()) == {
        "status": "unavailable", "model_version": None, "candidates": []}


def test_catalog_and_upload():
    assert len(client.get("/catalog").json()) == 12
    assert client.get("/catalog", params={"q": "medersa"}).json()[0]["id"] == "bou-inania"
    assert client.get("/entities/zellige").json()["related"] == ["dar-jamai", "bou-inania"]
    assert client.get("/entities/nonexistent").status_code == 404
    assert client.post("/recognitions", data={"kind": "monument"},
                       files={"photo": ("test.jpg", b"invalid")}).status_code == 422
    assert client.post("/recognitions", data={"kind": "monument"},
                       files={"photo": ("test.jpg", b"x" * (6 * 1024 ** 2))}).status_code == 413
    image = BytesIO()
    Image.new("RGB", (16, 16), "red").save(image, "PNG")
    response = client.post("/recognitions", data={"kind": "monument"},
                           files={"photo": ("test.png", image.getvalue())})
    assert response.status_code == 200
    assert response.json()["status"] in {"unavailable", "uncertain", "candidate"}


@pytest.mark.parametrize(("hours", "speed", "interest"), [
    (h, s, i) for h in [1, 3, 6] for s, i in
    [(3, "architecture"), (4, "artisanat"), (5, "musees"), (4, "histoire")]
])
def test_walk_scenarios(hours, speed, interest):
    trip = Trip(**(base | {"hours": hours, "speed": speed, "interests": [interest]}))
    for method in ("geographic", "network", "personalized"):
        result = plan(trip, network, strategy=method)
        assert result["status"] == "ok"
        assert result["minutes"] <= hours * 60
        assert sum(sum(step[key] for key in ("walk", "wait", "visit")) for step in result["steps"]) == result["minutes"]
        assert result["geometry"][-1] == result["steps"][-1]["position"]
        stops = [step for step in result["steps"] if step["visit"]]
        assert stops
        for stop in stops:
            place = network["places"][stop["id"]]
            if "published_windows" not in place:
                assert f"Ouverture inconnue pour {place['name']}." in result["warnings"]
            if place.get("confirm_access"):
                assert f"Accès à confirmer pour {place['name']}." in result["warnings"]


def test_required_closed_and_waiting():
    known = deepcopy(network)
    day = base["day"]
    known["places"]["bou-inania"]["hours"][day] = []
    trip = Trip(**base, required=["bou-inania"])
    assert plan(trip, known)["status"] == "infeasible"
    known["places"]["bou-inania"]["hours"][day] = [[630, 675]]
    planned = plan(trip, known)
    assert planned["status"] == "ok"
    stop = next(step for step in planned["steps"] if step["id"] == "bou-inania")
    assert "T10:30" <= stop["start"][10:16] <= "T10:50"


def test_twenty_successive_requests():
    for _ in range(20):
        response = client.post("/itineraries", json=base)
        assert response.status_code == 200 and response.json()["status"] == "ok"

@pytest.mark.parametrize("strategy", ["geographic", "network", "personalized"])
def test_required_arrival_is_a_single_last_visit(strategy):
    places = {key: deepcopy(network["places"][key]) for key in ("bab-mansour", "dar-jamai")}
    places["dar-jamai"]["hours"] = {"2026-11-22": [[630, 720]]}
    data = {"places": places, "paths": {"bab-mansour": {"dar-jamai": {
        "meters": 650, "geometry": [places["bab-mansour"]["position"], places["dar-jamai"]["position"]],
    }}}}
    trip = Trip(**base, required=["dar-jamai"])
    route = plan(trip, data, strategy)
    assert route["status"] == "ok"
    assert len(route["steps"]) == 1
    stop = route["steps"][0]
    assert (stop["id"], stop["walk"], stop["wait"], stop["visit"]) == ("dar-jamai", 10, 20, 40)
    assert (stop["start"][11:16], stop["end"][11:16], route["minutes"]) == ("10:30", "11:10", 70)
    short = Trip(**(base | {"hours": 1}), required=["dar-jamai"])
    assert plan(short, data, strategy)["status"] == "infeasible"
    places["dar-jamai"]["hours"] = {"2026-11-22": []}
    assert plan(trip, data, strategy)["status"] == "infeasible"
    assert plan(Trip(**base), data, strategy)["status"] == "infeasible"
