from __future__ import annotations

import unittest

import numpy as np

from src.tactile_handover.temporal_models import compare_temporal_models


class TemporalModelTests(unittest.TestCase):
    def test_compare_temporal_models_returns_both_baselines(self) -> None:
        negative = np.zeros((20, 12), dtype=float)
        positive = np.ones((20, 12), dtype=float)
        sequences = np.concatenate([negative, positive], axis=0)
        labels = np.array([0] * 20 + [1] * 20)

        results = compare_temporal_models(sequences, labels, seed=42)

        self.assertEqual(set(results), {"sequence_logistic", "sequence_mlp"})
        self.assertTrue(all("f1" in metrics for metrics in results.values()))
        self.assertTrue(all("roc_auc" in metrics for metrics in results.values()))


if __name__ == "__main__":
    unittest.main()
