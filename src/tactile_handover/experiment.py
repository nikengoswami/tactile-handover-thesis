from __future__ import annotations

from dataclasses import dataclass
from typing import List

import numpy as np


@dataclass
class HandoverTrial:
    id: int
    sequence: np.ndarray
    target_release_time: int
    is_ready: bool
    metadata: dict


class TrialSimulator:
    """A simple simulator for robot-to-human handover release timing experiments."""

    def __init__(self, sequence_length: int = 40, seed: int = 42):
        self.sequence_length = sequence_length
        self.rng = np.random.default_rng(seed)

    def simulate_trial(self, trial_id: int, ready_to_take: bool = True) -> HandoverTrial:
        seq = self.rng.normal(0.0, 0.08, size=self.sequence_length)
        time_indices = np.arange(self.sequence_length)

        if ready_to_take:
            latent = np.linspace(0.2, 1.2, self.sequence_length)
            target_release_time = int(self.sequence_length * 0.72)
            seq = latent + 0.3 * np.sin(time_indices / 4.0) + seq
        else:
            latent = 0.25 + 0.25 * np.sin(time_indices / 8.0)
            target_release_time = int(self.sequence_length * 0.3)
            seq = latent + self.rng.normal(0.0, 0.15, size=self.sequence_length)

        seq = np.clip(seq, 0.0, 2.0)
        return HandoverTrial(
            id=trial_id,
            sequence=seq,
            target_release_time=target_release_time,
            is_ready=ready_to_take,
            metadata={"ready_to_take": ready_to_take, "sequence_length": self.sequence_length},
        )

    def simulate_batch(self, num_trials: int = 100, positive_fraction: float = 0.5) -> List[HandoverTrial]:
        n_positive = int(num_trials * positive_fraction)
        trials = []
        for i in range(num_trials):
            ready = i < n_positive
            trials.append(self.simulate_trial(i, ready_to_take=ready))
        return trials


def evaluate_release_decision(trials: List[HandoverTrial], threshold: float = 0.6) -> dict:
    """Evaluate a simple threshold policy over simulated handover trials."""
    correct = 0
    true_positives = 0
    false_positives = 0
    false_negatives = 0
    total = len(trials)

    for trial in trials:
        score = float(np.mean(trial.sequence))
        predicted_ready = score >= threshold
        if predicted_ready and trial.is_ready:
            true_positives += 1
            correct += 1
        elif predicted_ready and not trial.is_ready:
            false_positives += 1
        elif not predicted_ready and not trial.is_ready:
            correct += 1
        else:
            false_negatives += 1

    return {
        "total_trials": total,
        "accuracy": correct / max(total, 1),
        "true_positives": true_positives,
        "false_positives": false_positives,
        "false_negatives": false_negatives,
        "threshold": threshold,
    }
