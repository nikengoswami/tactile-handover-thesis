"""Compare release methods (learned per modality vs force rules) on trials; print a table, save JSON.

Usage: python scripts/run_release_experiment.py [--trials N] [--trial-dir DIR [--label ft|marker]] [--out results/release_experiment.json]
       [--save-model results/release_model.npz [--parts tactile,ft]]   (trained on ALL trials, for run_online_release.py)
Without --trial-dir, synthetic trials from handover_sim are used.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.tactile_handover.handover_sim import generate_handover_trials
from src.tactile_handover.release_experiment import ReleaseModel, label_from_wrench, run_release_experiment
from src.tactile_handover.trial_data import load_trial


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--trials", type=int, default=300)
    parser.add_argument("--trial-dir", type=Path)
    parser.add_argument("--label", choices=["marker", "ft"], default="ft",
                        help="real data: release label from the Enter marker or from wrist F/T load transfer")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--out", type=Path, default=Path("results/release_experiment.json"))
    parser.add_argument("--save-model", type=Path)
    parser.add_argument("--parts", default="tactile,ft", help="modalities of the saved model")
    args = parser.parse_args()

    if args.trial_dir:
        trials = [load_trial(p) for p in sorted(args.trial_dir.glob("*.npz"))]
        if args.label == "ft":
            for t in trials:
                t.metadata["marker_release"] = t.release_time
                t.release_time = label_from_wrench(t)
    else:
        trials = generate_handover_trials(args.trials, seed=args.seed)
    results = run_release_experiment(trials, seed=args.seed)

    print(f"{'method':24} {'unsafe':>7} {'false':>7} {'early':>7} {'missed':>7} {'delay_s':>8}  unsafe@lightest")
    for name, res in results.items():
        o = res["overall"]
        light = next(iter(res["by_mass"].values()))["unsafe"]
        print(f"{name:24} {o['unsafe']:7.2f} {o['false_release']:7.2f} {o['early_release']:7.2f} "
              f"{o['missed']:7.2f} {o['delay_s']:8.3f}  {light:.2f}")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(results, indent=2, default=str))
    if args.save_model:
        ReleaseModel.fit(trials, tuple(args.parts.split(","))).save(args.save_model)
        print(f"saved model ({args.parts}) -> {args.save_model}")


if __name__ == "__main__":
    main()
