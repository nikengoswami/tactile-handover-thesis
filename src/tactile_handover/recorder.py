"""Multi-sensor handover recorder: one polling thread per sensor, merged into a TactileTrial.

Each source is a zero-arg callable returning a numpy array (one reading). Timestamps use
time.monotonic(). GelSight frames are the reference clock; wrench and proprio are resampled
onto them with align_stream. Hardware adapters live in hardware.py.
"""
from __future__ import annotations

import threading
import time
from typing import Callable

import numpy as np

from .trial_data import TactileTrial, align_stream

Source = Callable[[], np.ndarray]


class Stream:
    def __init__(self, name: str, read: Source, rate_hz: float):
        self.name, self.read, self.period = name, read, 1.0 / rate_hz
        self.times: list[float] = []
        self.values: list[np.ndarray] = []
        self.errors = 0

    def poll(self, stop: threading.Event) -> None:
        next_t = time.monotonic()
        while not stop.is_set():
            try:
                value = np.asarray(self.read(), dtype=float)
                self.times.append(time.monotonic())
                self.values.append(value)
            except Exception:  # keep recording; report count at the end
                self.errors += 1
            next_t += self.period
            time.sleep(max(0.0, next_t - time.monotonic()))


class Recorder:
    """Usage: rec = Recorder(tactile=(cam, 25), wrench=(ft, 100), proprio=(arm, 50)); rec.start();
    ...; rec.mark("release"); ...; rec.stop(); trial = rec.to_trial("p01-t001")."""

    def __init__(self, **sources: tuple[Source, float]):
        if "tactile" not in sources:
            raise ValueError("a tactile source is required (it is the reference clock)")
        self.streams = {name: Stream(name, fn, hz) for name, (fn, hz) in sources.items()}
        self.events: dict[str, float] = {}
        self._stop = threading.Event()
        self._threads: list[threading.Thread] = []

    def start(self) -> None:
        self._stop.clear()
        self._threads = [threading.Thread(target=s.poll, args=(self._stop,), daemon=True)
                         for s in self.streams.values()]
        for t in self._threads:
            t.start()

    def mark(self, event: str) -> None:
        self.events[event] = time.monotonic()

    def stop(self) -> None:
        self._stop.set()
        for t in self._threads:
            t.join(timeout=2.0)

    def to_trial(self, trial_id: str, release_event: str = "release", metadata: dict | None = None,
                 reference_frames: int = 5) -> TactileTrial:
        return build_trial(trial_id, self.streams, self.events, release_event, metadata, reference_frames)


def build_trial(trial_id: str, streams: dict[str, Stream], events: dict[str, float],
                release_event: str = "release", metadata: dict | None = None,
                reference_frames: int = 5) -> TactileTrial:
    """Merge streams onto the tactile clock. Tactile becomes |frame - mean of first frames|
    (contact map from a raw GelSight image). Times are stored relative to the first frame."""
    tac = streams["tactile"]
    if len(tac.times) <= reference_frames:
        raise ValueError(f"only {len(tac.times)} tactile frames recorded")
    t = np.asarray(tac.times)
    frames = np.stack(tac.values)
    if frames.ndim == 4:  # colour image -> grey
        frames = frames.mean(axis=-1)
    frames = np.abs(frames - frames[:reference_frames].mean(axis=0))

    aligned = {}
    for name in ("wrench", "proprio"):
        s = streams.get(name)
        if s is not None and s.times:
            aligned[name] = align_stream(np.asarray(s.times), np.stack(s.values), t)

    release = events.get(release_event)
    release_idx = int(np.searchsorted(t, release)) if release is not None else None
    if release_idx is not None and release_idx >= len(t):
        release_idx = None
    meta = dict(metadata or {})
    meta["events_s"] = {k: v - t[0] for k, v in events.items()}
    meta["sensor_errors"] = {n: s.errors for n, s in streams.items() if s.errors}
    meta["rates_hz"] = {n: (len(s.times) - 1) / (s.times[-1] - s.times[0])
                        for n, s in streams.items() if len(s.times) > 1}
    return TactileTrial(trial_id=trial_id, tactile=frames, timestamps=t - t[0],
                        release_time=release_idx, metadata=meta, **aligned)
