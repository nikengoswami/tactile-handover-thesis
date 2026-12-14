"""Run a saved release model live: record all sensors, decide on every new GelSight frame, and
(only with --execute) open the gripper when the model says release. Saves the trial like
record_handover.py; the decision is event 'release' if the gripper opened, else 'policy_release', and prints its timing
against the offline F/T label.

Usage: python scripts/run_online_release.py --model results/release_model.npz --participant p01 \
         --object cup --mass 0.3 --xarm-ip 192.168.1.xxx --ft-port COM3 --gelsight 0 [--execute]
       python scripts/run_online_release.py --model results/release_model.npz --fake [--fake-takes 0]
Default is a DRY RUN: decisions are logged and marked, the gripper stays closed.
Robot motion (moving to the handover pose, admittance) is not handled here.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np

from src.tactile_handover.handover_sim import generate_handover_trial
from src.tactile_handover.online_release import OnlineReleaser
from src.tactile_handover.recorder import Recorder
from src.tactile_handover.release_experiment import ReleaseModel, label_from_wrench
from src.tactile_handover.trial_data import save_trial


def fake_sources(human_takes: bool, seed: int):
    """Play one simulated trial in real time at 25 Hz, then hold its last reading."""
    sim = generate_handover_trial("fake", human_takes=human_takes, length=120, seed=seed)
    def player(values):
        state = {"i": 0}
        def read():
            v = values[min(state["i"], len(values) - 1)]
            state["i"] += 1
            return v
        return read
    return {k: (player(v), 25) for k, v in
            (("tactile", sim.tactile), ("wrench", sim.wrench), ("proprio", sim.proprio))}, None


def latest_before(stream, t: float):
    """Latest reading of `stream` taken at or before time t (None if there is none yet)."""
    i = int(np.searchsorted(stream.times, t, side="right")) - 1 if stream is not None else -1
    return stream.values[i] if i >= 0 else None


def run_trial(model, sources, arm, execute: bool, raw_tactile: bool, timeout_s: float, after_s: float):
    rec = Recorder(**sources)
    releaser = OnlineReleaser(model, raw_tactile=raw_tactile)
    tac, ft, prop = (rec.streams.get(k) for k in ("tactile", "wrench", "proprio"))
    done, released, t0 = 0, None, time.monotonic()
    rec.start()
    try:
        while released is None and time.monotonic() - t0 < timeout_s:
            n = len(tac.times)
            for i in range(done, n):  # every frame in order, so features match offline
                w, q = latest_before(ft, tac.times[i]), latest_before(prop, tac.times[i])
                if (ft is not None and w is None) or (prop is not None and q is None):
                    continue  # sensor threads start at different times: skip until all have reported
                d = releaser.step(tac.values[i], w, q)
                if d.should_release:
                    released = tac.times[i]
                    if execute and arm is not None:
                        arm.open_gripper()
                    # "release" only for a real opening: the offline F/T label stops searching there
                    rec.mark("release" if execute and arm is not None else "policy_release")
                    print(f"  RELEASE at {released - tac.times[0]:.2f} s (p={d.probability:.2f})"
                          f"{'' if execute else '  [dry run: gripper not opened]'}")
                    break
            done = n
            time.sleep(0.005)
        if released is None:
            print(f"  no release within {timeout_s:.0f} s")
        time.sleep(after_s)  # keep recording so the load drop after release is in the file
    finally:
        rec.stop()
    return rec


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--model", type=Path, required=True)
    p.add_argument("--participant", default="sim")
    p.add_argument("--object", default="sim")
    p.add_argument("--mass", type=float, default=0.5)
    p.add_argument("--xarm-ip")
    p.add_argument("--ft-port")
    p.add_argument("--gelsight", type=int, default=0)
    p.add_argument("--execute", action="store_true", help="really open the gripper on release")
    p.add_argument("--timeout", type=float, default=15.0)
    p.add_argument("--fake", action="store_true")
    p.add_argument("--fake-takes", type=int, default=1, help="fake mode: 1 = human takes the load, 0 = only touches")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--out", type=Path, default=Path("data/online"))
    args = p.parse_args()

    model = ReleaseModel.load(args.model)
    print(f"model: {','.join(model.parts)}, threshold {model.threshold}")
    args.out.mkdir(parents=True, exist_ok=True)
    n = len(list(args.out.glob(f"{args.participant}-{args.object}-t*.npz")))
    if args.fake:
        sources, arm = fake_sources(bool(args.fake_takes), args.seed)
        rec = run_trial(model, sources, arm, False, raw_tactile=False, timeout_s=min(args.timeout, 6.0), after_s=0.5)
    else:
        from scripts.record_handover import real_sources
        sources, arm = real_sources(args)
        input("Robot holds the object at the handover pose. Enter = start: ")
        rec = run_trial(model, sources, arm, args.execute, raw_tactile=True, timeout_s=args.timeout, after_s=1.0)

    trial_id = f"{args.participant}-{args.object}-t{n:03d}"
    trial = rec.to_trial(trial_id, metadata={"participant": args.participant, "object": args.object,
                                             "mass_kg": args.mass, "online_model": str(args.model),
                                             "executed": bool(args.execute and not args.fake)})
    save_trial(args.out / f"{trial_id}.npz", trial)
    ev = trial.metadata["events_s"]
    key = "release" if "release" in ev else "policy_release"
    if key in ev:
        r = min(int(np.searchsorted(trial.timestamps, ev[key])), len(trial.timestamps) - 1)
        fz = trial.wrench[:, 2]
        share = (fz[max(0, r - 2): r + 1].mean() - fz[:5].mean()) / -fz[:5].mean()
        label = label_from_wrench(trial)
        timing = f", {trial.timestamps[r] - trial.timestamps[label]:+.2f} s vs F/T label" if label is not None else ""
        print(f"  at {key} the human held {share:.0%} of the load (label: 80%){timing}")
    print(f"  saved {args.out / (trial_id + '.npz')}  rates {trial.metadata['rates_hz']}")


if __name__ == "__main__":
    main()
