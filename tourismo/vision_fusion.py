"""Scoring operations shared by the campaign and the recognition API."""
import numpy as np


def normalize_embedding(vector):
    norm = np.linalg.norm(vector)
    if not np.isfinite(norm) or norm <= 0:
        raise ValueError("Vecteur CLIP invalide.")
    return vector / norm


def standardize(values):
    return (values - values.mean(axis=-1, keepdims=True)) / (values.std(axis=-1, keepdims=True) + 1e-9)


def fuse(ridge, similarities, weight):
    return weight * standardize(ridge) + (1 - weight) * standardize(similarities)
