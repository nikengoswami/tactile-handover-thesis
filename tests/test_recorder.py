import time
import unittest

import numpy as np

from src.tactile_handover.recorder import Recorder, Stream, build_trial


def _stream(name, times, values):
    s = Stream(name, lambda: None, 1.0)
    s.times, s.values = list(times), [np.asarray(v, dtype=float) for v in values]
    return s


class RecorderTests(unittest.TestCase):
    def test_build_trial_aligns_and_labels(self) -> None:
        t = np.arange(10) * 0.04 + 100.0
        frames = [np.full((4, 4), i, dtype=float) for i in range(10)]
        ft_t = np.arange(41) * 0.01 + 100.0
        streams = {
            "tactile": _stream("tactile", t, frames),
            "wrench": _stream("wrench", ft_t, [[x, 0, 0, 0, 0, 0] for x in ft_t]),
        }
        trial = build_trial("x", streams, {"release": 100.2})
        self.assertEqual(trial.release_time, 5)
        np.testing.assert_allclose(trial.wrench[:, 0], t)
        np.testing.assert_allclose(trial.timestamps[0], 0.0)
        self.assertAlmostEqual(trial.tactile[9].mean(), 7.0)  # |9 - mean(0..4)|
        self.assertIsNone(trial.proprio)

    def test_no_release_event_means_no_label(self) -> None:
        streams = {"tactile": _stream("tactile", np.arange(8.0), [np.zeros((2, 2))] * 8)}
        self.assertIsNone(build_trial("y", streams, {}).release_time)

    def test_live_recording_with_fake_sources(self) -> None:
        rec = Recorder(tactile=(lambda: np.random.rand(3, 3), 100), wrench=(lambda: np.zeros(6), 200))
        rec.start()
        time.sleep(0.2)
        rec.mark("release")
        time.sleep(0.1)
        rec.stop()
        trial = rec.to_trial("live")
        self.assertGreater(len(trial.timestamps), 10)
        self.assertIsNotNone(trial.release_time)
        self.assertEqual(trial.wrench.shape, (len(trial.timestamps), 6))


if __name__ == "__main__":
    unittest.main()
