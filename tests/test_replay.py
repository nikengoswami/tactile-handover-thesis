from __future__ import annotations

import unittest

import numpy as np

from src.tactile_handover.replay import ReplayAdapter
from src.tactile_handover.trial_data import TactileTrial


class ReplayTests(unittest.TestCase):
    def test_replay_emits_synchronized_observations(self) -> None:
        trial = TactileTrial(
            trial_id="replay-1",
            tactile=np.array([[0.2], [0.8], [0.9]], dtype=float),
            timestamps=np.array([0.0, 0.1, 0.2]),
        )
        observations = list(ReplayAdapter(trial))

        self.assertEqual(len(observations), 3)
        self.assertEqual(observations[1].trial_id, "replay-1")
        self.assertAlmostEqual(observations[2].contact_score, 0.9)
        self.assertTrue(observations[0].robot.object_attached)


if __name__ == "__main__":
    unittest.main()
