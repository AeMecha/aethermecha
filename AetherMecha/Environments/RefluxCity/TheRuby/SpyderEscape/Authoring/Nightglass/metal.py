"""Folded conduit guards, return grilles and shutter hardware. Unreal coordinates in m."""

from pathlib import Path
import sys
import bpy

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[3] / "NightTransit/Panorama/Authoring/Hush"))
from forge import block, beam, cylinder, emit, fab

fab.D = here
(here / "Source").mkdir(exist_ok=True)
# Walls remain at +/-3.51. Stay outside the refuge walking and camera volumes.
for side in [-1, 1]:
    for j in range(5):
        y = 29.1 + 1.90 * j
        for z in [0.49, 2.19, 3.17]:
            block((side * 3.24, y, z), (0.09, 0.36, 0.125), "Cast")
            for dy in (-0.117, 0.117):
                cylinder(
                    (side * 3.21, y + dy, z),
                    (side * 3.167, y + dy, z),
                    0.026,
                    "Zinc",
                    8,
                )
        for sy in (-1, 1):
            block((side * 3.22, y + sy * 0.102, 1.25), (0.10, 0.042, 0.96), "Steel")
        for z in (0.807, 1.694):
            block((side * 3.23, y, z), (0.12, 0.24, 0.074), "Cast")
        for idx in range(4):
            block((side * 3.198, y, 0.99 + idx * 0.177), (0.027, 0.21, 0.014), "Black")
        if j < 4:
            b = y + 0.95
            block(
                (side * 3.49, b, 1.42),
                (0.088, 1.57, 2.52),
                "Steel" if j % 3 else "Cast",
            )
            block((side * 3.407, b, 2.29), (0.10, 1.24, 0.45), "Black")
            for i in range(7):
                block(
                    (side * 3.339, b, 2.109 + i * 0.057), (0.061, 1.18, 0.023), "Cast"
                )
            for off in [-0.41, 0.41]:
                block((side * 3.396, b + off, 0.42), (0.12, 0.072, 0.72), "Cast")
            block((side * 3.31, b, 0.60), (0.16, 1.56, 0.086), "Zinc")
            block((side * 3.41, b, 0.28), (0.091, 1.56, 0.27), "Black")
            for z in [1.17, 1.27]:
                cylinder(
                    (side * 3.394, y + 0.14, z),
                    (side * 3.394, y + 1.76, z),
                    0.036,
                    "Steel",
                )
            for o in [-0.55, 0.55]:
                block((side * 3.406, b + o, 1.222), (0.147, 0.056, 0.218), "Cast")
        beam((side * 3.19, y, 3.27), (side * 2.46, y, 4.14), 0.145, 0.116, "Steel")
        block((side * 2.65, y, 4.202), (1.4, 0.14, 0.203), "Cast")
        block((side * 2.65, y, 4.085), (1.44, 0.206, 0.045), "Zinc")
    for i in range(3):
        x = side * (2.81 - 0.27 * i)
        cylinder(
            (x, 28.08, 3.955),
            (x, 37.94, 3.955),
            0.104,
            "Steel" if i != 1 else "Black",
            24,
        )
        for y in (28.38, 32.31, 35.74, 37.65):
            cylinder((x, y - 0.042, 3.955), (x, y + 0.042, 3.955), 0.131, "Cast", 24)
            cylinder((x, y - 0.007, 3.955), (x, y + 0.007, 3.955), 0.134, "Zinc", 24)
    if side == -1:
        for y in (29.7, 32.6, 35.5):
            for dy in (-0.099, 0.099):
                block((0, y + dy, 4.27), (2.22, 0.044, 0.14), "Steel")
            # Keep the strips clear, with staggered short protective tabs.
            for j in range(10):
                block((j * 0.22 - 1.0, y, 4.263), (0.017, 0.186, 0.048), "Black")
            for x in (-1.11, 1.11):
                block((x, y, 4.28), (0.08, 0.214, 0.192), "Cast")
    # A flush return below the shutter shoulder, just outside the padded door seal.
    x = side * 2.72
    for z in (0.4, 1.75, 2.63):
        block((x, 28.16, z), (0.83, 0.14, 0.112), "Steel")
    for dx in (-0.21, 0.21):
        cylinder((x + dx, 28.15, 0.10), (x + dx, 28.15, 2.66), 0.056, "Cast")
    for z in (0.55, 1.09, 2.52):
        block((x, 28.212, z), (0.642, 0.12, 0.19), "Black")
        block((x, 28.28, z), (0.461, 0.045, 0.115), "Teal")
emit("LockReturn", 0.003)
bpy.ops.wm.save_as_mainfile(filepath=str(here / "Return.blend"), compress=True)
