"""Verify A's independent Lot 5 review and byte-preserving repairs."""

import csv
import hashlib
import json

from scripts.lot5_b_campaign import ROOT
from scripts.lot5_b_score import score


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


raw_path = ROOT / "data/lot-5/lot5-brut-b-02.jsonl"
raw = [json.loads(line) for line in raw_path.read_text(encoding="utf-8").splitlines()]

def test_a_review_reproduces_a_distinct_grid_on_the_authenticated_run(tmp_path):
    prefix = tmp_path / "review-a"
    score(ROOT / "data/lot-5/gel-operationnel-b.json", raw_path,
          ROOT / "data/lot-5/notation-a-02.json", prefix)
    with prefix.with_suffix(".csv").open(encoding="utf-8", newline="") as stream:
        reviewed = list(csv.DictReader(stream, delimiter=";"))
    assert [row["sortie_exacte"] for row in reviewed] == [row["raw"] for row in raw]
    with (ROOT / "data/lot-5/grille-notation-a-02.csv").open(encoding="utf-8", newline="") as stream:
        assert reviewed == list(csv.DictReader(stream, delimiter=";"))
    metrics = json.loads((tmp_path / "review-a-metriques.json").read_text(encoding="utf-8"))
    assert metrics == read("data/lot-5/grille-notation-a-02-metriques.json")
    assert metrics["status"] == "revue_A_independante_en_attente_de_B"
    assert [(metrics[name]["numerator"], metrics[name]["denominator"]) for name in
            ("exactitude", "couverture", "justification", "maintien_inconnu")] == [
                (12, 16), (15, 16), (1, 19), (3, 8),
            ]


def test_bridge_logs_match_the_original_delivery_hashes():
    files = {item["path"]: item for item in read("data/lot-5/remise-b-02.json")["files"]}
    for label in ("01", "02"):
        entry = files[f"data/lot-5/lot5-brut-b-{label}-bridge.log"]
        log = (ROOT / entry["path"]).read_bytes()
        assert len(log) == entry["bytes"]
        assert hashlib.sha256(log).hexdigest() == entry["sha256"]
