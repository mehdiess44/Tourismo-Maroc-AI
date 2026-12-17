import numpy as np
from collections import Counter

from tourismo.vision import rank
from scripts.ridge_clip_v2 import grouped_folds, fit_ridge, predict


def test_top2_aggregates_references_by_distinct_class_and_abstains_on_short_margin():
    config = {
        "labels": ["bab-mansour", "bab-mansour", "agdal", "agdal"],
        "ranking": "top2",
        "thresholds": {"monument": 0.7},
        "margins": {"monument": 0.1},
    }
    # bab-mansour has two strong distinct references; the class is ranked once.
    result = rank(np.array([0.91, 0.89, 0.72, 0.71]), config, "monument", {"bab-mansour", "agdal"})
    assert result["status"] == "candidate"
    assert result["candidates"][0]["id"] == "bab-mansour"
    assert abs(result["candidates"][0]["score"] - 0.9) < 1e-6

    # The second class is distinct; close class scores must abstain.
    result = rank(np.array([0.91, 0.89, 0.88, 0.87]), config, "monument", {"bab-mansour", "agdal"})
    assert result == {"status": "uncertain", "candidates": []}


def test_top2_handles_single_reference_class():
    config = {"labels": ["qara", "agdal", "agdal"], "ranking": "top2",
              "thresholds": {"monument": 0.8}, "margins": {"monument": 0.05}}
    result = rank(np.array([0.9, 0.6, 0.5]), config, "monument", {"qara", "agdal"})
    assert result["status"] == "candidate"
    assert result["candidates"][0]["id"] == "qara"


def test_top2_accepts_exact_float32_threshold_and_margin_boundaries():
    config = {"labels": ["qara", "agdal"], "ranking": "top2",
              "thresholds": {"monument": 0.9}, "margins": {"monument": 0.1}}
    result = rank(np.array([0.9, 0.8], dtype=np.float32), config, "monument", {"qara", "agdal"})
    assert result["status"] == "candidate"
    assert result["candidates"][0]["id"] == "qara"


def test_ridge_runtime_requires_score_margin_and_clip_similarity_gates():
    config = {"method": "ridge_clip_v2", "class_labels": ["qara", "agdal"],
              "clip_reference_labels": ["qara", "qara", "agdal"],
              "thresholds": {"monument": {"ridge": 0.2, "margin": 0.1, "clip_similarity": 0.75}}}
    scores = {"ridge": np.array([0.6, 0.2]), "clip": np.array([0.8, 0.77, 0.4])}
    assert rank(scores, config, "monument", {"qara", "agdal"})["candidates"][0]["id"] == "qara"
    tied = {"ridge": np.array([0.6, 0.6]), "clip": np.array([0.9, 0.9, 0.2])}
    assert rank(tied, config, "monument", {"qara", "agdal"}) == {"status": "uncertain", "candidates": []}
    low_clip = {"ridge": np.array([0.6, 0.2]), "clip": np.array([0.71, 0.70, 0.4])}
    assert rank(low_clip, config, "monument", {"qara", "agdal"})["status"] == "uncertain"


def test_ridge_clip_fusion_runtime_and_grouped_cv_are_deterministic():
    config = {"method": "ridge_clip_v2", "class_labels": ["agdal", "qara"],
              "clip_reference_labels": ["agdal", "qara"], "fusion_weight": 0.75,
              "thresholds": {"monument": {"score": 0.5, "margin": 0.5, "clip_similarity": 0.6}}}
    result = rank({"ridge": np.array([0.8, 0.2]), "clip": np.array([0.9, 0.4])},
                  config, "monument", {"agdal", "qara"})
    assert result["status"] == "candidate"
    assert result["candidates"][0]["id"] == "agdal"

    rows = [{"group": f"g{i}", "label": "a" if i % 2 else "b"} for i in range(20)]
    folds = grouped_folds(rows)
    assert set(folds) == set(range(5))
    assert len(folds) == len(rows)
    assert sorted(Counter(folds).values()) == [4, 4, 4, 4, 4]
    assert all(len({rows[i]['group'] for i in np.flatnonzero(folds == fold)}) == 4 for fold in range(5))
    labels = ["a", "b"]
    model = fit_ridge(np.array([[1., 0.], [.9, .1], [0., 1.], [.1, .9]]),
                      np.array([0, 0, 1, 1]), .1, labels)
    assert np.isfinite(predict(model, np.eye(2))).all()


def test_monument_only_candidate_keeps_historical_other_kind_runtime(monkeypatch, tmp_path):
    import json
    from tourismo import vision

    candidate = tmp_path / "candidate.json"
    candidate.write_text(json.dumps({"method": "ridge_clip_v2", "class_labels": ["bab-mansour"]}), encoding="utf-8")
    base = {"labels": ["zellige"], "thresholds": {"artisanat": .8}, "method": "clip",
            "model_version": "sha256:legacy"}
    monkeypatch.setattr(vision, "load_model", lambda: (base, object()))
    monkeypatch.setattr(vision, "scores", lambda *args: [0.9])
    monkeypatch.setenv("TOURISMO_VISION_CANDIDATE", str(candidate))
    result = vision.recognize(None, "artisanat", {"zellige"})
    assert result["status"] == "candidate"
    assert result["candidates"][0]["id"] == "zellige"
    assert result["model_version"] == "sha256:legacy"
