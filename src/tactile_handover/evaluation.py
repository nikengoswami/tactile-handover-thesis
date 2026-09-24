from __future__ import annotations

from typing import Dict, Iterable

import numpy as np


def compute_confusion_counts(y_true: Iterable[int], y_pred: Iterable[int]) -> Dict[str, int]:
    y_true = np.asarray(list(y_true), dtype=int)
    y_pred = np.asarray(list(y_pred), dtype=int)

    tp = int(np.sum((y_true == 1) & (y_pred == 1)))
    tn = int(np.sum((y_true == 0) & (y_pred == 0)))
    fp = int(np.sum((y_true == 0) & (y_pred == 1)))
    fn = int(np.sum((y_true == 1) & (y_pred == 0)))

    return {
        "tp": tp,
        "tn": tn,
        "fp": fp,
        "fn": fn,
    }


def release_readiness_score(probabilities: np.ndarray) -> float:
    """Return a scalar readiness estimate from predicted positive probability."""
    if probabilities.size == 0:
        return 0.0
    return float(np.mean(probabilities[:, 1]))
