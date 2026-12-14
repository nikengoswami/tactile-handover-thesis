"""Online release decision: feed one synchronized reading per tactile frame, get a ReleaseDecision.

Computes exactly what ReleaseModel.proba computes offline (same baseline, same causal window), so
offline results carry over to the robot. With raw_tactile=True it takes raw GelSight images and
turns them into contact maps the way recorder.build_trial does (|frame - mean of first frames|).
"""
from __future__ import annotations

import numpy as np

from .release_experiment import ReleaseModel, contact_centroid
from .release_policy import ReleaseDecision, ThresholdReleasePolicy


class OnlineReleaser:
    def __init__(self, model: ReleaseModel, raw_tactile: bool = False):
        self.model, self.raw_tactile = model, raw_tactile
        self.policy = ThresholdReleasePolicy(threshold=model.threshold)
        self.pending: list[tuple] = []  # readings before the baseline is known
        self.rows: list[np.ndarray] = []
        self.baseline: np.ndarray | None = None
        self.reference: np.ndarray | None = None

    def _row(self, tactile, wrench, proprio) -> np.ndarray:
        blocks = []
        if "tactile" in self.model.parts:
            frame = np.asarray(tactile, float)
            if self.raw_tactile:
                frame = np.abs(frame - self.reference)
            blocks.append(contact_centroid(frame[None])[0])
        if "ft" in self.model.parts:
            blocks.append(np.asarray(wrench, float))
        if "proprio" in self.model.parts:
            blocks.append(np.asarray(proprio, float))
        return np.concatenate(blocks)

    def step(self, tactile, wrench=None, proprio=None) -> ReleaseDecision:
        tactile = np.asarray(tactile, float)
        if tactile.ndim == 3:  # colour image -> grey, as in build_trial
            tactile = tactile.mean(axis=-1)
        n = self.model.baseline_frames
        if self.baseline is None:
            self.pending.append((tactile, wrench, proprio))
            if len(self.pending) < n:
                return ReleaseDecision(should_release=False, probability=0.0, cutoff=self.model.threshold)
            if self.raw_tactile:
                self.reference = np.mean([p[0] for p in self.pending], axis=0)
            self.rows = [self._row(*p) for p in self.pending]
            self.baseline = np.mean(self.rows, axis=0)
            self.pending = []
        else:
            self.rows.append(self._row(tactile, wrench, proprio))
            self.rows = self.rows[-self.model.window:]
        w = np.asarray(self.rows[-self.model.window:]) - self.baseline
        feats = np.concatenate([w[-1], w[-1] - w[0], w.std(axis=0)])
        return self.policy.decide(float(self.model.proba_features(feats[None])[0]))
