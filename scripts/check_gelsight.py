"""Bench check for the GelSight Mini (no robot needed).

    python scripts/check_gelsight.py --list          # which camera indices open, at what size
    python scripts/check_gelsight.py --device 1      # live contact score; press the gel

Keep the gel untouched for the first second (baseline). Then press with a finger / object;
the score (mean abs grey change vs baseline) should jump clearly and drop back on release.
Saves baseline.png and peak.png (strongest contact) to --out.
"""
import argparse
import sys
import time
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.tactile_handover.hardware import GelSightMini


def list_cameras(n: int = 6) -> None:
    for i in range(n):
        cap = cv2.VideoCapture(i)
        ok, frame = cap.read() if cap.isOpened() else (False, None)
        print(f"camera {i}: " + (f"{frame.shape[1]}x{frame.shape[0]} @ {cap.get(cv2.CAP_PROP_FPS):.0f} fps" if ok else "-"))
        cap.release()


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--list", action="store_true")
    p.add_argument("--device", type=int, default=0)
    p.add_argument("--seconds", type=float, default=20)
    p.add_argument("--out", type=Path, default=Path("results/gelsight_check"))
    a = p.parse_args()
    if a.list:
        return list_cameras()

    cam = GelSightMini(a.device, scale=1.0)
    base = np.mean([cam().astype(np.float32) for _ in range(15)], axis=0)
    print(f"frame {base.shape[1]}x{base.shape[0]}, baseline mean {base.mean():.1f}. Press the gel now.")
    peak, peak_img, n, t0 = 0.0, base, 0, time.time()
    while time.time() - t0 < a.seconds:
        img = cam()
        n += 1
        score = float(np.abs(img - base).mean())
        if score > peak:
            peak, peak_img = score, img
        print(f"\rcontact {score:6.2f}  peak {peak:6.2f}  " + "#" * min(int(score), 60) + " " * 10, end="")
    print(f"\n{n / a.seconds:.1f} fps read rate, peak contact {peak:.2f}")
    a.out.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(a.out / "baseline.png"), base.astype(np.uint8))
    cv2.imwrite(str(a.out / "peak.png"), np.asarray(peak_img).astype(np.uint8))
    print(f"saved {a.out}/baseline.png, peak.png")


if __name__ == "__main__":
    main()
