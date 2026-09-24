from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.tactile_handover.robustness import run_robustness_suite


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate tactile model robustness")
    parser.add_argument("--sequences", default="data/realistic/X.npy")
    parser.add_argument("--labels", default="data/realistic/y.npy")
    parser.add_argument("--output", default="results/robustness.json")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    sequences = np.load(args.sequences)
    labels = np.load(args.labels).astype(int)
    results = run_robustness_suite(sequences, labels, seed=args.seed)
    report = {
        "sequences": str(args.sequences),
        "labels": str(args.labels),
        "shape": list(sequences.shape),
        "results": results,
    }
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    for name, metrics in results.items():
        print(f"{name}: accuracy={metrics['accuracy']:.4f} f1={metrics['f1']:.4f} roc_auc={metrics['roc_auc']:.4f}")
    print(f"Saved robustness report to {output_path}")


if __name__ == "__main__":
    main()