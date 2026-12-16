import os

import psycopg
import pytest
from fastapi.testclient import TestClient

from tourismo.api import app
from tourismo.store import DATA, read_json


def test_catalog_matches_places():
    places = read_json(DATA / "network.json")["places"]
    records = {entry["id"]: entry for entry in read_json(DATA / "catalog.json")}
    assert {key for key in records if records[key]["kind"] == "monument"} == set(places)
    assert len(places) == 8
    client = TestClient(app)
    for key, place in places.items():
        entry = records[key]
        assert client.get("/entities/" + key).json() == entry
        assert entry["position"] == place["position"]
        assert entry["name"] == place["name"]
        assert entry["interests"] == place["interests"]
        assert entry["visit_minutes"] == place["minutes"]
        for field in ("summary", "history", "architecture"):
            assert entry[field] in {fact["text"] for fact in entry["facts"]}
        for fact in entry["facts"]:
            assert all(fact[field] for field in ("text", "url", "passage", "checked_on"))
        for craft in entry["crafts"]:
            assert craft["type"] in {"decor", "objet", "atelier"}
            assert key in records[craft["id"]]["related"]
            assert craft["source"] in {fact["url"] for fact in entry["facts"]}
        if "published_windows" in place:
            assert place["hours_source"] == entry["published_hours"]["url"]


@pytest.mark.skipif(not os.getenv("TOURISMO_DATABASE_URL"), reason="PostGIS non configuré")
def test_postgis_documents_and_coordinates():
    with psycopg.connect(os.environ["TOURISMO_DATABASE_URL"]) as conn:
        rows = conn.execute("SELECT document, ST_Y(location), ST_X(location), ST_SRID(location) "
                            "FROM entities ORDER BY position").fetchall()
    assert [row[0] for row in rows] == read_json(DATA / "catalog.json")
    for entry, lat, lon, srid in rows:
        if entry["kind"] == "monument":
            assert srid == 4326 and [lat, lon] == entry["position"]
        else:
            assert lat is None and lon is None
