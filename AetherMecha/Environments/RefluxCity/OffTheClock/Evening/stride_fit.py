"""CMU 07_04 and 14_31. Retarget markers in the actor's travelling frame.
World-space foot locks and the hand targets take priority during contact.
"""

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
    def __init__(self, steps):
        phase = (steps * 0.5) % 1
        data = np.load(
            base.parents[1] / "TheRuby/SpyderTunnel/Source/SlowWalk_07_04.npz"
        )

        def sample(name):
            a = gaussian_filter1d(data[name], 2.4, axis=0, mode="wrap")
            return CubicSpline(
                np.arange(257) / 256, np.concatenate([a, a[:1]]), bc_type="periodic"
            )(phase)

        self.hip = -sample("pelyaw")
        self.shoulder = -sample("ribyaw")
        self.pelvis = np.column_stack(
            [sample("side") * 83, -sample("surge") * 48, sample("rise") * 100]
        )
        self.sway = -sample("ribroll")
        self.roll = -sample("pelroll")
        self.arms = {}
        self.swing = {}
        for side, sign in [("L", 1), ("R", -1)]:
            arm = sample(side + "upper") + sample(side + "fore")
            arm -= arm.mean(0)
            self.arms[side.lower()] = [sign * 26, 6, 2] + arm * [74, -88, 81]
            self.swing[side] = [
                data[side + k] for k in ("progress", "lift", "pitch", "out")
            ]

    def boot(self, side, swing):
        w, lift, pitch, out = self.swing[side]

        # Register flat / toe off / pass / heel strike / flat to the destination stride.
        def track(v):
            return np.interp(0.302 + 0.558 * swing, np.arange(257) / 256, v)

        d = track(w)
        d = np.clip(
            (d - np.interp(0.302, np.arange(257) / 256, w))
            / (
                np.interp(0.86, np.arange(257) / 256, w)
                - np.interp(0.302, np.arange(257) / 256, w)
            ),
            0,
            1,
        )
        envelope = np.sin(np.pi * swing) ** 0.68
        return (
            d,
            track(lift) * 63 * envelope,
            -track(pitch) * 0.49 * envelope,
            track(out) * 41 * envelope,
        )
