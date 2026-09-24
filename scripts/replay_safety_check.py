from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.tactile_handover.replay import ReplayAdapter
from src.tactile_handover.safety import SafetyGatedReleasePolicy
from src.tactile_handover.trial_data import load_trial


def main() -> None:
    parser = argparse.ArgumentParser(description="Replay a trial through the safety-gated release path")
    parser.add_argument("--input", required=True, help="Trial archive created by save_trial")
    parser.add_argument("--output", default="results/replay_safety_check.json")
    parser.add_argument("--threshold", type=float, default=0.8)
    args = parser.parse_args()

    trial = load_trial(args.input)
    policy = SafetyGatedReleasePolicy(probability_threshold=args.threshold)
    decisions = []
    for observation in ReplayAdapter(trial):
        probability = float(np.clip(observation.contact_score, 0.0, 1.0))
        command = policy.decide(observation, probability)
        decisions.append({
            "timestamp": observation.sensor.timestamp,
            "probability": command.probability,
            "release": command.release,
            "reasons": list(command.reasons),
        })

    report = {"trial_id": trial.trial_id, "decisions": decisions}
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Replay frames: {len(decisions)}")
    print(f"Release decisions: {sum(int(item['release']) for item in decisions)}")
    print(f"Saved replay safety report to {output_path}")


if __name__ == "__main__":
    main()