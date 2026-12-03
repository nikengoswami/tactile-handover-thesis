from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import numpy as np


@dataclass
class TactileTrial:
    """A synchronized tactile recording and its handover annotation."""

    trial_id: str
    tactile: np.ndarray
    timestamps: np.ndarray
    release_time: int | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    wrench: np.ndarray | None = None  # (T, 6) wrist F/T: Fx, Fy, Fz, Tx, Ty, Tz
    proprio: np.ndarray | None = None  # (T, k) robot state, e.g. joints, gripper width

    def __post_init__(self) -> None:
        self.tactile = np.asarray(self.tactile, dtype=float)
        self.timestamps = np.asarray(self.timestamps, dtype=float)
        if self.tactile.ndim < 2:
            raise ValueError("tactile data must have a time dimension and frame/features")
        if self.timestamps.ndim != 1 or self.timestamps.shape[0] != self.tactile.shape[0]:
            raise ValueError("timestamps must have one value per tactile frame")
        if self.release_time is not None and not 0 <= self.release_time <= self.tactile.shape[0]:
            raise ValueError("release_time must fall within the trial")
        if self.wrench is not None:
            self.wrench = np.asarray(self.wrench, dtype=float)
            if self.wrench.shape != (self.tactile.shape[0], 6):
                raise ValueError("wrench must have shape (frames, 6)")
        if self.proprio is not None:
            self.proprio = np.asarray(self.proprio, dtype=float)
            if self.proprio.ndim != 2 or self.proprio.shape[0] != self.tactile.shape[0]:
                raise ValueError("proprio must have shape (frames, k)")

    def model_input(self) -> np.ndarray:
        """Per-frame concatenation of flattened tactile, wrench and proprio."""
        parts = [self.tactile.reshape(self.tactile.shape[0], -1)]
        parts += [p for p in (self.wrench, self.proprio) if p is not None]
        return np.hstack(parts)


def align_stream(src_times: np.ndarray, values: np.ndarray, dst_times: np.ndarray) -> np.ndarray:
    """Linearly resample a (N, k) sensor stream onto dst_times, e.g. 1 kHz F/T onto GelSight frames."""
    values = np.asarray(values, dtype=float)
    flat = values.reshape(values.shape[0], -1)
    out = np.column_stack([np.interp(dst_times, src_times, flat[:, j]) for j in range(flat.shape[1])])
    return out.reshape((len(dst_times),) + values.shape[1:])


def save_trial(path: str | Path, trial: TactileTrial) -> None:
    """Persist a trial as a portable NumPy archive."""
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    metadata = {
        "trial_id": trial.trial_id,
        "release_time": trial.release_time,
        "metadata": trial.metadata,
    }
    optional = {k: v for k, v in (("wrench", trial.wrench), ("proprio", trial.proprio)) if v is not None}
    np.savez_compressed(
        output_path,
        tactile=trial.tactile,
        timestamps=trial.timestamps,
        metadata=json.dumps(metadata),
        **optional,
    )


def load_trial(path: str | Path) -> TactileTrial:
    """Load a trial saved by :func:`save_trial`."""
    input_path = Path(path)
    with np.load(input_path, allow_pickle=False) as archive:
        metadata = json.loads(str(archive["metadata"]))
        return TactileTrial(
            trial_id=str(metadata["trial_id"]),
            tactile=archive["tactile"],
            timestamps=archive["timestamps"],
            release_time=metadata.get("release_time"),
            metadata=dict(metadata.get("metadata", {})),
            wrench=archive["wrench"] if "wrench" in archive else None,
            proprio=archive["proprio"] if "proprio" in archive else None,
        )


def build_sliding_windows(
    sequence: np.ndarray,
    window_size: int,
    stride: int = 1,
    release_time: int | None = None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Create fixed-size windows and optional readiness labels.

    A window is labeled ready when it reaches the annotated release time. A
    window ending exactly at the event remains pre-release, avoiding leakage
    from an event that has not yet been observed by the decision step.
    """
    arr = np.asarray(sequence, dtype=float)
    if arr.ndim == 0 or arr.shape[0] < window_size:
        raise ValueError("sequence must contain at least one complete window")
    if window_size <= 0 or stride <= 0:
        raise ValueError("window_size and stride must be positive")
    if release_time is not None and not 0 <= release_time <= arr.shape[0]:
        raise ValueError("release_time must fall within the sequence")

    starts = np.arange(0, arr.shape[0] - window_size + 1, stride, dtype=int)
    windows = np.stack([arr[start:start + window_size] for start in starts])
    if release_time is None:
        labels = np.full(starts.shape, -1, dtype=int)
    else:
        labels = (starts + window_size > release_time).astype(int)
    return windows, labels, starts