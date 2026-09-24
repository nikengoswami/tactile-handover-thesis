from __future__ import annotations

from typing import List, Tuple

import numpy as np


def generate_overlapping_dataset(
    num_samples: int = 300,
    sequence_length: int = 40,
    positive_fraction: float = 0.5,
    seed: int = 42,
) -> Tuple[np.ndarray, np.ndarray, List[dict]]:
    """Generate tactile sequences with overlapping ready/not-ready signals.

    Both classes contain rising contact, but their amplitudes, slopes, and noise
    overlap. This is intended to expose model uncertainty and failure cases.
    """
    if num_samples <= 0 or sequence_length < 2:
        raise ValueError("num_samples must be positive and sequence_length at least 2")
    rng = np.random.default_rng(seed)
    n_positive = int(num_samples * positive_fraction)
    labels = np.asarray([1] * n_positive + [0] * (num_samples - n_positive), dtype=int)
    rng.shuffle(labels)
    progress = np.linspace(0.0, 1.0, sequence_length)
    sequences = []
    metadata = []

    for index, label in enumerate(labels):
        if label:
            amplitude = rng.uniform(0.72, 0.98)
            slope = rng.uniform(0.28, 0.55)
        else:
            amplitude = rng.uniform(0.52, 0.86)
            slope = rng.uniform(0.18, 0.48)
        baseline = rng.uniform(0.05, 0.18)
        oscillation = rng.uniform(0.02, 0.12) * np.sin(progress * 4.0 * np.pi + rng.uniform(0, 2 * np.pi))
        noise = rng.normal(0.0, 0.10, size=sequence_length)
        sequence = baseline + amplitude * progress + slope * progress + oscillation + noise
        sequences.append(np.clip(sequence, 0.0, 2.0))
        metadata.append({
            "source": "overlapping_synthetic",
            "trial_id": index,
            "label": int(label),
        })

    return np.asarray(sequences, dtype=float), labels, metadata