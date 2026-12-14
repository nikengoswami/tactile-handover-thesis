"""Trial-level release experiment: which signals let the robot release safely and quickly?

Per-frame signals are taken relative to the first frames (robot holding the object still),
summarised over a short sliding window, fed to a classifier, and run closed-loop through
ThresholdReleasePolicy. Outcomes are counted per trial, the way a handover study reports them.
"""
from __future__ import annotations

from collections import defaultdict
from typing import Callable

import numpy as np

from .models import ReleasePredictor
from .release_policy import ThresholdReleasePolicy
from .trial_data import TactileTrial

MODALITIES = {
    "tactile": ("tactile",),
    "ft": ("ft",),
    "tactile+ft": ("tactile", "ft"),
    "tactile+ft+proprio": ("tactile", "ft", "proprio"),
}


def contact_centroid(frames: np.ndarray) -> np.ndarray:
    """(T, H, W) maps -> (T, 3): centroid x, centroid y, mean intensity (shear proxy + pressure)."""
    frames = np.asarray(frames, dtype=float)
    h, w = frames.shape[1:3]
    mass = frames.sum(axis=(1, 2)) + 1e-9
    ys, xs = np.mgrid[0:h, 0:w]
    cx = (frames * xs).sum(axis=(1, 2)) / mass
    cy = (frames * ys).sum(axis=(1, 2)) / mass
    return np.column_stack([cx, cy, frames.mean(axis=(1, 2))])


def frame_signals(trial: TactileTrial, parts: tuple[str, ...], baseline_frames: int = 5) -> np.ndarray:
    """Per-frame signals for the chosen modalities, minus their value at the start of the trial."""
    blocks = []
    if "tactile" in parts:
        blocks.append(contact_centroid(trial.tactile))
    if "ft" in parts:
        blocks.append(trial.wrench)
    if "proprio" in parts:
        blocks.append(trial.proprio)
    sig = np.hstack(blocks)
    return sig - sig[:baseline_frames].mean(axis=0)


def window_features(sig: np.ndarray, window: int) -> np.ndarray:
    """(T, k) -> (T, 3k): current value, change over the window, std over the window. Causal."""
    out = np.zeros((sig.shape[0], 3 * sig.shape[1]))
    for t in range(sig.shape[0]):
        w = sig[max(0, t - window + 1): t + 1]
        out[t] = np.concatenate([w[-1], w[-1] - w[0], w.std(axis=0)])
    return out


def frame_labels(trial: TactileTrial) -> np.ndarray:
    y = np.zeros(trial.tactile.shape[0], dtype=int)
    if trial.release_time is not None:
        y[trial.release_time:] = 1
    return y


def label_from_wrench(trial: TactileTrial, fraction: float = 0.8, smooth: int = 5,
                      baseline_frames: int = 5) -> int | None:
    """Offline safe-release label: first frame where the robot's load (from smoothed wrist Fz,
    non-causal is fine offline) has dropped by `fraction` of the weight held at the start.
    Only frames before the recorded release are searched, because after the gripper opens the
    load drops anyway. None = load never transferred (failed handover, or the robot let go early)."""
    fz = np.convolve(trial.wrench[:, 2], np.ones(smooth) / smooth, mode="same")
    fz0 = trial.wrench[:baseline_frames, 2].mean()
    end = trial.release_time if trial.release_time is not None else len(fz)
    hits = np.flatnonzero(fz[:end] - fz0 >= fraction * -fz0)
    return int(hits[0]) if hits.size else None


def first_release(decisions: np.ndarray) -> int | None:
    hits = np.flatnonzero(decisions)
    return int(hits[0]) if hits.size else None


def score_trials(trials: list[TactileTrial], release_frames: list[int | None], tolerance_s: float = 0.1) -> dict:
    """false_release: released when the human never took the load. early: released more than
    tolerance_s before the safe point. missed: never released in a real handover.
    delay_s: mean signed timing (release - safe point) of the non-early releases."""
    n_fake = sum(t.release_time is None for t in trials)
    n_real = len(trials) - n_fake
    false_rel = early = missed = 0
    delays = []
    for trial, r in zip(trials, release_frames):
        if trial.release_time is None:
            false_rel += r is not None
        elif r is None:
            missed += 1
        else:
            dt = float(trial.timestamps[r] - trial.timestamps[trial.release_time])
            if dt < -tolerance_s:
                early += 1
            else:
                delays.append(dt)
    return {
        "n": len(trials),
        "false_release": false_rel / max(n_fake, 1),
        "early_release": early / max(n_real, 1),
        "missed": missed / max(n_real, 1),
        "unsafe": (false_rel + early) / len(trials),
        "delay_s": float(np.mean(delays)) if delays else float("nan"),
    }


