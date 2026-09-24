from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.tactile_handover.tactile_maps import generate_contact_map_dataset


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a synthetic tactile sequence visual for debugging")
    parser.add_argument("--num-samples", type=int, default=2)
    parser.add_argument("--sequence-length", type=int, default=10)
    parser.add_argument("--output-dir", type=str, default="results")
    args = parser.parse_args()

    X, y, _ = generate_contact_map_dataset(num_samples=args.num_samples, sequence_length=args.sequence_length, seed=42)
    out_dir = Path(args.output_dir)
    out_dir.mkdir(exist_ok=True)

    for i in range(min(args.num_samples, 2)):
        fig, axes = plt.subplots(2, 5, figsize=(12, 5))
        for j, ax in enumerate(axes.flatten()):
            frame = X[i, j]
            ax.imshow(frame, cmap="viridis")
            ax.set_title(f"t={j}")
            ax.axis("off")
        fig.suptitle(f"Tactile sample {i}, label={y[i]}")
        fig.tight_layout()
        fig.savefig(out_dir / f"tactile_sample_{i}.png", dpi=200)
        plt.close(fig)

    print(f"Saved tactile visualizations to {out_dir}")


if __name__ == "__main__":
    main()
