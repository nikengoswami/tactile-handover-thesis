import unittest

import numpy as np

from src.tactile_handover.handover_sim import generate_handover_trial, generate_handover_trials
from src.tactile_handover.trial_data import align_stream


class HandoverSimTests(unittest.TestCase):
    def test_real_handover_has_release_and_load_drops(self) -> None:
        trial = generate_handover_trial("a", mass_kg=1.0, seed=1)
        self.assertIsNotNone(trial.release_time)
        self.assertGreater(trial.release_time, trial.metadata["grasp_frame"])
        self.assertLess(trial.wrench[:5, 2].mean(), trial.wrench[-5:, 2].mean() - 5.0)
        self.assertEqual(trial.model_input().shape, (60, 16 * 16 + 6 + 1))

    def test_touch_without_take_has_no_release(self) -> None:
        self.assertIsNone(generate_handover_trial("b", human_takes=False, seed=2).release_time)

    def test_batch_is_deterministic_and_mixed(self) -> None:
        a, b = generate_handover_trials(20, seed=3), generate_handover_trials(20, seed=3)
        np.testing.assert_array_equal(a[0].wrench, b[0].wrench)
        self.assertTrue(any(t.release_time is None for t in a))
        self.assertTrue(any(t.release_time is not None for t in a))

    def test_align_stream_resamples_fast_ft_onto_frames(self) -> None:
        src = np.linspace(0.0, 1.0, 1001)
        values = np.column_stack([src, 2 * src])
        out = align_stream(src, values, np.array([0.0, 0.5, 1.0]))
        np.testing.assert_allclose(out, [[0, 0], [0.5, 1.0], [1.0, 2.0]])


if __name__ == "__main__":
    unittest.main()
