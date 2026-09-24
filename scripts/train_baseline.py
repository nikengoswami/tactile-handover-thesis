from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.tactile_handover.features import extract_window_features
from src.tactile_handover.models import ReleasePredictor


def load_data(data_dir: str) -> tuple[np.ndarray, np.ndarray]:
    X = np.load(Path(data_dir) / "X.npy")
    y = np.load(Path(data_dir) / "y.npy")
    return X, y


def main() -> None:
    parser = argparse.ArgumentParser(description="Train a baseline release predictor")
    parser.add_argument("--data-dir", type=str, default="data/synthetic")
    args = parser.parse_args()

    X, y = load_data(args.data_dir)
    seq_features = extract_window_features(X)
    X_feature = np.vstack(seq_features)

    idx = np.arange(len(y))
    np.random.default_rng(42).shuffle(idx)
    train_idx = idx[: int(0.8 * len(y))]
    test_idx = idx[int(0.8 * len(y)) :]

    X_train = X_feature[train_idx]
    y_train = y[train_idx]
    X_test = X_feature[test_idx]
    y_test = y[test_idx]

    model = ReleasePredictor()
    model.fit(X_train, y_train)
    metrics = model.evaluate(X_test, y_test)

    print("Evaluation metrics:")
    for key, value in metrics.items():
        print(f"{key}: {value:.4f}")

    out_dir = Path("results")
    out_dir.mkdir(exist_ok=True)
    np.save(out_dir / "baseline_features.npy", X_feature)
    np.save(out_dir / "baseline_labels.npy", y)


if __name__ == "__main__":
    main()
