"""Pressure House fabrication primitives, sharing the established metric unwrap."""

from pathlib import Path
from types import ModuleType

here = Path(__file__).resolve().parent
lib = next(
    d / "Research/PressureHouse/fabricate.py"
    for d in here.parents
    if (d / "Research/PressureHouse/fabricate.py").exists()
)
prefix = lib.read_text().split("# A brick turbine hall")[0]
prefix = prefix.replace(
    "assert all(t.area > 1.0e-9 for t in me.loop_triangles), name",
    "assert len(me.loop_triangles)>0",
).replace("SM_PH_", "SM_RM_")
assert "def emit(" in prefix and "export_scene.fbx" in prefix
# Only the upstream function library, isolated from this shot and its exports.
fab = ModuleType("pressure_house_tools")
fab.__file__ = str(lib)
exec(compile(prefix, str(lib), "exec"), fab.__dict__)  # noqa: S102
fab.D = here
(here / "Source").mkdir(exist_ok=True)
V, X, Y, Z = fab.V, fab.X, fab.Y, fab.Z
block, beam, pipe, bolt, flange, cylinder, emit = (
    fab.block,
    fab.beam,
    fab.pipe,
    fab.bolt,
    fab.flange,
    fab.cylinder,
    fab.emit,
)
from math import cos, sin, pi, tau, copysign
import bpy

# Dimensions in carriage metres, from finished steel datum. Poster UVs registered to pane.
fab.point = lambda p: (p[0], -p[1], p[2])


def rounded(w, h, r=0.05, n=6):
    return [
        (a * (w * 0.5 - r) + r * cos(t), b * (h * 0.5 - r) + r * sin(t))
        for j, (a, b) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)])
        for i in range(n + 1)
        for t in [(j + i / n) * pi / 2]
    ]


def rim(o, u, v, w, h, r, section, m):
    p = V(o)
    axis = u.cross(v)
    fab.loft(
        [
            [
                p + u * a + v * b + axis * d
                for a, b in rounded(w - 2 * k, h - 2 * k, r - k)
            ]
            for k, d in section
        ],
        m,
        True,
        False,
        True,
    )


def band(o, u, v, w, h, r, d, l, m):
    rim(o, u, v, w, h, r, [(0, -d * 0.5), (0, d * 0.5), (l, d * 0.5), (l, -d * 0.5)], m)


def plaque(o, u, v, w, h, r, d, m):
    p = V(o)
    fab.loft(
        [
            [p + u * a + v * b + u.cross(v) * q for a, b in rounded(w, h, r)]
            for q in [-d / 2, d / 2]
        ],
        m,
    )


def letters(t, o, u, h, w, m):
    i = len(fab.verts)
    fab.word(t, 0, 0, 0, h, m, w)
    for j in range(i, len(fab.verts)):
        x, y, z = fab.verts[j]
        fab.verts[j] = fab.point(V(o) + u * x + Z * z + u.cross(Z) * y)


def save(n):
    bpy.ops.wm.save_as_mainfile(filepath=str(here / (n + ".blend")), compress=True)
