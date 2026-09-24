from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.tactile_handover.real_tactile import (
    build_real_dataset,
    load_tactile_sequences,
    save_real_dataset,
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest real tactile trial sequences")
    parser.add_argument("--input", required=True, help="NumPy file or directory of trial .npy files")
    parser.add_argument("--output-dir", default="data/real_processed")
    parser.add_argument("--threshold", type=float, default=0.2)
    parser.add_argument("--readiness-threshold", type=float, default=0.55)
    args = parser.parse_args()

    sequences = load_tactile_sequences(args.input)
    features, labels, metadata = build_real_dataset(
        sequences,
        threshold=args.threshold,
        readiness_threshold=args.readiness_threshold,
    )
    save_real_dataset(args.output_dir, features, labels, metadata)

    print(f"Loaded sequences: {len(sequences)}")
    print(f"Feature matrix shape: {features.shape}")
    print(f"Positive labels: {int(labels.sum())}")
    print(f"Saved processed dataset to {args.output_dir}")


if __name__ == "__main__":
    main()