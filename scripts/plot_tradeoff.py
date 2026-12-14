"""Safety vs speed tradeoff (H1/H2 figure): unsafe-release rate vs mean release delay, one curve
per method with its knob swept (learned: threshold, F/T rule: load fraction). Left: all trials,
right: lightest objects. Saves the PNG and the numbers as JSON.

Usage: python scripts/plot_tradeoff.py [--trials N] [--trial-dir DIR] [--out results/tradeoff.png]
Without --trial-dir, synthetic trials are used and the figure title says so. With --trial-dir,
labels come from wrist F/T load transfer (as run_release_experiment --label ft).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.tactile_handover.handover_sim import generate_handover_trials
from src.tactile_handover.release_experiment import label_from_wrench, sweep_tradeoff
from src.tactile_handover.trial_data import load_trial

# dataviz default categorical slots 1-5, fixed per method
STYLE = {
    "tactile": ("#257de0", "o", "tactile"),
    "ft": ("#f47230", "s", "F/T (learned)"),
    "tactile+ft": ("#00b894", "^", "tactile + F/T"),
    "tactile+ft+proprio": ("#f2a600", "v", "tactile + F/T + proprio"),
    "ft_rule_relative": ("#6b6b6b", "D", "F/T rule (load fraction)"),
}
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--trials", type=int, default=600)
    parser.add_argument("--trial-dir", type=Path)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--out", type=Path, default=Path("results/tradeoff.png"))
    args = parser.parse_args()

    if args.trial_dir:
        trials = [load_trial(p) for p in sorted(args.trial_dir.glob("*.npz"))]
        for t in trials:
            t.release_time = label_from_wrench(t)
        source = f"{len(trials)} recorded trials"
    else:
        trials = generate_handover_trials(args.trials, seed=args.seed)
        source = f"{len(trials)} trials, synthetic data"
    curves = sweep_tradeoff(trials, seed=args.seed)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
    for ax, key, title in [(axes[0], None, "All objects"), (axes[1], "light", "Lightest objects (H2)")]:
        for name, points in curves.items():
            color, marker, label = STYLE[name]
            pts = [p[key] if key else p for p in points]
            xs = [p["delay_s"] for p in pts]
            ys = [p["unsafe"] for p in pts]
            ax.plot(xs, ys, color=color, lw=2, marker=marker, ms=7, mec="white", mew=1.5, label=label)
        ax.set_title(title, color=INK, loc="left", fontsize=11)
        ax.set_xlabel("mean release delay after safe point [s]  (faster ←)")
        ax.grid(color=GRID, lw=0.8)
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(colors=MUTED)
    axes[0].set_ylabel("unsafe releases (false + early) / trials")
    axes[0].legend(frameon=False, fontsize=8, loc="upper right")
    fig.suptitle(f"Safety vs speed, each method's knob swept ({source}); lower-left is better",
                 color=INK, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.out, dpi=150)
    args.out.with_suffix(".json").write_text(json.dumps(curves, indent=2))
    print(f"saved {args.out} (+ .json)")


if __name__ == "__main__":
    main()
