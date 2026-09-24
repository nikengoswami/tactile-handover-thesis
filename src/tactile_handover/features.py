from __future__ import annotations

from typing import Iterable, List

import numpy as np


def temporal_feature_vector(sequence: np.ndarray) -> np.ndarray:
    """Compute a compact temporal feature summary for a tactile contact sequence.

    Args:
        sequence: array of shape (T, F) or (T,) with contact signal values.

    Returns:
        np.ndarray: summary feature vector of length 10.
    """
    arr = np.asarray(sequence, dtype=float)
    if arr.ndim == 1:
        arr = arr.reshape(-1, 1)

    if arr.size == 0:
        return np.zeros(10, dtype=float)

    mean = np.mean(arr, axis=0)
    std = np.std(arr, axis=0)
    maxv = np.max(arr, axis=0)
    minv = np.min(arr, axis=0)
    slope = np.diff(arr, axis=0)
    slope_mag = np.mean(np.abs(slope), axis=0) if arr.shape[0] > 1 else np.zeros(arr.shape[1])

    x = np.concatenate([
        np.asarray(mean, dtype=float).ravel(),
        np.asarray(std, dtype=float).ravel(),
        np.asarray(maxv, dtype=float).ravel(),
        np.asarray(minv, dtype=float).ravel(),
        np.asarray(slope_mag, dtype=float).ravel(),
    ])

    # keep a fixed-size summary by trimming or padding to a stable output dimension
    dim = 10
    if x.size >= dim:
        return x[:dim]
    pad = np.zeros(dim - x.size, dtype=float)
    return np.concatenate([x, pad])


def extract_window_features(sequences: Iterable[np.ndarray]) -> List[np.ndarray]:
    """Apply temporal feature extraction to a list of tactile sequences."""
    features = []
    for seq in sequences:
        features.append(temporal_feature_vector(seq))
    return features


def summarize_contact_map(contact_map: np.ndarray) -> np.ndarray:
    """Create a compact contact summary from a 2D tactile image-like map.

    This can be used for a single frame or a flattened contact map.
    """
    arr = np.asarray(contact_map, dtype=float)
    flat = arr.reshape(-1)
    if flat.size == 0:
        return np.zeros(6, dtype=float)

    return np.array([
        np.mean(flat),
        np.std(flat),
        np.max(flat),
        np.min(flat),
        np.median(flat),
        np.sum(flat),
    ], dtype=float)
