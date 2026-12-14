"""A shift kitchen fitted into a single old arch. One shade left up.
Metres, mounted on the surviving steel transom of the return wall.
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from forge import *

# Base, canopy and returns between the edges of the intrados
for z, w in [(-0.094, 5.82), (2.361, 5.72)]:
    block((0, 1, z), (w, 2.62, 0.143), "Frame")
    block((0, -0.31, z), (w, 0.14, 0.064), "Steel")
for x in [-2.75, -1.64, -0.53, 0.58, 1.69, 2.8]:
    block((x, 0.032, 1.14), (0.081, 0.214, 2.31), "Frame")
    block((x, -0.079, 1.14), (0.026, 0.033, 2.31), "Steel")
    block((x, 0.97, -0.199), (0.099, 2.48, 0.125), "Steel")
    beam((x, 1.61, -0.91), (x, -0.021, -0.206), 0.085, 0.095, "Frame")
for x in [-2.756, 2.81]:
    block((x, 1.193, 1.125), (0.098, 2.26, 2.32), "Frame")
for i in range(5):
    x = -2.195 + 1.11 * i
    for z in [0.649, 1.959]:
        block((x, 0.02, z), (1.047, 0.116, 0.062), "Frame")
    block((x, 0.021, 0.311), (1.069, 0.12, 0.62), "Steel")
    block(
        (x, 2.2, 1.132),
        (1.121, 0.088, 2.342),
        ["Gasket", "Sleep", "Reading", "Sleep", "Gasket"][i],
    )
    for k in range([18, 7, 3, 5, 19][i]):
        block(
            (x, 0.102, 2.255 - k * 0.084),
            (1.052, 0.09, 0.065),
            "Gasket" if i == 4 else "Frame",
        )
    for u in [-0.31, 0.32]:
        cylinder(
            (x + u, 0.11, 2.305),
            (x + u, 0.11, 2.21 - [17, 6, 2, 4, 18][i] * 0.084),
            0.006,
            "Gasket",
        )
for z in [0.73, 0.985]:
    cylinder((-2.867, -0.303, z), (2.855, -0.303, z), 0.022, "Steel")
for x in [-2.726, -0.535, 1.699, 2.8]:
    cylinder((x, -0.303, -0.085), (x, -0.303, 1.005), 0.027, "Steel")
# Counter, flask and a few cups. A pendant over the well-used end.
block((0.12, 1.74, 0.44), (3.71, 0.63, 0.86), "Frame")
block((0.12, 1.74, 0.902), (3.8, 0.69, 0.067), "Porcelain")
for x, y, h, r, m in [
    (-0.63, 1.525, 0.142, 0.062, "Lacquer"),
    (0.093, 1.601, 0.343, 0.069, "Steel"),
    (0.41, 1.53, 0.116, 0.055, "Porcelain"),
    (0.8, 1.78, 0.39, 0.091, "Gasket"),
]:
    cylinder((x, y, 0.93), (x, y, 0.93 + h), r, m)
    cylinder((x, y, 0.93 + h), (x, y, 0.952 + h), r * 0.775, "Black")
for x in [-0.193, 1.212]:
    z = 1.692 if x < 0 else 1.782
    cylinder((x, 1, z), (x, 1, 2.307), 0.014, "Black")
    cylinder(
        (x, 1, z - 0.058), (x, 1, z + 0.057), 0.141, "Ember" if x < 0 else "Porcelain"
    )
    cylinder((x, 1, z + 0.051), (x, 1, z + 0.086), 0.234, "Gasket")
for j in range(2):
    x = 0.58 - 1.177 * j
    for k in [-1, 1]:
        cylinder((x + k * 0.212, 0.67, 0), (x + k * 0.212, 0.67, 1.153), 0.025, "Frame")
    block((x, 0.666, 1.072), (0.45, 0.064, 0.143), "Frame")
    block((x, 0.78, 0.581), (0.46, 0.364, 0.066), "Wool")
# A trailing plant cuts the light at the end of the sill
cylinder((-1.39, 0.46, 0.708), (-1.39, 0.46, 0.91), 0.104, "Black")
for i in range(12):
    t = i * 2.4
    x = -1.39 + 0.115 * cos(t)
    z = 0.978 + 0.025 * i
    beam((-1.39, 0.46, 0.86), (x, 0.46, z), 0.013, 0.014, "Black")
    beam(
        (x, 0.46, z),
        (x + 0.147 * cos(t), 0.46 + 0.17 * sin(t), z + 0.116 * cos(i)),
        0.084,
        0.036,
        "Bottle",
    )
emit("Shift", 0.004)
save("Transom")
