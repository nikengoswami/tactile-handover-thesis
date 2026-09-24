from __future__ import annotations

from typing import Dict

import numpy as np

from src.tactile_handover.features import extract_window_features
from src.tactile_handover.software_evaluation import evaluate_feature_set


def perturb_sequences(
    sequences: np.ndarray,
    noise_std: float = 0.0,
    dropout_fraction: float = 0.0,
    scale: float = 1.0,
    seed: int = 42,
) -> np.ndarray:
    """Apply deterministic sensor noise, dropout, and scale changes."""
    if not 0.0 <= dropout_fraction <= 1.0:
        raise ValueError("dropout_fraction must be between 0 and 1")
    if noise_std < 0.0 or scale < 0.0:
        raise ValueError("noise_std and scale must be non-negative")

    rng = np.random.default_rng(seed)
    arr = np.asarray(sequences, dtype=float).copy() * scale
    if noise_std:
        arr += rng.normal(0.0, noise_std, size=arr.shape)
    if dropout_fraction:
        dropped = rng.random(arr.shape) < dropout_fraction
        arr[dropped] = 0.0
    return np.clip(arr, 0.0, None)


def _participant_shift(sequences: np.ndarray, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    arr = np.asarray(sequences, dtype=float).copy()
    sequence_scales = rng.uniform(0.8, 1.2, size=(arr.shape[0],) + (1,) * (arr.ndim - 1))
    sequence_bias = rng.normal(0.0, 0.04, size=(arr.shape[0],) + (1,) * (arr.ndim - 1))
    return np.clip(arr * sequence_scales + sequence_bias, 0.0, None)


def _evaluate(sequences: np.ndarray, labels: np.ndarray, seed: int) -> dict:
    features = np.vstack(extract_window_features(sequences))
    return evaluate_feature_set(features, labels, seed=seed)


def run_robustness_suite(sequences: np.ndarray, labels: np.ndarray, seed: int = 42) -> Dict[str, dict]:
    """Evaluate clean, noisy, dropped-frame, and participant-shifted data."""
    arr = np.asarray(sequences, dtype=float)
    return {
        "clean": _evaluate(arr, labels, seed),
        "noisy": _evaluate(perturb_sequences(arr, noise_std=0.12, seed=seed), labels, seed),
        "dropout": _evaluate(perturb_sequences(arr, dropout_fraction=0.15, seed=seed), labels, seed),
        "participant_shift": _evaluate(_participant_shift(arr, seed), labels, seed),
    }