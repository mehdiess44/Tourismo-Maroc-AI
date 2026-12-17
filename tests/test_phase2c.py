import json
from hashlib import sha256
import shutil

import numpy as np
import pytest
from fastapi.testclient import TestClient

from scripts.vision_calibration import calibrate, summarize
from tourismo.store import ROOT
from tourismo.vision_candidate import load_candidate
from tourismo.vision_fusion import normalize_embedding
from tourismo.api import app


def test_precision_includes_an_unknown_reply_and_runtime_abstains_on_tie():
    scores = np.array([[.9, .1], [.1, .8], [.85, .2], [.8, .8]])
    y = np.array([0, 1, -1, 0])
    out = summarize(np.ones(4, dtype=bool), scores.argmax(axis=1), y, ["a", "b"], (0, 0, 0))
    assert out["answered_precision"] == .75
    best, _, _, *_ = calibrate(scores, scores, y, ["a", "b"], runtime=True)
    assert best["unknown_false_accepts"] == 0
    assert best["classes"]["a"]["answers"] == 1


def test_v2_candidate_lock_and_tampering(tmp_path):
    model = "583fd1110a514667812fee7d684952aaf82a99b959760c8d7dca7e0ab9839299"
    source = ROOT / "configs/vision-meknes-ridge-v2.json"
    target = tmp_path / source.name
    shutil.copyfile(source, target)
    lock = target.with_suffix(".lock.json")
    shutil.copyfile(source.with_suffix(".lock.json"), lock)
    cfg, identity = load_candidate(target, model)
    assert len(set(cfg["class_labels"])) == 8
    assert identity["candidate_version"] == "sha256:" + sha256(target.read_bytes()).hexdigest()
    target.write_bytes(target.read_bytes() + b" ")
    load_candidate.cache_clear()
    with pytest.raises(ValueError, match="Empreinte"):
        load_candidate(target, model)
    raw = json.loads(lock.read_bytes())
    raw["candidate_config_sha256"] = sha256(target.read_bytes()).hexdigest()
    lock.write_text(json.dumps(raw), encoding="utf8")
    with pytest.raises(ValueError, match="Empreinte"):
        load_candidate(target, "bad-model-hash")


def test_explicit_missing_candidate_fails_startup(monkeypatch, tmp_path):
    monkeypatch.setenv("TOURISMO_VISION_CANDIDATE", str(tmp_path / "missing.json"))
    monkeypatch.setattr("tourismo.api.load_model", lambda: ({"model_version": "sha256:test"}, None))
    with pytest.raises(FileNotFoundError):
        with TestClient(app):
            pass


@pytest.mark.parametrize("vector", [np.zeros(512), np.full(512, np.nan)])
def test_invalid_clip_embedding(vector):
    with pytest.raises(ValueError):
        normalize_embedding(vector)
