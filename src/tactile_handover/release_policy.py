from __future__ import annotations

from dataclasses import dataclass
from typing import List

import numpy as np


@dataclass
class ReleaseDecision:
    should_release: bool
    probability: float
    cutoff: float


class ThresholdReleasePolicy:
    """Threshold-based release policy for release readiness prediction."""

    def __init__(self, threshold: float = 0.6, hysteresis: float = 0.05):
        self.threshold = threshold
        self.hysteresis = hysteresis
        self._armed = False

    def decide(self, probability: float) -> ReleaseDecision:
        if probability >= self.threshold + self.hysteresis:
            self._armed = True
        elif probability <= self.threshold - self.hysteresis:
            self._armed = False

        should_release = self._armed and probability >= self.threshold
        return ReleaseDecision(
            should_release=bool(should_release),
            probability=float(probability),
            cutoff=self.threshold,
        )

    def decide_sequence(self, probabilities: List[float]) -> List[ReleaseDecision]:
        return [self.decide(float(p)) for p in probabilities]

    def reset(self) -> None:
        self._armed = False
