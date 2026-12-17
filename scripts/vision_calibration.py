"""Bounded search over score, margin and similarity thresholds."""
from itertools import islice, product
import math

import numpy as np


def summarize(accepted, top_class, y, labels, cutoffs):
    n = len(labels)
    truth = np.where(y < 0, n, y)
    prediction = np.where(accepted, top_class, n)
    matrix = np.zeros((n + 1, n + 1), dtype=int)
    np.add.at(matrix, (truth, prediction), 1)
    classes = {}
    for i, label in enumerate(labels):
        hits = int(matrix[i, i])
        refused = int(matrix[i, n])
        support = int(matrix[i].sum())
        predicted = int(matrix[:, i].sum())
        answers = support - refused
        classes[label] = dict(support=support, answers=answers, errors=answers-hits,
                              abstentions=refused, precision=hits/predicted if predicted else None,
                              recall=hits/support if support else None,
                              coverage=answers/support if support else 0,
                              f1=2*hits/(support+predicted) if support+predicted else 0)
    return dict(
        ridge_threshold=float(cutoffs[0]), margin_threshold=float(cutoffs[1]),
        clip_similarity_threshold=float(cutoffs[2]), confusion=matrix.tolist(), classes=classes,
        unknown_false_accepts=int(accepted[y < 0].sum()),
        known_coverage=float(accepted[y >= 0].mean()), min_class_coverage=min(c["coverage"] for c in classes.values()),
        answered_precision=float(np.sum(accepted & (top_class == y)) / max(1, accepted.sum())),
        min_class_precision=min(c["precision"] or 0 for c in classes.values()),
        macro_f1=float(np.mean([c["f1"] for c in classes.values()])),
        wrong_known_answers=sum(c["errors"] for c in classes.values()),
        answered=int(accepted.sum()),
        goal_pass=(all(c["coverage"] >= .70 and (c["precision"] or 0) >= .95 for c in classes.values())
                   and not accepted[y < 0].any()),
    )


def calibrate(scores, similarities, y, labels, *, runtime=False):
    """Keep only the winning thresholds and one representative per frontier point."""
    if scores.shape != similarities.shape or len(scores) != len(y) or not (
        np.isfinite(scores).all() and np.isfinite(similarities).all()
    ):
        raise ValueError("Invalid calibration inputs")
    order = np.argsort(-scores, axis=1, kind="stable")
    row = np.arange(len(y))
    winner = order[:, 0]
    top = scores[row, winner]
    second = scores[row, order[:, 1]]
    margin = top - second
    sim = similarities[row, winner]
    epsilon = 1e-7 if runtime else 0.0
    features = np.stack([top, margin, sim], axis=1)
    if runtime:
        # Midpoints leave space for float32 ONNX and float64 scoring differences.
        # Each distinct score boundary still has one representative.
        axes = []
        for column in features.T:
            values = np.unique(column)
            axes.append(np.r_[values[0] - 1e-6, (values[1:] + values[:-1]) / 2, values[-1] + 1e-6])
    else:
        axes = [sorted(set(column.tolist()) | {math.nextafter(float(max(column)), math.inf)})
                for column in features.T]

    known = y >= 0
    correct = winner == y
    actual = (y[:, None] == np.arange(len(labels))).astype(np.int32)
    predicted = (winner[:, None] == np.arange(len(labels))).astype(np.int32)
    true_positive = predicted * correct[:, None]
    support = actual.sum(axis=0)
    if not np.all(support):
        raise ValueError("Each class must be present in calibration")
    grid = iter(product(*axes))
    points = {}
    best_key = None
    while chunk := list(islice(grid, 4096)):
        cuts = np.asarray(chunk)
        accepted = (features[None] + epsilon >= cuts[:, None]).all(axis=2)
        if runtime:
            accepted &= margin > epsilon
        accept = accepted.astype(np.int32)
        n_known = accept @ known
        n_unknown = accept @ ~known
        tp = accept @ true_positive
        hits = tp.sum(axis=1)
        wrong = n_known - hits
        class_answers = accept @ actual
        class_predictions = accept @ predicted
        f1 = np.mean(2 * tp / (class_predictions + support), axis=1)
        minimum = np.min(class_answers / support, axis=1)
        min_precision = np.min(tp / np.maximum(1, class_predictions), axis=1)
        precision = hits / np.maximum(1, n_known + n_unknown)
        feasible = (minimum >= .70) & (min_precision >= .95) & (n_unknown == 0)
        for i in range(len(chunk)):
            key = (bool(feasible[i]), -int(n_unknown[i]), -int(wrong[i]), float(minimum[i]),
                   float(f1[i]), int(n_known[i]), *(-v for v in chunk[i]))
            if best_key is None or key > best_key:
                best_key = key
                best = summarize(accepted[i], winner, y, labels, chunk[i])
            point = (int(n_known[i]), float(precision[i]), int(n_unknown[i]))
            if point not in points or f1[i] > points[point]["macro_f1"]:
                points[point] = summarize(accepted[i], winner, y, labels, chunk[i])

    frontier = []
    for (coverage, precision, fp), item in sorted(points.items(), key=lambda p: (-p[0][0], p[0][2], -p[0][1])):
        if not any(other["known_coverage"] >= coverage / known.sum() and
                   other["answered_precision"] >= precision and
                   other["unknown_false_accepts"] <= fp for other in frontier):
            frontier.append(item)
    return best, frontier, math.prod(map(len, axes)), order, top, second, margin, sim
