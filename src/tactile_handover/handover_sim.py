"""Synthetic multimodal robot-to-human handover trials (GelSight-like map + wrist F/T + gripper width).

Load-sharing model: the human's share h(t) of the object's weight rises after they grasp.
Wrist Fz carries the robot's share; GelSight shear (blob shift) follows it too.
All gains and noise levels are placeholders (unverified) until real sensor data replaces them.
"""
from __future__ import annotations

import numpy as np

from .tactile_maps import Gaussian_contact_map
from .trial_data import TactileTrial

G = 9.81


def generate_handover_trial(
    trial_id: str,
    mass_kg: float = 0.5,
    human_takes: bool = True,
    length: int = 60,
    rate_hz: float = 25.0,
    map_size: int = 16,
    ft_noise_n: float = 0.15,
    shear_px_per_n: float = 1.0,
    safe_share: float = 0.8,
    seed: int | None = None,
) -> TactileTrial:
    """One trial. human_takes=False simulates a touch that never takes the load (no safe release)."""
    rng = np.random.default_rng(seed)
    t = np.arange(length)
    grasp = int(rng.integers(length // 5, length // 2))
    speed = rng.uniform(0.2, 0.5)
    share = 1.0 / (1.0 + np.exp(-speed * (t - grasp - 6)))
    if not human_takes:
        share = 0.35 * share * np.exp(-np.clip(t - grasp, 0, None) / 15.0)

    robot_load = mass_kg * G * (1.0 - share)
    tug = (t >= grasp) * rng.uniform(0.5, 2.0) * share  # human pull toward themselves
    wrench = rng.normal(0.0, ft_noise_n, size=(length, 6))
    wrench[:, 0] += tug
    wrench[:, 2] += -robot_load
    wrench[:, 4] += 0.05 * robot_load  # torque from object CoM offset

    c = map_size / 2.0
    frames = np.stack([
        Gaussian_contact_map(map_size, map_size, c + 0.5 * shear_px_per_n * tug[i],
                             c + shear_px_per_n * robot_load[i], strength=1.0)
        for i in range(length)
    ]) + rng.normal(0.0, 0.03, size=(length, map_size, map_size))

    width = np.full((length, 1), rng.uniform(0.03, 0.10)) + rng.normal(0.0, 2e-4, size=(length, 1))
    hit = np.flatnonzero(share >= safe_share)
    return TactileTrial(
        trial_id=trial_id,
        tactile=np.clip(frames, 0.0, None),
        timestamps=t / rate_hz,
        release_time=int(hit[0]) if hit.size else None,
        metadata={"mass_kg": mass_kg, "human_takes": human_takes, "grasp_frame": grasp, "synthetic": True},
        wrench=wrench,
        proprio=width,
    )


def generate_handover_trials(n: int = 100, fake_fraction: float = 0.3, seed: int = 0) -> list[TactileTrial]:
    """Mix of masses (incl. light objects, the H2 case) and touch-without-take trials."""
    rng = np.random.default_rng(seed)
    return [
        generate_handover_trial(
            f"sim-{i:04d}",
            mass_kg=float(rng.choice([0.1, 0.3, 0.6, 1.0])),
            human_takes=bool(rng.random() >= fake_fraction),
            seed=seed * 100_000 + i,
        )
        for i in range(n)
    ]
