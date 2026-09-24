from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple

import numpy as np


@dataclass
class TactileSequence:
    frames: np.ndarray
    label: int
    metadata: dict


def Gaussian_contact_map(height: int = 32, width: int = 32, center_x: float | None = None, center_y: float | None = None, strength: float = 1.0) -> np.ndarray:
    """Generate a synthetic contact map with a Gaussian pressure blob."""
    y, x = np.mgrid[0:height, 0:width]
    if center_x is None:
        center_x = width / 2.0
    if center_y is None:
        center_y = height / 2.0
    sigma_x = width / 8.0
    sigma_y = height / 8.0
    gauss = strength * np.exp(-(((x - center_x) ** 2) / (2 * sigma_x ** 2) + ((y - center_y) ** 2) / (2 * sigma_y ** 2)))
    return gauss.astype(float)


def generate_tactile_sequence(sequence_length: int = 20, height: int = 32, width: int = 32, ready: bool = True, seed: int | None = None) -> np.ndarray:
    """Generate a synthetic tactile image sequence with evolving contact strength.

    Positive samples are interpreted as the human taking the object: the contact becomes more stable and stronger over time.
    Negative samples have weaker and more unstable pressure patterns.
    """
    rng = np.random.default_rng(seed)
    frames = []
    for t in range(sequence_length):
        progress = (t + 1) / max(sequence_length, 1)
        base_strength = 0.6 + progress * (0.8 if ready else 0.2)
        center_x = width / 2 + 2 * np.sin(t / 2.2)
        center_y = height / 2 + 2 * np.cos(t / 3.0)
        noise = rng.normal(0.0, 0.05, size=(height, width))
        frame = Gaussian_contact_map(height, width, center_x, center_y, strength=base_strength) + noise
        frame = np.clip(frame, 0.0, 2.0)
        frames.append(frame)
    return np.stack(frames, axis=0)


def generate_contact_map_dataset(
    num_samples: int = 200,
    sequence_length: int = 20,
    height: int = 32,
    width: int = 32,
    positive_fraction: float = 0.5,
    seed: int = 42,
) -> Tuple[np.ndarray, np.ndarray, List[dict]]:
    """Generate an image-based tactile dataset in the shape (N, T, H, W)."""
    rng = np.random.default_rng(seed)
    n_pos = int(num_samples * positive_fraction)
    n_neg = num_samples - n_pos

    X = []
    y = []
    metadata = []

    for i in range(n_pos):
        frames = generate_tactile_sequence(sequence_length=sequence_length, height=height, width=width, ready=True, seed=i + 10)
        frames += rng.normal(0.0, 0.06, size=frames.shape)
        X.append(frames)
        y.append(1)
        metadata.append({"source": "tactile_positive", "trial_id": i, "sequence_length": sequence_length})

    for i in range(n_neg):
        frames = generate_tactile_sequence(sequence_length=sequence_length, height=height, width=width, ready=False, seed=i + 1000)
        frames *= 0.5
        frames += rng.normal(0.0, 0.10, size=frames.shape)
        X.append(frames)
        y.append(0)
        metadata.append({"source": "tactile_negative", "trial_id": i, "sequence_length": sequence_length})

    return np.asarray(X, dtype=float), np.asarray(y, dtype=int), metadata
