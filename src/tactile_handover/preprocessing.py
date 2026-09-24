from __future__ import annotations

from typing import Iterable, List, Tuple

import numpy as np


def normalize_frame(frame: np.ndarray) -> np.ndarray:
    """Normalize a single tactile frame to [0, 1]."""
    arr = np.asarray(frame, dtype=float)
    if arr.size == 0:
        return arr
    arr_min = np.min(arr)
    arr_max = np.max(arr)
    if np.isclose(arr_max, arr_min):
        return np.zeros_like(arr)
    return (arr - arr_min) / (arr_max - arr_min)


def contact_mask(frame: np.ndarray, threshold: float = 0.2) -> np.ndarray:
    """Return a binary mask when the frame exceeds a contact threshold."""
    norm = normalize_frame(frame)
    return (norm > threshold).astype(float)


def frame_contact_stats(frame: np.ndarray, threshold: float = 0.2) -> np.ndarray:
    """Compute compact statistics for one tactile frame."""
    raw = np.asarray(frame, dtype=float)
    if raw.ndim == 1 and raw.size == 1:
        value = float(raw[0])
        return np.array([
            value,
            0.0,
            value,
            0.0,
            0.0,
            float(value > threshold),
        ], dtype=float)

    norm = normalize_frame(frame)
    mask = contact_mask(frame, threshold)
    if np.sum(mask) == 0:
        return np.zeros(6, dtype=float)

    if mask.ndim == 1:
        x_coords = np.flatnonzero(mask).astype(float)
        y_coords = np.zeros_like(x_coords)
    else:
        ys, xs = np.nonzero(mask)
        x_coords = xs.astype(float)
        y_coords = ys.astype(float)
    patch = norm[mask > 0]

    return np.array([
        float(np.mean(patch)),
        float(np.std(patch)),
        float(np.max(patch)),
        float(np.mean(x_coords)),
        float(np.mean(y_coords)),
        float(np.sum(mask)),
    ], dtype=float)


def sequence_contact_features(sequence: np.ndarray, threshold: float = 0.2) -> np.ndarray:
    """Convert a tactile sequence to a compact feature vector.

    The feature vector aims to capture contact increase, spatial spread,
    and temporal stability over the window.
    """
    arr = np.asarray(sequence, dtype=float)
    if arr.ndim == 1:
        arr = arr.reshape(-1, 1)

    if arr.size == 0:
        return np.zeros(12, dtype=float)

    per_frame = []
    for frame in arr:
        per_frame.append(frame_contact_stats(frame, threshold=threshold))
    per_frame = np.asarray(per_frame, dtype=float)

    if per_frame.shape[0] == 0:
        return np.zeros(12, dtype=float)

    # Derive temporal summary statistics
    mean_vals = np.mean(per_frame, axis=0)
    std_vals = np.std(per_frame, axis=0)
    final_vals = per_frame[-1]
    first_vals = per_frame[0]
    delta = final_vals - first_vals

    feature = np.concatenate([
        mean_vals,
        std_vals,
        final_vals,
        delta,
    ])

    if feature.size < 12:
        pad = np.zeros(12 - feature.size, dtype=float)
        return np.concatenate([feature, pad])
    return feature[:12]


def extract_sequence_dataset(sequences: Iterable[np.ndarray], threshold: float = 0.2) -> List[np.ndarray]:
    """Apply preprocessing to a list of tactile sequences."""
    features = []
    for seq in sequences:
        features.append(sequence_contact_features(seq, threshold=threshold))
    return features


def build_contact_dataset(frame_sequences: np.ndarray, threshold: float = 0.2) -> np.ndarray:
    """Construct a dataset matrix from several tactile sequences."""
    return np.vstack(extract_sequence_dataset(frame_sequences, threshold=threshold))
