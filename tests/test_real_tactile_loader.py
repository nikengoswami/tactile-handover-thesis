from __future__ import annotations

import tempfile
import unittest

import numpy as np

from src.tactile_handover.real_tactile import (
    build_real_dataset,
    estimate_release_label,
    load_tactile_sequences,
)


class RealTactileLoaderTests(unittest.TestCase):
    def test_estimate_release_label_detects_ready_sequence(self) -> None:
        seq = np.linspace(0.1, 1.0, 20)
        self.assertEqual(estimate_release_label(seq, threshold=0.2), 1)

    def test_build_real_dataset_creates_features_and_labels(self) -> None:
        ready = np.stack([np.full((4, 4), 0.5 + i / 20) for i in range(8)], axis=0)
        not_ready = np.stack([np.full((4, 4), 0.05 + 0.02 * np.sin(i)) for i in range(8)], axis=0)

        X, y, metadata = build_real_dataset([ready, not_ready], threshold=0.2)

        self.assertEqual(X.shape[0], 2)
        self.assertEqual(y.shape, (2,))
        self.assertEqual(len(metadata), 2)
        self.assertEqual(set(y.tolist()), {0, 1})

    def test_load_tactile_sequences_reads_single_numpy_file(self) -> None:
        data = np.ones((3, 8, 4, 4), dtype=float)
        with tempfile.TemporaryDirectory() as directory:
            path = f"{directory}/trials.npy"
            np.save(path, data)
            sequences = load_tactile_sequences(path)

        self.assertEqual(len(sequences), 3)
        self.assertEqual(sequences[0].shape, (8, 4, 4))


if __name__ == "__main__":
    unittest.main()
