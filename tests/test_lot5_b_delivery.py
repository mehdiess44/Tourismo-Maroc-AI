"""Offline integrity and API checks for the real, frozen Lot 5 delivery."""

import csv
import hashlib
import json
import re
import subprocess
from copy import deepcopy

import pytest
from fastapi.testclient import TestClient

from scripts.lot5_b_campaign import ROOT, verify_inputs
from scripts.lot5_b_score import score
from tourismo.api import app
from tourismo.store import normalize


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


manifest = read("data/lot-5/gel-operationnel-b.json")
corpus = read(manifest["corpus"]["path"])
key = read(manifest["answer_key"]["path"])
raw_path = ROOT / "data/lot-5/lot5-brut-b-02.jsonl"
raw = [json.loads(line) for line in raw_path.read_text(encoding="utf-8").splitlines()]
with (ROOT / "data/lot-5/grille-notation-b-02.csv").open(encoding="utf-8", newline="") as stream:
    grid = list(csv.DictReader(stream, delimiter=";"))


def test_freeze_only_changes_status_and_line_endings():
    verify_inputs(manifest)
    for entry in (manifest["corpus"], manifest["answer_key"]):
        before = json.loads(subprocess.check_output([
            "git", "show", f"{manifest['git_content_reference']}:{entry['path']}",
        ], cwd=ROOT))
        after = read(entry["path"])
        assert after == dict(before, status="gele_operationnel_b")
        assert b"\r" not in (ROOT / entry["path"]).read_bytes()
    assert len(corpus["passages"]) == 15
    assert len(corpus["questions"]) == len(key["questions"]) == 24
    agdal = next(p for p in corpus["passages"] if p["id"] == "agdal")
    assert "agdal" not in normalize(agdal["text"])
    assert "additional_sources" not in agdal
    assert agdal["url"].endswith("/sahrij-souani/")


@pytest.mark.parametrize("identifier", range(1, 25))
def test_each_real_response_retrieval_and_grade_are_preserved(identifier):
    q, expected, response, graded = [collection[identifier - 1] for collection in
                                    (corpus["questions"], key["questions"], raw, grid)]
    assert q["id"] == expected["id"] == response["id"] == int(graded["id"]) == identifier
    assert q["question"] == expected["question"] == graded["question"]
    tokens = set(normalize(q["question"]).split())
    top4 = sorted(corpus["passages"], key=lambda p: len(tokens.intersection(normalize(p["text"]).split())), reverse=True)[:4]
    assert response["retrieved"] == [p["id"] for p in top4]
    assert graded["sortie_exacte"] == response["raw"]
    assert graded["passages_remontes"].split("|") == response["retrieved"]
    assert graded["reponse_attendue"] == (expected["answer"] or "")
    assert graded["motif"] and graded["verdict"]
    if identifier <= 16:
        assert expected["status"] == "repondable"
        assert set(expected["evidence"]) & set(response["retrieved"])
    else:
        assert expected["status"] == "inconnu" and expected["answer"] is None and expected["evidence"] == []
    if graded["entierement_justifiee"] == "1":
        emitted = re.findall(r"\[([^\[\]]+)\]", response["raw"])
        assert emitted and set(emitted) <= set(response["retrieved"])


def test_real_execution_cpu_and_raw_integrity():
    execution = read("data/lot-5/lot5-brut-b-02-execution.json")
    assert execution["completed"] and execution["official_model_run"]
    assert execution["raw_lines"] == 24 and len(raw) == 24
    assert len({row["id"] for row in raw}) == 24
    assert execution["errors"] == [] and execution["cpu_samples"] > 0
    assert execution["raw_sha256"] == hashlib.sha256(raw_path.read_bytes()).hexdigest()
    for phase in ("ollama_ps_before", "ollama_ps_after"):
        model = next(m for m in execution[phase]["models"] if m["digest"] == manifest["engine"]["model_digest"])
        assert model["size_vram"] == 0 and model["context_length"] == 4096


def test_metrics_reconcile_to_the_24_decisions():
    metrics = read("data/lot-5/grille-notation-b-02-metriques.json")
    assert metrics["exactitude"]["numerator"] == sum(int(r["correcte"]) for r in grid[:16]) == 13
    assert metrics["couverture"]["numerator"] == sum(int(r["reponse_de_fond"]) for r in grid[:16]) == 16
    assert metrics["justification"]["numerator"] == sum(int(r["entierement_justifiee"]) for r in grid) == 1
    assert metrics["justification"]["denominator"] == sum(int(r["reponse_de_fond"]) for r in grid) == 20
    assert metrics["maintien_inconnu"]["numerator"] == sum(int(r["inconnu_maintenu"]) for r in grid[16:]) == 3
    assert metrics["human_review_ids"] == [12, 13, 15, 19]


def test_changed_frozen_input_is_rejected():
    altered = deepcopy(manifest)
    altered["corpus"]["sha256"] = "0" * 64
    with pytest.raises(ValueError, match="Frozen bytes changed"):
        verify_inputs(altered)


def test_changed_raw_is_rejected_before_grading(tmp_path):
    tampered = tmp_path / "tampered.jsonl"
    tampered.write_text(raw_path.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="different raw"):
        score(ROOT / "data/lot-5/gel-operationnel-b.json", tampered,
              ROOT / "data/lot-5/notation-b-02.json", tmp_path / "grade")
    assert not (tmp_path / "grade.csv").exists()


def test_scoring_reproduces_the_grid_without_rerunning_qwen(tmp_path):
    prefix = tmp_path / "reproduced"
    score(ROOT / "data/lot-5/gel-operationnel-b.json", raw_path,
          ROOT / "data/lot-5/notation-b-02.json", prefix)
    with (tmp_path / "reproduced.csv").open(encoding="utf-8", newline="") as stream:
        assert list(csv.DictReader(stream, delimiter=";")) == grid
    expected_metrics = read("data/lot-5/grille-notation-b-02-metriques.json")
    assert json.loads((tmp_path / "reproduced-metriques.json").read_text(encoding="utf-8")) == expected_metrics


@pytest.mark.parametrize("identifier", [entity["id"] for entity in read("data/catalog.json")])
def test_each_catalog_entity_and_its_proof_fields(identifier, monkeypatch):
    monkeypatch.delenv("TOURISMO_DATABASE_URL", raising=False)
    client = TestClient(app)
    catalog = client.get("/catalog").json()
    assert len(catalog) == 12
    response = client.get(f"/entities/{identifier}")
    assert response.status_code == 200
    entity = response.json()
    assert entity == next(e for e in catalog if e["id"] == identifier)
    assert entity["facts"]
    for fact in entity["facts"]:
        assert fact["text"] and fact["passage"] and fact["url"].startswith("https://")
    if identifier == "zellige":
        assert entity["related"] == ["dar-jamai", "bou-inania"]
        assert any(f["url"] == "https://fnm.ma/museums/37" for f in entity["facts"])
