"""Thin hardware adapters returning one numpy reading per call, for recorder.Recorder.

UNVERIFIED: written from memory of the vendor SDKs/docs, not tested on the lab hardware.
Check each against the real setup (Xinyu: xArm + F/T; Rickmer: GelSight) before trusting data.
Imports are lazy so the rest of the package works without these drivers installed.
"""
from __future__ import annotations

import numpy as np


class XArmProprio:
    """Joint angles (rad) + Robotiq 2F-140 position via the xArm SDK (pip: xarm-python-sdk).
    UNVERIFIED: XArmAPI, get_servo_angle(is_radian=True), robotiq_get_status() return formats."""

    def __init__(self, ip: str, read_gripper: bool = True):
        from xarm.wrapper import XArmAPI
        self.arm = XArmAPI(ip)
        self.read_gripper = read_gripper

    def __call__(self) -> np.ndarray:
        code, joints = self.arm.get_servo_angle(is_radian=True)
        if code != 0:
            raise RuntimeError(f"xArm get_servo_angle code {code}")
        values = list(joints[:7])
        if self.read_gripper:
            code, status = self.arm.robotiq_get_status()
            if code != 0:
                raise RuntimeError(f"robotiq_get_status code {code}")
            values.append(float(status[-2]) if hasattr(status, "__len__") else float(status))
        return np.asarray(values, dtype=float)

    def open_gripper(self) -> None:
        self.arm.robotiq_open(wait=False)


class RobotiqFT300:
    """Robotiq FT 300-S over USB serial in data-stream mode.
    UNVERIFIED: 19200 baud; stream frame = 0x20 0x4E + 6 int16 LE (Fx,Fy,Fz /100 N; Mx,My,Mz /1000 Nm) + CRC16;
    stream starts by writing 0x0200 to register 410 (Modbus RTU). It may instead be wired through the
    xArm tool I/O; ask Xinyu."""

    START = bytes([0x09, 0x10, 0x01, 0x9A, 0x00, 0x01, 0x02, 0x02, 0x00, 0xCD, 0xCA])

    def __init__(self, port: str, baud: int = 19200):
        import serial
        self.ser = serial.Serial(port, baud, timeout=0.1)
        self.ser.write(self.START)
        self.bias = np.zeros(6)

    def _frame(self) -> np.ndarray:
        while True:
            if self.ser.read(1) == b"\x20" and self.ser.read(1) == b"\x4e":
                raw = self.ser.read(14)
                if len(raw) == 14:
                    v = np.frombuffer(raw[:12], dtype="<i2").astype(float)
                    return np.concatenate([v[:3] / 100.0, v[3:] / 1000.0])

    def zero(self, samples: int = 50) -> None:
        self.bias = np.mean([self._frame() for _ in range(samples)], axis=0)

    def __call__(self) -> np.ndarray:
        self.ser.reset_input_buffer()
        return self._frame() - self.bias


class GelSightMini:
    """GelSight Mini as a USB camera via OpenCV. UNVERIFIED: device index, native resolution;
    gsrobotics may crop/resize. Returns a greyscale frame downscaled by `scale`."""

    def __init__(self, device: int = 0, scale: float = 0.25):
        import cv2
        self.cv2, self.scale = cv2, scale
        self.cap = cv2.VideoCapture(device)
        if not self.cap.isOpened():
            raise RuntimeError(f"cannot open camera {device}")

    def __call__(self) -> np.ndarray:
        ok, frame = self.cap.read()
        if not ok:
            raise RuntimeError("GelSight frame grab failed")
        grey = self.cv2.cvtColor(frame, self.cv2.COLOR_BGR2GRAY)
        return self.cv2.resize(grey, None, fx=self.scale, fy=self.scale)
