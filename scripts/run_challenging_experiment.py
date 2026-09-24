from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.tactile_handover.challenging_data import generate_overlapping_dataset
from src.tactile_handover.features import extract_window_features
from src.tactile_handover.software_evaluation import evaluate_feature_set
from src.tactile_handover.temporal_models import compare_temporal_models


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate models on overlapping tactile classes")
    parser.add_argument("--num-samples", type=int, default=300)
    parser.add_argument("--sequence-length", type=int, default=40)
    parser.add_argument("--output", default="results/challenging_experiment.json")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    sequences, labels, metadata = generate_overlapping_dataset(
        num_samples=args.num_samples,
        sequence_length=args.sequence_length,
        seed=args.seed,
    )
    features = np.vstack(extract_window_features(sequences))
    report = {
        "shape": list(sequences.shape),
        "positive_labels": int(labels.sum()),
        "engineered_features": evaluate_feature_set(features, labels, seed=args.seed),
        "temporal_models": compare_temporal_models(sequences, labels, seed=args.seed),
        "metadata_count": len(metadata),
    }
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Engineered-feature F1: {report['engineered_features']['f1']:.4f}")
    for name, metrics in report["temporal_models"].items():
        print(f"{name} F1: {metrics['f1']:.4f}")
    print(f"Saved challenging experiment to {output_path}")


if __name__ == "__main__":
    main()