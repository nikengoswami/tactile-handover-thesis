from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.tactile_handover.experiment import TrialSimulator, evaluate_release_decision
from src.tactile_handover.software_evaluation import evaluate_feature_set, run_ablation


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the complete software-only thesis validation")
    parser.add_argument("--features", default="data/real_processed/features.npy")
    parser.add_argument("--labels", default="data/real_processed/labels.npy")
    parser.add_argument("--output", default="results/software_validation.json")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    features = np.load(args.features)
    labels = np.load(args.labels).astype(int)
    baseline = evaluate_feature_set(features, labels, seed=args.seed)
    ablation = run_ablation(features, labels, seed=args.seed)

    simulator = TrialSimulator(sequence_length=40, seed=args.seed)
    trials = simulator.simulate_batch(num_trials=100, positive_fraction=0.5)
    policy = evaluate_release_decision(trials, threshold=0.6)

    report = {
        "inputs": {
            "features": str(args.features),
            "labels": str(args.labels),
            "n_samples": int(features.shape[0]),
        },
        "learned_baseline": baseline,
        "ablation": ablation,
        "simulated_threshold_policy": policy,
    }
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(f"Learned baseline F1: {baseline['f1']:.4f}")
    print(f"Learned baseline ROC-AUC: {baseline['roc_auc']:.4f}")
    print(f"Simulated policy accuracy: {policy['accuracy']:.4f}")
    print(f"Saved software validation report to {output_path}")


if __name__ == "__main__":
    main()