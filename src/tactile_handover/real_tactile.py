from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, List, Tuple

import numpy as np

from src.tactile_handover.preprocessing import sequence_contact_features


def estimate_release_label(sequence: np.ndarray, threshold: float = 0.55) -> int:
    """Estimate whether a real tactile sequence indicates a ready-to-release state.

    The label is derived from the contact intensity and temporal growth across the
    window. Sequences that sustain a strong contact signal and rise over time are
    treated as ready-to-release; weak or unstable contact remains negative.
    """
    arr = np.asarray(sequence, dtype=float)
    if arr.size == 0:
        return 0

    if arr.ndim == 1:
        signals = arr
    elif arr.ndim == 2 and arr.shape[1] == 1:
        signals = arr[:, 0]
    else:
        signals = arr.reshape(arr.shape[0], -1)

    # Aggregate contact intensity across the sequence and reward a rising trend.
    contact_strength = float(np.mean(signals))
    if signals.ndim == 1 and signals.size > 1:
        trend = float(np.mean(np.diff(signals)))
    else:
        trend = float(np.mean(np.diff(signals, axis=0))) if signals.shape[0] > 1 else 0.0

    score = contact_strength + max(trend, 0.0)
    return int(score >= threshold)


def build_real_dataset(
    sequences: Iterable[np.ndarray],
    threshold: float = 0.2,
    readiness_threshold: float = 0.55,
) -> Tuple[np.ndarray, np.ndarray, List[dict]]:
    """Build a compact feature matrix and labels for real tactile sequences."""
    X: List[np.ndarray] = []
    y: List[int] = []
    metadata: List[dict] = []

    for idx, seq in enumerate(sequences):
        arr = np.asarray(seq, dtype=float)
        X.append(sequence_contact_features(arr, threshold=threshold))
        label = estimate_release_label(arr, threshold=readiness_threshold)
        y.append(label)
        metadata.append({
            "source": "real_tactile",
            "sequence_index": idx,
            "shape": list(arr.shape),
            "label": label,
        })

    if not X:
        return np.empty((0, 12), dtype=float), np.asarray([], dtype=int), []

    return np.vstack(X), np.asarray(y, dtype=int), metadata


def load_tactile_sequences(input_path: str | Path) -> List[np.ndarray]:
    """Load sequences from one NumPy file or a directory of trial files.

    Supported layouts are ``(N, T)``, ``(N, T, H, W)``, ``(N, T, F)``, and a
    directory containing one ``.npy`` file per trial. A single ``(T, H, W)``
    file is treated as one trial.
    """
    path = Path(input_path)
    if not path.exists():
        raise FileNotFoundError(f"Tactile input not found: {path}")

    if path.is_file():
        data = np.load(path, allow_pickle=False)
        if data.ndim < 2:
            raise ValueError("A tactile sequence must have at least two dimensions")
        if data.ndim == 2:
            return [np.asarray(sequence) for sequence in data]
        if data.ndim in (3, 4):
            return [np.asarray(sequence) for sequence in data]
        raise ValueError(f"Unsupported tactile array shape: {data.shape}")

    files = sorted(path.glob("*.npy"))
    if not files:
        raise ValueError(f"No .npy tactile trial files found in: {path}")
    return [np.load(file, allow_pickle=False) for file in files]


def save_real_dataset(
    output_dir: str | Path,
    features: np.ndarray,
    labels: np.ndarray,
    metadata: List[dict],
) -> None:
    """Save processed real-tactile data in a model-ready directory."""
    folder = Path(output_dir)
    folder.mkdir(parents=True, exist_ok=True)
    np.save(folder / "features.npy", features)
    np.save(folder / "labels.npy", labels)
    with (folder / "metadata.json").open("w", encoding="utf-8") as handle:
        json.dump(metadata, handle, indent=2)