class ReleaseModel:
    """Logistic regression on causal window features of the chosen modalities. Saved as a plain
    .npz (no pickle) so the lab PC can load it with numpy only. Frames before the baseline is
    known get probability 0, which keeps offline scoring identical to the online loop."""

    def __init__(self, parts, window, baseline_frames, threshold, mean, std, coef, intercept):
        self.parts, self.window, self.baseline_frames = tuple(parts), int(window), int(baseline_frames)
        self.threshold = float(threshold)
        self.mean, self.std = np.asarray(mean, float), np.asarray(std, float)
        self.coef, self.intercept = np.asarray(coef, float), float(intercept)

    @classmethod
    def fit(cls, train: list[TactileTrial], parts: tuple[str, ...], window: int = 5,
            threshold: float = 0.6, baseline_frames: int = 5) -> "ReleaseModel":
        X = np.vstack([window_features(frame_signals(t, parts, baseline_frames), window) for t in train])
        y = np.concatenate([frame_labels(t) for t in train])
        mean, std = X.mean(axis=0), X.std(axis=0) + 1e-9
        lr = ReleasePredictor().fit((X - mean) / std, y).model
        return cls(parts, window, baseline_frames, threshold, mean, std, lr.coef_[0], lr.intercept_[0])

    def proba_features(self, feats: np.ndarray) -> np.ndarray:
        z = ((feats - self.mean) / self.std) @ self.coef + self.intercept
        return 1.0 / (1.0 + np.exp(-z))

    def proba(self, trial: TactileTrial) -> np.ndarray:
        p = self.proba_features(window_features(frame_signals(trial, self.parts, self.baseline_frames), self.window))
        p[: self.baseline_frames - 1] = 0.0
        return p

    def release_frame(self, trial: TactileTrial) -> int | None:
        policy = ThresholdReleasePolicy(threshold=self.threshold)
        return first_release(np.array([d.should_release for d in policy.decide_sequence(self.proba(trial))]))

    def save(self, path) -> None:
        np.savez(path, parts=np.array(self.parts), window=self.window, baseline_frames=self.baseline_frames,
                 threshold=self.threshold, mean=self.mean, std=self.std, coef=self.coef, intercept=self.intercept)

    @classmethod
    def load(cls, path) -> "ReleaseModel":
        with np.load(path, allow_pickle=False) as f:
            return cls([str(p) for p in f["parts"]], f["window"], f["baseline_frames"], f["threshold"],
                       f["mean"], f["std"], f["coef"], f["intercept"])


def learned_policy(train: list[TactileTrial], parts: tuple[str, ...], window: int = 5,
                   threshold: float = 0.6) -> Callable[[TactileTrial], int | None]:
    model = ReleaseModel.fit(train, parts, window, threshold)

    def policy(trial: TactileTrial) -> int | None:
        return model.release_frame(trial)

    policy.proba = model.proba  # per-frame release probability, for plots
    policy.model = model
    return policy


def force_rule_fixed(delta_n: float = 2.0) -> Callable[[TactileTrial], int | None]:
    """Release when wrist Fz has risen by a fixed amount (robot feels the load leave)."""
    return lambda trial: first_release(frame_signals(trial, ("ft",))[:, 2] >= delta_n)


def force_rule_relative(fraction: float = 0.8) -> Callable[[TactileTrial], int | None]:
    """Release when the robot's load has dropped by `fraction` of the weight held at the start."""
    def run(trial: TactileTrial) -> int | None:
        fz = trial.wrench[:, 2]
        load0 = -fz[:5].mean()
        return first_release(fz - fz[:5].mean() >= fraction * load0)
    return run


def split_trials(trials: list[TactileTrial], test_fraction: float = 0.3, seed: int = 0):
    idx = np.random.default_rng(seed).permutation(len(trials))
    n_test = max(1, int(len(trials) * test_fraction))
    return [trials[i] for i in idx[n_test:]], [trials[i] for i in idx[:n_test]]


def sweep_tradeoff(trials: list[TactileTrial], thresholds=(0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 0.98),
                   fractions=(0.5, 0.6, 0.7, 0.8, 0.85, 0.9, 0.95), test_fraction: float = 0.3,
                   seed: int = 0) -> dict:
    """Safety vs speed: each method's knob swept on the same test split. Learned models: decision
    threshold. F/T rule: fraction of the load that must have left the robot. One score_trials
    dict per knob value, plus 'knob' and 'light' (same scores on the
    lightest objects in the test set, the H2 case)."""
    train, test = split_trials(trials, test_fraction, seed)
    lightest = min(t.metadata.get("mass_kg", 0.0) for t in test)
    light = [i for i, t in enumerate(test) if t.metadata.get("mass_kg", 0.0) == lightest]

    def point(knob, releases):
        return {"knob": knob, **score_trials(test, releases),
                "light": score_trials([test[i] for i in light], [releases[i] for i in light])}

    curves = {}
    for name, parts in MODALITIES.items():
        model = ReleaseModel.fit(train, parts)
        curves[name] = []
        for th in thresholds:
            model.threshold = th
            curves[name].append(point(th, [model.release_frame(t) for t in test]))
    curves["ft_rule_relative"] = [point(f, [force_rule_relative(f)(t) for t in test]) for f in fractions]
    return curves


def run_release_experiment(trials: list[TactileTrial], test_fraction: float = 0.3, seed: int = 0) -> dict:
    """Split by trial, train each modality, score all methods overall and per object mass."""
    train, test = split_trials(trials, test_fraction, seed)

    methods = {name: learned_policy(train, parts) for name, parts in MODALITIES.items()}
    methods["ft_rule_fixed_2N"] = force_rule_fixed()
    methods["ft_rule_relative_80%"] = force_rule_relative()

    results = {}
    for name, policy in methods.items():
        releases = [policy(t) for t in test]
        by_mass = defaultdict(lambda: ([], []))
        for t, r in zip(test, releases):
            key = t.metadata.get("mass_kg", "?")
            by_mass[key][0].append(t)
            by_mass[key][1].append(r)
        results[name] = {
            "overall": score_trials(test, releases),
            "by_mass": {m: score_trials(ts, rs) for m, (ts, rs) in sorted(by_mass.items())},
        }
    return results
