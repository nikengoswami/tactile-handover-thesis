"""Plot one handover over time: robot load + human pull (wrist F/T), tactile contact shift,
learned release probability, with the safe-release label and each method's release moment.
Left: a real handover. Right: a touch where the human never takes the load (must not release).

Usage: python scripts/plot_handover_trial.py [--seed S] [--mass KG] [--out results/handover_trial.png]
Synthetic data (handover_sim); the figure title says so.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.tactile_handover.handover_sim import generate_handover_trial, generate_handover_trials
from src.tactile_handover.release_experiment import (
    contact_centroid, force_rule_relative, learned_policy,
)

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"  # dataviz default categorical slots 1-3
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
THRESHOLD = 0.6


def plot_trial(axes, trial, methods) -> None:
    t = trial.timestamps
    load = -trial.wrench[:, 2]
    tug = trial.wrench[:, 0]
    c = contact_centroid(trial.tactile)
    shift = c[:, :2] - c[:5, :2].mean(axis=0)

    axes[0].plot(t, load, color=BLUE, lw=2, label="robot load (−Fz)")
    axes[0].plot(t, tug, color=ORANGE, lw=2, label="human pull (Fx)")
    axes[0].set_ylabel("wrist force [N]")
    axes[1].plot(t, shift[:, 1], color=BLUE, lw=2, label="contact shift, load direction")
    axes[1].plot(t, shift[:, 0], color=ORANGE, lw=2, label="contact shift, pull direction")
    axes[1].set_ylabel("tactile shift [px]")
    axes[2].plot(t, methods["learned (tactile+F/T)"][1].proba(trial), color=BLUE, lw=2,
                 label="learned P(safe to release)")
    axes[2].axhline(THRESHOLD, color=MUTED, lw=1, ls=":", label=f"threshold {THRESHOLD}")
    axes[2].set_ylim(-0.05, 1.05)
    axes[2].set_ylabel("probability")
    axes[2].set_xlabel("time [s]")

    for ax in axes:
        if trial.release_time is not None:
            ax.axvspan(t[trial.release_time], t[-1], color=AQUA, alpha=0.12, lw=0)
        for name, (style, policy) in methods.items():
            r = policy(trial)
            if r is not None:
                ax.axvline(t[r], color=INK, lw=1.5, ls=style)
        ax.grid(color=GRID, lw=0.8)
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(colors=MUTED)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=3)
    parser.add_argument("--mass", type=float, default=0.5)
    parser.add_argument("--out", type=Path, default=Path("results/handover_trial.png"))
    args = parser.parse_args()

    train = generate_handover_trials(200, seed=100)  # disjoint seeds from the plotted trials
    methods = {
        "learned (tactile+F/T)": ("-", learned_policy(train, ("tactile", "ft"), threshold=THRESHOLD)),
        "F/T rule (80% load)": ("--", force_rule_relative(0.8)),
    }
    trials = [
        generate_handover_trial("handover", mass_kg=args.mass, human_takes=True, seed=args.seed),
        generate_handover_trial("touch_only", mass_kg=args.mass, human_takes=False, seed=args.seed),
    ]

    fig, axes = plt.subplots(3, 2, figsize=(11, 7.5), sharex=True, sharey="row")
    for col, (trial, title) in enumerate(zip(trials, ["Human takes the object", "Human touches, never takes load"])):
        plot_trial(axes[:, col], trial, methods)
        axes[0, col].set_title(title, color=INK, loc="left", fontsize=11)
    for row, loc in enumerate(["center left", "lower left", "upper left"]):  # empty corners
        axes[row, 0].legend(loc=loc, frameon=False, fontsize=8)

    handles = [plt.Line2D([], [], color=INK, ls=s, lw=1.5, label=f"release: {n}") for n, (s, _) in methods.items()]
    handles.append(plt.Rectangle((0, 0), 1, 1, color=AQUA, alpha=0.25, label="safe to release (label)"))
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=9)
    fig.suptitle(f"One handover over time ({args.mass} kg object), synthetic data", color=INK, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.05, 1, 0.97))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.out, dpi=150)
    print(f"saved {args.out}")


if __name__ == "__main__":
    main()
