"""Paint only drainage, handling and bearing marks from the placement of actual assemblies."""

import numpy as np
from pathlib import Path
from PIL import Image

rng = np.random.default_rng(927)
w, h = 3072, 2048
u = np.arange(w)[None, :] / 64.0 - 24
v = 20.0 - np.arange(h)[:, None] / 64.0
out = np.zeros((3, h, w), np.float32)


def mark(layer, x, z, width, height, strength, drip=False):
    i = round((20 - z) * 64)
    j = round((x + 24) * 64)
    k = int(2.7 * width * 64) + 2
    n = int(2.7 * height * 64) + 2
    ys = slice(max(i - (0 if drip else n), 0), min(i + n, h))
    xs = slice(max(j - k, 0), min(w, j + k))
    dist = (z - v[ys]) / height
    d = (u[:, xs] - x) / width
    out[layer, ys, xs] += strength * np.exp(
        -((d + 0.13 * np.sin(12 * dist)) ** 2) - (dist if drip else dist**2)
    )


for e in [-0.45, 8.35, 17.15]:
    for z in [13.1, 8.46, 1.62]:
        for side in [-1, 1]:
            for j in range(11):
                mark(
                    0,
                    e + side * rng.uniform(0.19, 0.84),
                    z,
                    rng.uniform(0.025, 0.19),
                    rng.uniform(0.5, 3.3),
                    rng.uniform(0.14, 0.71),
                    True,
                )
for j in range(16):
    a = (j + 0.5) * np.pi / 8
    x = -5.08 + 3.2 * np.cos(a)
    z = 6.92 + 3.2 * np.sin(a)
    mark(1, x, z, 0.23, 0.20, 0.7)
    mark(2, x, z, 0.06, 0.36, 0.61, True)
for x in [-10.72, -9.46, -8.73, 8.26, 8.96, 17.18]:
    for z in [4.45, 9.64, -1.12]:
        mark(1, x, z, 0.35, 0.27, 0.73)
        mark(2, x, z, 0.17, 1.57, 0.42, True)
for x in [-5.06, 1.54, -1.53, 4.42, 8.23, 11.36]:
    mark(1, x, 1.6, 0.61, 0.31, 0.81)
for x in np.arange(-23, 23, 1.5):
    for j in range(3):
        mark(0, x + rng.uniform(-0.36, 0.36), -0.46, 0.081, 0.72, 0.68, True)
# Drainage paths near flange seals, the window sill and viaduct bearing plates.
for x in [-10.72, -9.46, -8.73, 8.26, 8.96, 17.18]:
    for z in [-1.33, 4.24, 9.49, 14.23]:
        for j in range(10):
            dx = rng.uniform(-0.39, 0.39)
            mark(
                0,
                x + dx,
                z,
                0.019 + rng.random() * 0.052,
                0.4 + rng.random() * 1.01,
                0.47,
                True,
            )
            mark(1, x + dx, z, 0.051, 0.12, 0.669)
for x in np.arange(-10, 24, 1.98):
    for j in range(7):
        mark(1, x + rng.uniform(-0.37, 0.37), 1.473, 0.083, 0.177, 0.48)
        mark(2, x + rng.uniform(-0.21, 0.21), 1.567, 0.033, 0.49, 0.79, True)
for x in [3.95, 12.75, 21.55]:
    for j in range(40):
        a = np.pi * j / 40
        u0 = x + 3.66 * np.cos(a)
        z = 8.5 + 3.66 * np.sin(a)
        mark(0, u0, z, 0.107, 0.46, 0.58, True)
        mark(2, u0, 1.83, 0.083, 0.69, 0.425, True)
for x in [-5.08]:
    for j in range(48):
        a = j * np.pi / 24.0
        mark(0, x + 3.29 * np.cos(a), 6.92 + 3.29 * np.sin(a), 0.052, 1.1, 0.81, True)
# Intermittent erosion from the stored iron photograph, restricted to those zones.
stock = Image.open(
    Path(__file__).resolve().parents[2]
    / "Environments/RefluxCity/MaintenanceRoom/JaysQuarters/Surfaces/T_Q_IronRough.jpg"
).convert("L")
t = np.asarray(stock.resize((900, 900)), dtype=np.float32) / 255.0
out[1] *= np.tile(np.clip((t - np.median(t)) * 4.8 + 0.75, 0.015, 2.1), (3, 4))[:h, :w]
Image.fromarray((out.transpose((1, 2, 0)).clip(0, 1) * 255).astype("uint8")).save(
    Path(__file__).with_name("Source") / "T_PH_Leaks.png"
)
