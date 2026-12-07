import json
import os
from pathlib import Path
import unicodedata

from psycopg import OperationalError

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
ARTIFACTS = ROOT / "artifacts"


def read_json(path, default=None):
    if default is not None and not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def catalog():
    dsn = os.getenv("TOURISMO_DATABASE_URL")
    if secret := os.getenv("TOURISMO_DATABASE_URL_FILE"):
        try:
            dsn = Path(secret).read_text(encoding="utf-8").strip()
        except (OSError, UnicodeError):
            raise OperationalError("Database configuration unavailable") from None
    if os.getenv("TOURISMO_REQUIRE_DATABASE") == "1" and not dsn:
        raise OperationalError("Database configuration required")
    if dsn:
        import psycopg

        with psycopg.connect(dsn, connect_timeout=3, options="-c statement_timeout=5000") as connection:
            rows = connection.execute("SELECT document FROM entities ORDER BY position")
            return [document for (document,) in rows]
    return read_json(DATA / "catalog.json")


def normalize(text):
    return "".join(
        char for char in unicodedata.normalize("NFKD", text.casefold())
        if not unicodedata.combining(char)
    )
