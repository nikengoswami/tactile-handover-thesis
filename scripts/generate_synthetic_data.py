from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.tactile_handover.dataset import generate_synthetic_dataset, save_dataset


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic tactile handover sequences")
    parser.add_argument("--num-samples", type=int, default=200)
    parser.add_argument("--sequence-length", type=int, default=30)
    parser.add_argument("--output-dir", type=str, default="data/synthetic")
    args = parser.parse_args()

    X, y, metadata = generate_synthetic_dataset(
        num_samples=args.num_samples,
        sequence_length=args.sequence_length,
        seed=42,
    )
    save_dataset(args.output_dir, X, y, metadata)
    print(f"Synthetic dataset saved to {args.output_dir}")
    print(f"X shape: {X.shape}, y shape: {y.shape}")


if __name__ == "__main__":
    main()
