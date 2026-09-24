from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.tactile_handover.preprocessing import build_contact_dataset


def main() -> None:
    parser = argparse.ArgumentParser(description="Preprocess tactile sequences into contact features")
    parser.add_argument("--input-data", type=str, default="data/realistic/X.npy")
    parser.add_argument("--output-path", type=str, default="data/preprocessed/contact_features.npy")
    parser.add_argument("--threshold", type=float, default=0.2)
    args = parser.parse_args()

    input_path = Path(args.input_data)
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    sequences = np.load(input_path)
    features = build_contact_dataset(sequences, threshold=args.threshold)

    out_path = Path(args.output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    np.save(out_path, features)
    print(f"Saved preprocessed contact features to {out_path}")
    print(f"Feature matrix shape: {features.shape}")


if __name__ == "__main__":
    main()
