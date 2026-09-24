from __future__ import annotations

import unittest

import numpy as np

from src.tactile_handover.robustness import perturb_sequences, run_robustness_suite


class RobustnessTests(unittest.TestCase):
    def test_perturbations_preserve_sequence_shape(self) -> None:
        sequences = np.ones((6, 12), dtype=float)
        perturbed = perturb_sequences(
            sequences,
            noise_std=0.1,
            dropout_fraction=0.2,
            scale=0.8,
            seed=42,
        )

        self.assertEqual(perturbed.shape, sequences.shape)
        self.assertFalse(np.array_equal(perturbed, sequences))
        self.assertTrue(np.all(perturbed >= 0.0))

    def test_robustness_suite_reports_clean_and_degraded_cases(self) -> None:
        sequences = np.vstack([
            np.zeros((20, 12)),
            np.ones((20, 12)),
        ])
        labels = np.array([0] * 20 + [1] * 20)

        results = run_robustness_suite(sequences, labels, seed=42)

        self.assertEqual(set(results), {"clean", "noisy", "dropout", "participant_shift"})
        self.assertTrue(all("f1" in metrics for metrics in results.values()))


if __name__ == "__main__":
    unittest.main()
