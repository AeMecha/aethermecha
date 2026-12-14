"""Marker retarget using component-space samples from stride.py.
Average the two cycles, register each left/right landing to the world
plant clock, then separate the pose from root and ground translation.
"""

from pathlib import Path
import json
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d


class Transfer:
    def __init__(self, steps):
        data = json.loads(Path(__file__).with_name("Stride.json").read_text())
        a = {n: np.array(k)[:120] for n, k in data["joints"].items()}
        phase = 42 + 30 * steps

        def sample(v):
            avg = gaussian_filter1d((v[:60] + v[60:]) * 0.5, 1.4, mode="wrap", axis=0)
            return CubicSpline(
                np.arange(61), np.concatenate([avg, avg[:1]]), bc_type="periodic"
            )(phase % 60)

        def azimuth(n):
            x, y, z = (a[n + "_l"] - a[n + "_r"]).T
            return sample(np.degrees(np.arctan2(y, x)))

        self.hip = azimuth("thigh")
        self.shoulder = azimuth("upperarm")
        self.pelvis = sample(a["pelvis"] - a["pelvis"].mean(0))
        self.sway = sample((a["spine_05"] - a["pelvis"])[:, 0])
        self.arms = {}
        self.sole = {}
        self.lift = {}
        for side in "lr":
            self.arms[side] = sample(a["hand_" + side] - a["pelvis"])
            x, y, z = (a["ball_" + side] - a["foot_" + side]).T
            self.sole[side] = sample(np.degrees(np.arctan2(z, y))) + 18
            self.lift[side] = sample(a["foot_" + side][:, 2]) - 7.4
