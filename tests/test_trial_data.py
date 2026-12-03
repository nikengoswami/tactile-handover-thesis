from __future__ import annotations

import tempfile
import unittest

import numpy as np

from src.tactile_handover.trial_data import (
    TactileTrial,
    build_sliding_windows,
    load_trial,
    save_trial,
)


class TrialDataTests(unittest.TestCase):
    def test_sliding_windows_label_readiness_at_release_time(self) -> None:
        sequence = np.arange(10, dtype=float)
        windows, labels, starts = build_sliding_windows(
            sequence,
            window_size=4,
            stride=2,
            release_time=6,
        )

        self.assertEqual(windows.shape, (4, 4))
        self.assertEqual(labels.tolist(), [0, 0, 1, 1])
        self.assertEqual(starts.tolist(), [0, 2, 4, 6])

    def test_trial_round_trip_preserves_data_and_metadata(self) -> None:
        trial = TactileTrial(
            trial_id="trial-001",
            tactile=np.arange(12, dtype=float).reshape(3, 4),
            timestamps=np.array([0.0, 0.1, 0.2]),
            release_time=2,
            metadata={"object": "cup", "participant": "p01"},
        )

        with tempfile.TemporaryDirectory() as directory:
            path = f"{directory}/trial.npz"
            save_trial(path, trial)
            restored = load_trial(path)

        np.testing.assert_array_equal(restored.tactile, trial.tactile)
        np.testing.assert_array_equal(restored.timestamps, trial.timestamps)
        self.assertEqual(restored.trial_id, trial.trial_id)
        self.assertEqual(restored.release_time, trial.release_time)
        self.assertEqual(restored.metadata, trial.metadata)
        self.assertIsNone(restored.wrench)

    def test_wrench_and_proprio_round_trip_and_model_input(self) -> None:
        trial = TactileTrial(
            trial_id="trial-ft",
            tactile=np.zeros((3, 2, 2)),
            timestamps=np.array([0.0, 0.1, 0.2]),
            wrench=np.ones((3, 6)),
            proprio=np.full((3, 1), 0.08),
        )
        with tempfile.TemporaryDirectory() as directory:
            path = f"{directory}/trial.npz"
            save_trial(path, trial)
            restored = load_trial(path)

        np.testing.assert_array_equal(restored.wrench, trial.wrench)
        np.testing.assert_array_equal(restored.proprio, trial.proprio)
        self.assertEqual(restored.model_input().shape, (3, 4 + 6 + 1))
        with self.assertRaises(ValueError):
            TactileTrial("bad", np.zeros((3, 2)), np.zeros(3), wrench=np.ones((3, 5)))


if __name__ == "__main__":
    unittest.main()
