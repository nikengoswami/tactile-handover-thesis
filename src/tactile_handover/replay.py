from __future__ import annotations

from collections.abc import Iterator

import numpy as np

from .interfaces import HandoverObservation, RobotState, SensorFrame
from .trial_data import TactileTrial


class ReplayAdapter:
    """Replay a stored tactile trial through the hardware-neutral interface."""

    def __init__(self, trial: TactileTrial, end_effector_speed: float = 0.0, gripper_force: float = 1.0):
        self.trial = trial
        self.end_effector_speed = end_effector_speed
        self.gripper_force = gripper_force

    def __iter__(self) -> Iterator[HandoverObservation]:
        for timestamp, frame in zip(self.trial.timestamps, self.trial.tactile):
            values = np.asarray(frame, dtype=float).reshape(-1).tolist()
            yield HandoverObservation(
                sensor=SensorFrame(
                    timestamp=float(timestamp),
                    values=values,
                    trial_id=self.trial.trial_id,
                ),
                robot=RobotState(
                    timestamp=float(timestamp),
                    end_effector_speed=self.end_effector_speed,
                    gripper_force=self.gripper_force,
                    object_attached=True,
                ),
                metadata=self.trial.metadata,
            )