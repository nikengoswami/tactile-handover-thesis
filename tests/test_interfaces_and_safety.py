from __future__ import annotations

import unittest

from src.tactile_handover.interfaces import HandoverObservation, ReleaseCommand, RobotState, SensorFrame
from src.tactile_handover.safety import SafetyGatedReleasePolicy


class InterfacesAndSafetyTests(unittest.TestCase):
    def test_observation_requires_matching_timestamp(self) -> None:
        observation = HandoverObservation(
            sensor=SensorFrame(timestamp=1.0, values=[0.8, 0.9], trial_id="t1"),
            robot=RobotState(timestamp=1.0, end_effector_speed=0.01, gripper_force=4.0, object_attached=True),
        )
        self.assertEqual(observation.trial_id, "t1")

        with self.assertRaises(ValueError):
            HandoverObservation(
                sensor=SensorFrame(timestamp=1.0, values=[0.8], trial_id="t1"),
                robot=RobotState(timestamp=1.2, end_effector_speed=0.01, gripper_force=4.0, object_attached=True),
            )

    def test_safety_gate_requires_stable_robot_and_contact(self) -> None:
        policy = SafetyGatedReleasePolicy(probability_threshold=0.8, max_speed=0.05, min_contact=0.5)
        observation = HandoverObservation(
            sensor=SensorFrame(timestamp=1.0, values=[0.9], trial_id="t1"),
            robot=RobotState(timestamp=1.0, end_effector_speed=0.01, gripper_force=4.0, object_attached=True),
        )

        command = policy.decide(observation, readiness_probability=0.9)
        self.assertIsInstance(command, ReleaseCommand)
        self.assertTrue(command.release)

        moving = HandoverObservation(
            sensor=observation.sensor,
            robot=RobotState(timestamp=1.0, end_effector_speed=0.2, gripper_force=4.0, object_attached=True),
        )
        self.assertFalse(policy.decide(moving, readiness_probability=0.99).release)


if __name__ == "__main__":
    unittest.main()
