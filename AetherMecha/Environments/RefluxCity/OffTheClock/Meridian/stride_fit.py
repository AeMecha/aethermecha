"""Map the local Unreal forward take to planted steps and CMU 14_31 to furniture."""

from pathlib import Path
import json
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d

base = Path(__file__).resolve().parent


def transfer_chair(t, name):
    height, angle = json.loads((base / "Chair.json").read_text())[name]
    start, end = (6.04, 7.57) if name == "rise" else (9.51, 11.31)
    u = np.clip((t - start) / (end - start), 0, 1)
    basis = np.linspace(0, 1, len(height))
    return np.clip((np.interp(u, basis, height) - 0.022) / 0.94, 0, 1), np.interp(
        u, basis, angle
    )


class Transfer:
    """Two strides over 120 intervals. At sample 45 the left heel has landed.
    Average the two repeats *after* removing root travel. Match R swing to the
    first passing pose, L to the next. Keep left/right asymmetry in the take."""

    def __init__(self, steps):
        data = json.loads((base / "Stride.json").read_text())["joints"]
        raw = {k: np.array(v) for k, v in data.items()}
        root = raw["pelvis"]

        def loop(trace):
            pair = (trace[:60] + trace[60:120]) * 0.5
            arr = gaussian_filter1d(pair, 1.55, axis=0, mode="wrap")
            return CubicSpline(
                np.arange(61), np.concatenate([arr, arr[:1]]), bc_type="periodic"
            )

        phase = (45 + 30 * steps) % 60

        def centered(trace):
            v = loop(trace)
            return v(phase) - v(np.arange(60)).mean(0)

        def horizontal(k):
            d = raw[k + "_l"] - raw[k + "_r"]
            return centered(np.rad2deg(np.arctan2(d[:, 1], d[:, 0])))

        def bank(k):
            d = raw[k + "_l"] - raw[k + "_r"]
            return centered(np.rad2deg(np.arctan2(-d[:, 2], d[:, 0])))

        self.hip = horizontal("thigh") * 0.66
        self.shoulder = horizontal("upperarm") * 0.64
        self.roll = bank("thigh") * 0.74
        self.sway = bank("upperarm") * 0.64
        rel = root - np.linspace(root[0], root[-1], 121)
        self.pelvis = centered(rel) * [1.04, 0.55, 0.68]
        self.arms, self.elbow, self.knee, self.swing = {}, {}, {}, {}
        for k, sg in (("l", 1), ("r", -1)):

            def joint(tag):
                return raw[tag + "_" + k] - root

            def bend(a, b, c):
                axis = joint(c) - joint(a)
                u = joint(b) - joint(a)
                perp = (
                    u
                    - axis
                    * (np.sum(u * axis, axis=1) / np.sum(axis * axis, axis=1))[:, None]
                )
                # Avoid a singular pole on near-straight donor frames.
                return loop(perp)(phase)

            self.knee[k] = bend("thigh", "calf", "foot") * [0.48, 0.66, 0.52] + [
                sg * 1.8,
                6,
                0,
            ]
            self.elbow[k] = bend("upperarm", "lowerarm", "hand") * [
                0.77,
                0.86,
                0.74,
            ] + [sg * 2, -5, -1]
            self.arms[k] = [sg * 26, 6, 2] + centered(joint("hand")) * [
                0.63,
                0.49,
                0.54,
            ]
            foot = raw["foot_" + k]
            ball = joint("ball") - joint("foot")
            pitch = np.degrees(np.arctan2(ball[:, 2], ball[:, 1]))
            i = 45 if k == "r" else 15

            def take(a):
                return a[i : i + 31]

            sign = sg
            surge = take(foot[:, 1])
            width = take(foot[:, 0])
            self.swing[k.upper()] = np.column_stack(
                [
                    np.maximum.accumulate(
                        np.clip((surge - surge[0]) / (surge[-1] - surge[0]), 0, 1)
                    ),
                    np.maximum(take(foot[:, 2]) - 7.5, 0) * 0.48,
                    (take(pitch) - np.median(pitch[foot[:, 2] < 8.2])) * 0.48,
                    sign * (width - np.linspace(width[0], width[-1], 31)) * 0.65,
                ]
            )

    def boot(self, side, swing):
        a = self.swing[side]
        p, h, r, x = [np.interp(swing, np.arange(31) / 30, u) for u in a.T]
        e = np.minimum(1, 7 * swing * (1 - swing))
        return p, h * e, r * e, x * e
