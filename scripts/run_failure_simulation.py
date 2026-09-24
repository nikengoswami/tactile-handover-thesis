from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.tactile_handover.failure_simulation import FailureScenario, ScenarioSimulator


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate a simple readiness rule across failure scenarios")
    parser.add_argument("--threshold", type=float, default=0.6)
    parser.add_argument("--output", default="results/failure_simulation.json")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    simulator = ScenarioSimulator(seed=args.seed)
    scenarios = list(FailureScenario)
    trials = simulator.generate_batch(scenarios)
    results = []
    for trial in trials:
        score = float(np.mean(trial.sequence[-10:]))
        predicted_release = score >= args.threshold
        results.append({
            "scenario": trial.scenario,
            "score": score,
            "expected_release": trial.expected_release,
            "predicted_release": predicted_release,
            "correct": predicted_release == trial.expected_release,
        })

    accuracy = sum(int(result["correct"]) for result in results) / len(results)
    report = {
        "threshold": args.threshold,
        "accuracy": accuracy,
        "scenarios": results,
    }
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Failure-scenario accuracy: {accuracy:.4f}")
    print(f"Saved failure simulation report to {output_path}")


if __name__ == "__main__":
    main()