from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple

import numpy as np


@dataclass
class SequenceSample:
    features: np.ndarray
    label: int
    metadata: dict


def generate_synthetic_sequence(length: int = 30, noise_scale: float = 0.1, seed: int | None = None) -> np.ndarray:
    """Create a synthetic contact sequence with a rise-and-plateau readiness pattern."""
    rng = np.random.default_rng(seed)
    time = np.arange(length, dtype=float)
    readiness = np.linspace(0.1, 1.0, length)
    pulse = 0.35 * np.sin(time / max(length, 1) * 3.0)
    signal = readiness + pulse + rng.normal(0.0, noise_scale, size=length)
    return np.clip(signal, 0.0, 2.0)


def generate_realistic_dataset(
    num_samples: int = 300,
    sequence_length: int = 40,
    positive_fraction: float = 0.5,
    seed: int = 42,
) -> Tuple[np.ndarray, np.ndarray, List[dict]]:
    """Generate a more realistic synthetic handover dataset,
    where positive samples exhibit stronger rising contact and clearer readiness dynamics.
    """
    rng = np.random.default_rng(seed)
    n_pos = int(num_samples * positive_fraction)
    n_neg = num_samples - n_pos

    X = []
    y = []
    metadata = []

    for i in range(n_pos):
        seq = generate_synthetic_sequence(sequence_length, noise_scale=0.08, seed=i + 1)
        seq = seq + np.linspace(0.0, 0.7, sequence_length)
        seq += 0.2 * np.random.default_rng(i + 100).normal(size=sequence_length)
        seq = np.clip(seq, 0.0, 2.5)
        X.append(seq)
        y.append(1)
        metadata.append({
            "source": "realistic_positive",
            "sequence_length": sequence_length,
            "trial_id": i,
        })

    for i in range(n_neg):
        seq = generate_synthetic_sequence(sequence_length, noise_scale=0.15, seed=i + 500)
        seq = seq * 0.45 + 0.1 * np.sin(np.linspace(0, 2 * np.pi, sequence_length))
        seq += rng.normal(0.0, 0.12, size=sequence_length)
        seq = np.clip(seq, 0.0, 1.4)
        X.append(seq)
        y.append(0)
        metadata.append({
            "source": "realistic_negative",
            "sequence_length": sequence_length,
            "trial_id": i,
        })

    X_arr = np.asarray(X, dtype=float)
    y_arr = np.asarray(y, dtype=int)
    return X_arr, y_arr, metadata


def generate_synthetic_dataset(
    num_samples: int = 200,
    sequence_length: int = 30,
    positive_fraction: float = 0.5,
    seed: int = 42,
) -> Tuple[np.ndarray, np.ndarray, List[dict]]:
    return generate_realistic_dataset(
        num_samples=num_samples,
        sequence_length=sequence_length,
        positive_fraction=positive_fraction,
        seed=seed,
    )


def save_dataset(data_dir: str | Path, X: np.ndarray, y: np.ndarray, metadata: list[dict]) -> tuple[Path, Path]:
    """Save generated data to disk in simple .npy files."""
    folder = Path(data_dir)
    folder.mkdir(parents=True, exist_ok=True)
    X_path = folder / "X.npy"
    y_path = folder / "y.npy"
    meta_path = folder / "metadata.npy"

    np.save(X_path, X)
    np.save(y_path, y)
    np.save(meta_path, np.asarray(metadata, dtype=object), allow_pickle=True)
    return X_path, y_path
