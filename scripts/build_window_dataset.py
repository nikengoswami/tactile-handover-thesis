from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.tactile_handover.preprocessing import build_contact_dataset
from src.tactile_handover.trial_data import build_sliding_windows, load_trial


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert a tactile trial into labeled training windows")
    parser.add_argument("--input", required=True, help="Trial archive created by save_trial")
    parser.add_argument("--output-dir", default="data/windows")
    parser.add_argument("--window-size", type=int, default=10)
    parser.add_argument("--stride", type=int, default=1)
    parser.add_argument("--threshold", type=float, default=0.2)
    args = parser.parse_args()

    trial = load_trial(args.input)
    windows, labels, starts = build_sliding_windows(
        trial.tactile,
        window_size=args.window_size,
        stride=args.stride,
        release_time=trial.release_time,
    )
    features = build_contact_dataset(windows, threshold=args.threshold)

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    np.save(output_dir / "windows.npy", windows)
    np.save(output_dir / "features.npy", features)
    np.save(output_dir / "labels.npy", labels)
    np.save(output_dir / "start_indices.npy", starts)

    print(f"Trial: {trial.trial_id}")
    print(f"Windows: {windows.shape}")
    print(f"Features: {features.shape}")
    print(f"Labeled windows: {int(np.sum(labels >= 0))}")
    print(f"Saved window dataset to {output_dir}")


if __name__ == "__main__":
    main()