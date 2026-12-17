from copy import deepcopy
from datetime import datetime
from zoneinfo import ZoneInfo
from io import BytesIO
from itertools import permutations, product
from pathlib import Path
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient
from PIL import Image
from streamlit.testing.v1 import AppTest

from tourismo import planning, vision
from tourismo.api import app
from tourismo.planning import Trip, plan, travel
from tourismo.store import DATA, read_json
from tourismo.streamlit_client import Api

client = TestClient(app)
network = read_json(DATA / "network.json")
base = dict(day="2026-12-23", start="10:00", departure="bab-mansour", hours=2)


def upload(content):
    return client.post("/recognitions", data={"kind": "monument"}, files={"photo": ("image", content)})


def photo(fmt="PNG", size=(16, 16)):
    stream = BytesIO()
    Image.new("RGB", size, "red").save(stream, fmt)
    return stream.getvalue()


@pytest.mark.parametrize("content,status", [(b"x" * (vision.MAX_BYTES + 1), 413), (b"", 422),
                                            (photo("GIF"), 422), (photo(size=(4001, 4000)), 422)])
def test_invalid_files(content, status):
    assert upload(content).status_code == status


@pytest.mark.parametrize("fmt", ["JPEG", "PNG", "WEBP"])
@pytest.mark.parametrize("values,status", [([.92, .919, .7], "candidate"), ([.92, .91, .918], "uncertain"),
                                           ([.92, .8, .92], "uncertain"), ([.5, .4, .2], "uncertain"),
                                           ([float("nan"), .4, .2], "unavailable"), (RuntimeError(), "unavailable")])
def test_decision(monkeypatch, fmt, values, status):
    config = dict(labels=["qara", "qara", "agdal"], model_version="sha256:test",
                  thresholds={"monument": .8}, margins={"monument": .03})
    monkeypatch.setattr(vision, "load_model", lambda: (config, object()))
    monkeypatch.setattr(vision, "scores", Mock(side_effect=values if isinstance(values, Exception) else None,
                                               return_value=values))
    result = upload(photo(fmt)).json()
    assert result["status"] == status
    assert result["model_version"] == (None if status == "unavailable" else "sha256:test")
    assert result["candidates"] == ([dict(id="qara", rank=1, score=.92)] if status == "candidate" else [])


@pytest.mark.parametrize("state,count", [("uncertain", 0), ("unavailable", 0), ("candidate", 1)])
def test_streamlit_photo(monkeypatch, state, count):
    monkeypatch.setattr(Api, "get", lambda *a, **kw: [])
    monkeypatch.setattr("streamlit.file_uploader", lambda *a, **kw: BytesIO())
    ui = AppTest.from_file(Path(__file__).resolve().parents[1] / "streamlit_app.py").run()
    ui.session_state.photo_result = dict(status=state, candidates=[dict(id="bab-mansour")])
    ui.segmented_control[0].set_value("Identifier une photo").run()
    assert not ui.exception
    assert len([b for b in ui.button if (b.key or "").startswith("candidate_")]) == count
    if state == "uncertain":
        assert "Reprenez" in ui.warning[0].value


@pytest.mark.parametrize("key,hours,speed", list(product(network["places"], range(1, 7), (3, 4, 5))))
def test_loops(key, hours, speed):
    request = base | dict(departure=key, hours=hours, speed=speed, interests=["architecture", "histoire"])
    result = client.post("/itineraries", json=request).json()
    assert result["status"] == "ok"
    steps = result["steps"]
    assert steps[-1]["id"] == key and steps[-1]["visit"] == 0
    assert len(steps) > 1 and len({s["id"] for s in steps}) == len(steps)
    assert sum(s["walk"] + s["wait"] + s["visit"] for s in steps) == result["minutes"] <= hours * 60
    assert result["meters"] == pytest.approx(sum(network["paths"][a][s["id"]]["meters"]
                                   for a, s in zip([key] + [s["id"] for s in steps[:-1]], steps)), abs=.001)
    for step in steps:
        local = datetime.fromisoformat(step["start"])
        assert step["reason"] and local.utcoffset() == local.replace(tzinfo=ZoneInfo("Africa/Casablanca")).utcoffset()
    assert result["geometry"][0] == result["geometry"][-1] == result["departure_position"]


def test_brute_force_reference():
    data = deepcopy(network)
    start = base["departure"]
    for place in data["places"].values():
        place.pop("published_windows", None)
    choices = sorted(set(data["places"]) - {start})
    viable = []
    for n in range(1, 8):
        for order in permutations(choices, n):
            walk = sum(travel(data["paths"][a][b], 4) for a, b in zip((start,) + order, order + (start,)))
            if walk + sum(data["places"][i]["minutes"] for i in order) <= 120:
                viable.append((-n, walk, order))
    result = plan(Trip(**base), data)
    assert tuple(step["id"] for step in result["steps"][:-1]) == min(viable)[2]


def test_required_and_unavailable(monkeypatch):
    data = deepcopy(network)
    request = Trip(**base, required=["bab-mansour", "bab-el-khemis"])
    route = plan(request, data)
    assert [s["id"] for s in route["steps"] if s["visit"]].count("bab-mansour") == 1
    assert any("Ouverture inconnue" in line for line in route["warnings"])
    data["places"]["bab-el-khemis"]["available"] = False
    assert plan(request, data)["status"] == "infeasible"
    assert plan(request, {})["status"] == "unavailable"
    assert plan(Trip(**(base | dict(day="2026-12-22")), required=["dar-jamai"]))["status"] == "infeasible"
    monkeypatch.setattr(planning, "exhaustive", Mock(side_effect=TimeoutError))
    assert plan(request)["status"] == "no_solution"


@pytest.mark.parametrize("identifier,expected", [("commons-152724069", "bab-mansour"),
                                                  ("commons-92840564", None), ("commons-49023822", None)])
def test_real_onnx_examples(identifier, expected):
    path = DATA.parent / "workspace-data/lot-4/images" / (identifier + ".jpg")
    if not path.exists() or not (vision.ARTIFACTS / "vision.onnx").exists() or (vision.ARTIFACTS / "vision.onnx").stat().st_size < 1024:
        pytest.skip("Photos et binaire LFS requis")
    result = upload(path.read_bytes()).json()
    assert result["status"] == ("candidate" if expected else "uncertain")
    assert [item["id"] for item in result["candidates"]] == ([expected] if expected else [])


def test_invalid_and_infeasible_http():
    assert client.post("/itineraries", json=base | {"hours": 7}).status_code == 422
    for fields, status in [({"departure": "absent"}, "invalid"),
                           ({"hours": 1, "required": list(network["places"])}, "infeasible")]:
        response = client.post("/itineraries", json=base | fields).json()
        assert response["status"] == status and response["reason"]
        assert response["steps"] == response["warnings"] == []


def test_grouped_gallery_reproduces_thresholds():
    from scripts.vision_campaign import calibrate, metrics

    rows = [("a", "a", .95, .15, 1), ("b", "b", .88, .08, 1), (None, "a", .96, .02, 1)]
    limits = calibrate(rows, {"a", "b"})
    report = metrics(rows, {"a", "b"}, *limits)
    assert report["confusion"] == [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
