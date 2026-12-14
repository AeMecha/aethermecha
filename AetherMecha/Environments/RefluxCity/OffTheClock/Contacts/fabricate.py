"""Stage B. Pressure House metric profile tooling. Metres, +Y out through door."""

from pathlib import Path
import sys, json, math

root = Path(__file__).resolve().parent
prior = root.parent / "Residence"
base = root.parent / "Authoring"
src = (base / "fabricate_home.py").read_text()
exec(src.split("def build():")[0])
exec("def pad(" + src.split("def pad(")[1].split("def living():")[0])


def annulus(p, profile, m, n=56):
    # A closed annular section, including the wall of the bore. No end caps across aperture.
    fab.loft(
        [
            [
                V(p) + Z * h + r * (X * cos(tau * i / n) + Y * sin(tau * i / n))
                for i in range(n)
            ]
            for h, r in profile
        ],
        m,
        True,
        False,
        True,
    )


def run(name):
    exec(compile((root / name).read_text(), str(root / name), "exec"), globals())


def remap(first, op):
    for i in range(first, len(fab.verts)):
        fab.verts[i] = fab.point(op(*fab.point(fab.verts[i])))


def flat(t, p, h, w, m):
    i = len(fab.verts)
    letters(t, (0, 0, 0), X, h, w, m)
    remap(i, lambda x, y, z: (-x + p[0], z + p[1], p[2] - y * 0.19))


for script in ["courier.py", "supper.py", "devices.py"]:
    run(script)
(root / "Parts.json").write_text(json.dumps(fab.modules, indent=2))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(root / "Delivery.blend"), compress=True)
