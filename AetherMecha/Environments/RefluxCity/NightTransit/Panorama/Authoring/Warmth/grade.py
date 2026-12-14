"""Per-gate print. Inputs are linear sRGB EXRs from MRQ with the UE tone curve disabled."""

import sys, os
from pathlib import Path
import numpy as np, cv2, OpenEXR

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "Undercurrent"))
import finish as optics

RAW = optics.RAW.parent / "Warmth"
OUT = optics.OUT.parent / "Warmth"
optics.RAW = RAW
cv2.setNumThreads(2)
F = optics.F
Y = optics.Y
glow = optics.glow


def read(path):
    with OpenEXR.File(str(path)) as e:
        return F(e.channels()["RGBA"].pixels[:, :, :3]).copy(), dict(e.header())


def print_frame(col, exp=1.0, size=1):
    x = np.maximum(col * exp, 0)
    l = x @ Y
    bright = x * np.maximum(0, 1 - 0.19 / (l + 0.001))[..., None]
    m = glow(bright, 14 * size)
    x += (
        0.09 * (glow(bright, 3.5 * size) - bright)
        + 0.055 * (m - bright)
        + 0.028 * (glow(bright, 50 * size) - bright)
    )
    x += 0.014 * m * F([1, 0.33, 0.09])
    l = x @ Y
    log = np.log2(l + 0.016)
    x *= np.exp2(0.10 * np.clip(log - glow(log, 22 * size), -1.2, 1.25))[..., None]
    x *= (
        F([0.96, 0.985, 1.02])
        + F([0.12, 0.046, -0.055]) * (1 - np.exp(-l / 0.26))[..., None]
    )
    s = (0.05 + 0.085 * l / (l + 0.70))[..., None]
    x = x * (1 - s) + (x @ Y)[..., None] * s
    x /= 1 + 0.38 * np.maximum(0, l - 0.63)[..., None] ** 0.72
    v = (np.maximum(0, x) * 0.81 / 0.18) ** 1.065 * 0.18
    t = v * (2.31 * v + 0.024) / (v * (2.36 * v + 0.55) + 0.145)
    y = np.where(t < 0.0031308, 12.92 * t, 1.055 * t ** (1 / 2.4) - 0.055)
    return np.clip(y * 255 + 0.5, 0, 255).astype("uint8")


if __name__ == "__main__":
    for folder in sys.argv[1:]:
        path = sorted((RAW / folder).glob("*.exr"))[-1]
        c, h = read(path)
        print(
            path.name,
            np.quantile(c @ Y, [0.01, 0.2, 0.5, 0.9, 0.99, 0.999, 1]),
            [k for k in h if "focalLength" in k],
        )
        cv2.imwrite(
            str(RAW / (folder + ".jpg")),
            print_frame(c, float(os.getenv("E", "1")), c.shape[1] / 1920)[:, :, ::-1],
            [1, 96],
        )
