from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Iterable, List

import numpy as np


class FailureScenario(str, Enum):
    READY = "ready"
    HESITATION = "hesitation"
    SLIP = "slip"
    LATE_CONTACT = "late_contact"


@dataclass
class ScenarioTrial:
    sequence: np.ndarray
    scenario: str
    expected_release: bool
    target_release_time: int


class ScenarioSimulator:
    """Generate tactile-like sequences with interpretable handover failures."""

    def __init__(self, sequence_length: int = 40, seed: int = 42):
        if sequence_length < 10:
            raise ValueError("sequence_length must be at least 10")
        self.sequence_length = sequence_length
        self.rng = np.random.default_rng(seed)

    def generate(self, scenario: FailureScenario) -> ScenarioTrial:
        time = np.arange(self.sequence_length, dtype=float)
        noise = self.rng.normal(0.0, 0.06, size=self.sequence_length)
        target_release_time = int(self.sequence_length * 0.72)

        if scenario is FailureScenario.READY:
            signal = np.linspace(0.2, 1.2, self.sequence_length) + noise
            expected_release = True
        elif scenario is FailureScenario.HESITATION:
            signal = 0.35 + 0.12 * np.sin(time / 2.5) + noise
            expected_release = False
        elif scenario is FailureScenario.SLIP:
            signal = np.linspace(0.2, 1.1, self.sequence_length) + noise
            signal[-10:] *= 0.35
            expected_release = False
        elif scenario is FailureScenario.LATE_CONTACT:
            signal = np.full(self.sequence_length, 0.18) + noise
            start = self.sequence_length // 2
            signal[start:] += np.linspace(0.0, 0.95, self.sequence_length - start)
            target_release_time = self.sequence_length - 5
            expected_release = True
        else:
            raise ValueError(f"Unsupported scenario: {scenario}")

        return ScenarioTrial(
            sequence=np.clip(signal, 0.0, 2.0),
            scenario=scenario.value,
            expected_release=expected_release,
            target_release_time=target_release_time,
        )

    def generate_batch(self, scenarios: Iterable[FailureScenario]) -> List[ScenarioTrial]:
        return [self.generate(scenario) for scenario in scenarios]