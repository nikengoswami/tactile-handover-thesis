from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.tactile_handover.dataset import generate_realistic_dataset, save_dataset
from src.tactile_handover.features import extract_window_features
from src.tactile_handover.models import ReleasePredictor
from src.tactile_handover.release_policy import ThresholdReleasePolicy


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the tactile handover release prediction pipeline")
    parser.add_argument("--num-samples", type=int, default=300)
    parser.add_argument("--sequence-length", type=int, default=40)
    parser.add_argument("--output-dir", type=str, default="data/realistic")
    parser.add_argument("--threshold", type=float, default=0.6)
    args = parser.parse_args()

    X, y, metadata = generate_realistic_dataset(
        num_samples=args.num_samples,
        sequence_length=args.sequence_length,
        seed=42,
    )
    save_dataset(args.output_dir, X, y, metadata)

    feature_vectors = np.vstack(extract_window_features(X))
    idx = np.arange(len(y))
    rng = np.random.default_rng(42)
    rng.shuffle(idx)
    split = int(0.8 * len(y))
    train_idx = idx[:split]
    test_idx = idx[split:]

    model = ReleasePredictor()
    model.fit(feature_vectors[train_idx], y[train_idx])
    metrics = model.evaluate(feature_vectors[test_idx], y[test_idx])

    proba = model.predict_proba(feature_vectors[test_idx])[:, 1]
    policy = ThresholdReleasePolicy(threshold=args.threshold)
    decisions = policy.decide_sequence(proba.tolist())
    release_rate = sum(int(d.should_release) for d in decisions) / max(len(decisions), 1)

    out_dir = Path("results")
    out_dir.mkdir(exist_ok=True)
    np.save(out_dir / "pipeline_features.npy", feature_vectors)
    np.save(out_dir / "pipeline_labels.npy", y)

    print("Pipeline metrics:")
    for key, value in metrics.items():
        print(f"{key}: {value:.4f}")
    print(f"release_rate_under_threshold_policy: {release_rate:.4f}")
    print(f"Saved realistic dataset to {args.output_dir}")


if __name__ == "__main__":
    main()
