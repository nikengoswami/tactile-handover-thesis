import tempfile
import unittest
from pathlib import Path

import numpy as np

from src.tactile_handover.handover_sim import generate_handover_trial, generate_handover_trials
from src.tactile_handover.online_release import OnlineReleaser
from src.tactile_handover.release_experiment import ReleaseModel, first_release
from src.tactile_handover.trial_data import TactileTrial

PARTS = ("tactile", "ft", "proprio")


class OnlineReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.model = ReleaseModel.fit(generate_handover_trials(40, seed=3), PARTS)

    def run_online(self, trial, raw_tactile=False, frames=None):
        online = OnlineReleaser(self.model, raw_tactile=raw_tactile)
        frames = trial.tactile if frames is None else frames
        return [online.step(frames[i], trial.wrench[i], trial.proprio[i]) for i in range(len(frames))]

    def test_save_load_keeps_predictions(self) -> None:
        trial = generate_handover_trial("t", seed=11)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "model.npz"
            self.model.save(path)
            loaded = ReleaseModel.load(path)
        np.testing.assert_allclose(loaded.proba(trial), self.model.proba(trial))
        self.assertEqual(loaded.parts, PARTS)

    def test_online_matches_offline_frame_by_frame(self) -> None:
        for seed in range(8):
            trial = generate_handover_trial("t", human_takes=seed % 2 == 0, seed=seed)
            decisions = self.run_online(trial)
            np.testing.assert_allclose([d.probability for d in decisions], self.model.proba(trial), atol=1e-9)
            online_release = first_release(np.array([d.should_release for d in decisions]))
            self.assertEqual(online_release, self.model.release_frame(trial))

    def test_no_release_before_baseline_is_known(self) -> None:
        trial = generate_handover_trial("t", seed=1)
        decisions = self.run_online(trial)
        self.assertTrue(all(d.probability == 0.0 for d in decisions[: self.model.baseline_frames - 1]))

    def test_raw_camera_frames_match_recorder_contact_maps(self) -> None:
        trial = generate_handover_trial("t", seed=4)
        raw = trial.tactile + np.linspace(0.2, 0.8, trial.tactile.shape[-1])  # lit background
        as_recorded = TactileTrial("r", np.abs(raw - raw[:5].mean(axis=0)), trial.timestamps,
                                   wrench=trial.wrench, proprio=trial.proprio)
        decisions = self.run_online(trial, raw_tactile=True, frames=raw)
        np.testing.assert_allclose([d.probability for d in decisions], self.model.proba(as_recorded), atol=1e-9)

    def test_live_loop_waits_for_a_late_sensor(self) -> None:
        import time
        from scripts.run_online_release import run_trial
        trial = generate_handover_trial("t", seed=2)
        state = {"first": True}

        def late_wrench():
            if state["first"]:
                state["first"] = False
                time.sleep(0.3)  # F/T thread starts after several GelSight frames
            return trial.wrench[0]

        sources = {"tactile": (lambda: trial.tactile[0], 50), "wrench": (late_wrench, 50),
                   "proprio": (lambda: trial.proprio[0], 50)}
        rec = run_trial(self.model, sources, None, False, raw_tactile=False, timeout_s=0.8, after_s=0.0)
        self.assertNotIn("release", rec.events)  # ran to the timeout without crashing

    def test_dry_run_decision_is_not_saved_as_gripper_release(self) -> None:
        from scripts.run_online_release import run_trial
        trial = generate_handover_trial("t", seed=0)
        streams = {k: iter(v) for k, v in (("tactile", trial.tactile), ("wrench", trial.wrench),
                                          ("proprio", trial.proprio))}
        last = {}

        def player(k):
            def read():
                last[k] = next(streams[k], last.get(k))
                return last[k]
            return read

        sources = {k: (player(k), 100) for k in streams}
        rec = run_trial(self.model, sources, None, False, raw_tactile=False, timeout_s=1.5, after_s=0.1)
        self.assertIn("policy_release", rec.events)  # the model did decide
        self.assertNotIn("release", rec.events)  # but the gripper never opened, so no release label cut-off


if __name__ == "__main__":
    unittest.main()
