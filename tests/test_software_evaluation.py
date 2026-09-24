from __future__ import annotations

import unittest

import numpy as np

from src.tactile_handover.software_evaluation import evaluate_feature_set, run_ablation


class SoftwareEvaluationTests(unittest.TestCase):
    def test_evaluate_feature_set_returns_research_metrics(self) -> None:
        X = np.vstack([
            np.zeros((20, 4)),
            np.ones((20, 4)),
        ])
        y = np.array([0] * 20 + [1] * 20)

        result = evaluate_feature_set(X, y, seed=42)

        self.assertEqual(result["n_samples"], 40)
        self.assertIn("accuracy", result)
        self.assertIn("roc_auc", result)
        self.assertIn("confusion", result)

    def test_ablation_reports_each_feature_slice(self) -> None:
        X = np.vstack([
            np.zeros((20, 12)),
            np.ones((20, 12)),
        ])
        y = np.array([0] * 20 + [1] * 20)

        result = run_ablation(X, y, seed=42)

        self.assertEqual(set(result), {"all_features", "contact_means", "temporal_variability"})
        self.assertTrue(all("f1" in metrics for metrics in result.values()))


if __name__ == "__main__":
    unittest.main()
