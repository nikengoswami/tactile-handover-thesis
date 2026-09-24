from __future__ import annotations

import unittest

import numpy as np

from src.tactile_handover.challenging_data import generate_overlapping_dataset


class ChallengingDatasetTests(unittest.TestCase):
    def test_overlapping_dataset_has_both_classes_and_expected_shape(self) -> None:
        sequences, labels, metadata = generate_overlapping_dataset(
            num_samples=40,
            sequence_length=20,
            seed=42,
        )

        self.assertEqual(sequences.shape, (40, 20))
        self.assertEqual(labels.shape, (40,))
        self.assertEqual(len(metadata), 40)
        self.assertEqual(set(labels.tolist()), {0, 1})

    def test_overlap_is_real_not_perfectly_separated_by_mean(self) -> None:
        sequences, labels, _ = generate_overlapping_dataset(
            num_samples=200,
            sequence_length=20,
            seed=42,
        )
        positive_means = sequences[labels == 1].mean(axis=1)
        negative_means = sequences[labels == 0].mean(axis=1)

        self.assertGreater(np.min(positive_means), np.min(negative_means))
        self.assertLess(np.min(positive_means), np.max(negative_means))


if __name__ == "__main__":
    unittest.main()
