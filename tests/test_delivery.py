from contextlib import nullcontext
from unittest.mock import Mock

import pytest
import psycopg
from fastapi.testclient import TestClient

from scripts.verify_delivery import verify
from tourismo import store
from tourismo.api import app


@pytest.mark.parametrize("initial_content", [None, b"\xff"])
def test_unreadable_database_secret_is_sanitized_then_recovers(monkeypatch, tmp_path, initial_content):
    secret = tmp_path / "dsn"
    if initial_content is not None:
        secret.write_bytes(initial_content)
    monkeypatch.setenv("TOURISMO_DATABASE_URL_FILE", str(secret))
    monkeypatch.setenv("TOURISMO_REQUIRE_DATABASE", "1")
    connection = Mock()
    connection.execute.return_value = [({"id": "bab-mansour"},)]
    connect = Mock(return_value=nullcontext(connection))
    monkeypatch.setattr(psycopg, "connect", connect)

    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.get("/catalog")
        assert response.status_code == 503
        assert response.json() == {"detail": "Catalogue temporairement indisponible. Réessayez."}
        connect.assert_not_called()

        secret.write_text("postgresql://reader@db/tourismo\n", encoding="utf-8")
        response = client.get("/entities/bab-mansour")
        assert response.status_code == 200
        assert response.json() == {"id": "bab-mansour"}


def test_delivery_rejects_lfs_pointer(tmp_path):
    (tmp_path / "artifacts").mkdir()
    (tmp_path / "artifacts/vision.onnx").write_text("version https://git-lfs.github.com/spec/v1")
    with pytest.raises(ValueError, match="vision.onnx"):
        verify(tmp_path)


def test_database_failure_is_sanitized_then_recovers(monkeypatch):
    monkeypatch.setenv("TOURISMO_DATABASE_URL", "postgresql://secret@unreachable/tourismo")
    def fail(*args, **kwargs):
        assert kwargs == {"connect_timeout": 3, "options": "-c statement_timeout=5000"}
        raise psycopg.OperationalError("secret@unreachable")
    monkeypatch.setattr(psycopg, "connect", fail)
    client = TestClient(app)
    for path in ("/health", "/catalog", "/entities/bab-mansour"):
        response = client.get(path)
        assert response.status_code == 503
        assert "secret" not in response.text
    monkeypatch.delenv("TOURISMO_DATABASE_URL")
    assert len(client.get("/catalog").json()) == 12
    assert client.get("/health").json()["status"] == "ok"


def test_delivery_requires_database_but_manual_catalog_survives_missing_model(monkeypatch):
    monkeypatch.delenv("TOURISMO_DATABASE_URL", raising=False)
    monkeypatch.delenv("TOURISMO_DATABASE_URL_FILE", raising=False)
    monkeypatch.setenv("TOURISMO_REQUIRE_DATABASE", "1")
    client = TestClient(app)
    assert client.get("/health").status_code == 503
    monkeypatch.delenv("TOURISMO_REQUIRE_DATABASE")
    assert len(client.get("/catalog").json()) == 12


def test_database_secret_file(monkeypatch, tmp_path):
    secret = tmp_path / "dsn"
    secret.write_text("postgresql://reader@db/tourismo\n", encoding="utf-8")
    monkeypatch.setenv("TOURISMO_DATABASE_URL_FILE", str(secret))
    monkeypatch.setenv("TOURISMO_DATABASE_URL", "must-not-be-used")
    def fail(dsn, **kwargs):
        assert dsn == "postgresql://reader@db/tourismo"
        raise psycopg.OperationalError("offline")
    monkeypatch.setattr(psycopg, "connect", fail)
    assert TestClient(app).get("/health").status_code == 503
