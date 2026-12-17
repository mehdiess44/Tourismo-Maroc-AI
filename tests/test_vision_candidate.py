import numpy as np

from tourismo.vision import rank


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
