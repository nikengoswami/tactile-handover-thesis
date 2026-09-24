from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Sequence


@dataclass(frozen=True)
class SensorFrame:
    timestamp: float
    values: Sequence[float]
    trial_id: str


@dataclass(frozen=True)
class RobotState:
    timestamp: float
    end_effector_speed: float
    gripper_force: float
    object_attached: bool


@dataclass(frozen=True)
class HandoverObservation:
    sensor: SensorFrame
    robot: RobotState
    metadata: dict[str, Any] | None = None

    def __post_init__(self) -> None:
        if abs(self.sensor.timestamp - self.robot.timestamp) > 0.05:
            raise ValueError("sensor and robot timestamps are not synchronized")
        if not self.sensor.values:
            raise ValueError("sensor values cannot be empty")

    @property
    def trial_id(self) -> str:
        return self.sensor.trial_id

    @property
    def contact_score(self) -> float:
        return float(max(self.sensor.values))


@dataclass(frozen=True)
class ReleaseCommand:
    release: bool
    probability: float
    reasons: tuple[str, ...]
    trial_id: str