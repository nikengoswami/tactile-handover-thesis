from __future__ import annotations

from .interfaces import HandoverObservation, ReleaseCommand


class SafetyGatedReleasePolicy:
    """Require model confidence and physical-state checks before release."""

    def __init__(
        self,
        probability_threshold: float = 0.8,
        max_speed: float = 0.05,
        min_contact: float = 0.5,
    ):
        if not 0.0 <= probability_threshold <= 1.0:
            raise ValueError("probability_threshold must be between 0 and 1")
        self.probability_threshold = probability_threshold
        self.max_speed = max_speed
        self.min_contact = min_contact

    def decide(self, observation: HandoverObservation, readiness_probability: float) -> ReleaseCommand:
        reasons: list[str] = []
        if readiness_probability < self.probability_threshold:
            reasons.append("readiness_probability_below_threshold")
        if observation.robot.end_effector_speed > self.max_speed:
            reasons.append("robot_motion_not_stable")
        if observation.contact_score < self.min_contact:
            reasons.append("contact_below_minimum")
        if not observation.robot.object_attached:
            reasons.append("object_not_attached")

        return ReleaseCommand(
            release=not reasons,
            probability=float(readiness_probability),
            reasons=tuple(reasons) if reasons else ("all_safety_gates_passed",),
            trial_id=observation.trial_id,
        )