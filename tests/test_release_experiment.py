import unittest

import numpy as np

from src.tactile_handover.handover_sim import generate_handover_trial, generate_handover_trials
from src.tactile_handover.release_experiment import (
    contact_centroid,
    label_from_wrench,
    learned_policy,
    run_release_experiment,
    score_trials,
    sweep_tradeoff,
    window_features,
)


class ReleaseExperimentTests(unittest.TestCase):
    def test_centroid_tracks_blob(self) -> None:
        frames = np.zeros((1, 8, 8))
        frames[0, 2, 6] = 1.0
        np.testing.assert_allclose(contact_centroid(frames)[0], [6.0, 2.0, 1 / 64])

    def test_window_features_are_causal(self) -> None:
        sig = np.arange(10, dtype=float).reshape(10, 1)
        feats = window_features(sig, 3)
        np.testing.assert_allclose(feats[5], [5.0, 2.0, np.std([3.0, 4.0, 5.0])])
        np.testing.assert_allclose(feats[0], [0.0, 0.0, 0.0])

    def test_scoring_counts_each_outcome(self) -> None:
        real = generate_handover_trial("r", seed=1)
        fake = generate_handover_trial("f", human_takes=False, seed=2)
        rt = real.release_time
        s = score_trials([real, real, real, fake], [rt - 10, rt + 2, None, 3])
        self.assertAlmostEqual(s["early_release"], 1 / 3)
        self.assertAlmostEqual(s["missed"], 1 / 3)
        self.assertEqual(s["false_release"], 1.0)
        self.assertAlmostEqual(s["delay_s"], 2 / 25)

    def test_label_from_wrench_recovers_safe_point(self) -> None:
        trial = generate_handover_trial("w", mass_kg=1.0, seed=4)
        truth = trial.release_time
        trial.release_time = len(trial.timestamps) - 1  # marker: robot released at the end
        self.assertLessEqual(abs(label_from_wrench(trial) - truth), 2)
        fake = generate_handover_trial("n", mass_kg=1.0, human_takes=False, seed=5)
        self.assertIsNone(label_from_wrench(fake))

    def test_experiment_runs_all_methods(self) -> None:
        results = run_release_experiment(generate_handover_trials(40, seed=1))
        self.assertIn("tactile+ft", results)
        self.assertIn("ft_rule_relative_80%", results)
        self.assertLessEqual(results["tactile+ft"]["overall"]["unsafe"], 1.0)

    def test_learned_policy_exposes_frame_probabilities(self) -> None:
        policy = learned_policy(generate_handover_trials(30, seed=2), ("tactile", "ft"))
        trial = generate_handover_trial("t", seed=5)
        probs = policy.proba(trial)
        self.assertEqual(probs.shape, (trial.tactile.shape[0],))
        self.assertTrue(((probs >= 0) & (probs <= 1)).all())
        release = policy(trial)
        if release is not None:
            self.assertGreaterEqual(probs[release], 0.6)

    def test_tradeoff_sweep_gives_one_point_per_knob_value(self) -> None:
        curves = sweep_tradeoff(generate_handover_trials(40, seed=4), thresholds=(0.5, 0.9), fractions=(0.6, 0.9))
        self.assertEqual([c["knob"] for c in curves["tactile+ft"]], [0.5, 0.9])
        self.assertEqual([c["knob"] for c in curves["ft_rule_relative"]], [0.6, 0.9])
        self.assertIn("unsafe", curves["ft"][0])
        # a stricter knob never releases earlier on average, so it is never less safe here
        rule = curves["ft_rule_relative"]
        self.assertLessEqual(rule[1]["unsafe"], rule[0]["unsafe"])


if __name__ == "__main__":
    unittest.main()
