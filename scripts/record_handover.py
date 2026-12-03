"""Record handover trials on the real setup. Per trial: Enter = start, Enter = release (opens
gripper + marks label), Enter = stop. Saves data/real/<participant>-<object>-tNNN.npz.

Usage: python scripts/record_handover.py --participant p01 --object cup --mass 0.3 \
         --xarm-ip 192.168.1.xxx --ft-port COM3 --gelsight 0 [--fake]
--fake uses the synthetic simulator as sensors, to test the workflow without hardware.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.tactile_handover.recorder import Recorder
from src.tactile_handover.trial_data import save_trial


def fake_sources():
    import itertools

    from src.tactile_handover.handover_sim import generate_handover_trial
    sim = generate_handover_trial("fake", length=100000 // 40)
    frames, wrench, prop = (itertools.cycle(a) for a in (sim.tactile, sim.wrench, sim.proprio))
    return dict(tactile=(lambda: next(frames), 25), wrench=(lambda: next(wrench), 100),
                proprio=(lambda: next(prop), 50)), None


def real_sources(args):
    from src.tactile_handover.hardware import GelSightMini, RobotiqFT300, XArmProprio
    arm, ft = XArmProprio(args.xarm_ip), RobotiqFT300(args.ft_port)
    ft.zero()
    return dict(tactile=(GelSightMini(args.gelsight), 25), wrench=(ft, 100), proprio=(arm, 50)), arm


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--participant", required=True)
    p.add_argument("--object", required=True)
    p.add_argument("--mass", type=float, required=True)
    p.add_argument("--xarm-ip")
    p.add_argument("--ft-port")
    p.add_argument("--gelsight", type=int, default=0)
    p.add_argument("--out", type=Path, default=Path("data/real"))
    p.add_argument("--fake", action="store_true")
    args = p.parse_args()

    sources, arm = fake_sources() if args.fake else real_sources(args)
    args.out.mkdir(parents=True, exist_ok=True)
    n = len(list(args.out.glob(f"{args.participant}-{args.object}-t*.npz")))
    while True:
        if input(f"[trial {n:03d}] Enter=start, q=quit: ").strip() == "q":
            break
        rec = Recorder(**sources)
        rec.start()
        input("  recording... Enter=RELEASE ")
        rec.mark("release")
        if arm is not None:
            arm.open_gripper()
        cmd = input("  Enter=stop+save, f=failed/no-take (save without release), d=discard: ").strip()
        rec.stop()
        if cmd == "d":
            continue
        if cmd == "f":
            rec.events.pop("release")
        trial_id = f"{args.participant}-{args.object}-t{n:03d}"
        try:
            trial = rec.to_trial(trial_id, metadata={"participant": args.participant,
                                                      "object": args.object, "mass_kg": args.mass})
        except ValueError as err:
            print(f"  NOT saved: {err}")
            continue
        save_trial(args.out / f"{trial_id}.npz", trial)
        print(f"  saved {trial_id}: {len(trial.timestamps)} frames, rates {trial.metadata['rates_hz']}")
        n += 1


if __name__ == "__main__":
    main()
