"""Linked Stage A set plus replacement groups and new dressing. Metres in Unreal axes."""

from pathlib import Path
import json, sys, math, random

root = Path(__file__).resolve().parent
base = root.parent / "Authoring"
sys.path.insert(0, str(root))
# Share the geometry helpers and original deterministic fabrication data.
src = (base / "fabricate_home.py").read_text()
exec(compile(src.split("def build():")[0], str(base / "fabricate_home.py"), "exec"))
exec("def pad(" + src.split("def pad(")[1].split("def living():")[0])
from travel import *

S = root / "Source"
S.mkdir(exist_ok=True)
with bpy.data.libraries.load(str(base / "TransferSix.blend"), link=False) as (
    ref,
    scene,
):
    scene.objects = list(ref.objects)
replace = {
    "Shutter",
    "RailSofa",
    "HomeLibrary",
    "RollerTools",
    "RubyDesk",
    "RelayHall",
    "Threshold",
    "Landing",
    "Wayfinding",
    "BenchRepairs",
    "Supper",
    "TransferDetails",
}
for ob in scene.objects:
    if ob.name[6:] in replace:
        bpy.data.objects.remove(ob)
    else:
        bpy.context.collection.objects.link(ob)

bulbs = []
prints = {}


def run(script):
    exec(compile((root / script).read_text(), str(root / script), "exec"), globals())


def module_src(txt, first, last):
    return txt[txt.index(first) : txt.index(last)]


def shift_table(start=0):
    for k in range(start, len(fab.verts)):
        x, y, z = fab.verts[k]
        fab.verts[k] = (x, y - 0.204, z + 0.0175)


def install():
    # Restage the same architecture. The overhead return is now outside the header.
    text = module_src(src, "def build():", '    part("Riser"').split(
        '    part("RelayHall"'
    )[0]
    text = (
        text[: text.index("    for s in (-1, 1):\n        b((s * 0.938")]
        + text[text.index("    for x in [-3.9,") :]
    )
    text = (
        text.replace("(-3.12, 6.8)", "(-3.12, 8.3)")
        .replace("range(-3, 6)", "range(-3, 7)")
        .replace("1.95, 4.08", "2.65, 4.08")
        .replace("15, 11, 0.30", "15, 12.5, 0.30")
    )
    text += '    part("RelayHall",0.006)\nbuild()\n'
    exec(text, globals())
    frame = module_src(
        src, "    for s in [-1, 1]:\n        for i in range(4):", "    # Upper slats"
    )
    exec("if True:\n" + frame, globals())
    hall = module_src(src, "    for z, r, m in [\n        (2.67", '    part("Landing"')
    # Recess only far-side fabric. Keep the utilities on our side in place.
    a, b = hall.split("    for y in [4.04")
    start = len(fab.verts)
    exec("if True:\n" + a, globals())
    for k in range(start, len(fab.verts)):
        x, y, z = fab.verts[k]
        fab.verts[k] = (x, -1.5 + y, z)
    exec(
        "if True:\n    for y in [4.04"
        + b.replace("4.83, 3.76", "5.58, 3.76").replace("0.066, 3.42", "0.066, 4.92"),
        globals(),
    )
    part("Landing", 0.003)
    fix = (base / "fixtures.py").read_text()
    exec(
        fix.split('letters("TRANSFER')[0]
        .replace("6.328", "7.828")
        .replace("6.398", "7.898"),
        globals(),
    )
    exec(
        module_src(fix, 'letters("TRANSFER', 'part("Wayfinding"')
        .replace("6.371", "7.871")
        .replace("6.37,", "7.87,"),
        globals(),
    )
    part("Wayfinding", 0)
    # Retain right-hand bindings, give the lower left shelf to the prints.
    repairs = module_src(fix, "# Bearings", "# Door tensioner")
    repairs = (
        repairs[: repairs.index("for x in (-0.97")]
        + repairs[repairs.index("# keyed") :]
    )
    repairs = repairs.split("for i in [0, 1]:")[0]
    supper = module_src(src, "    plaque((-1.85, -1.03", '    part("Supper"')
    exec("if True:\n" + supper, globals())
    shift_table()
    part("Supper", 0.001)
    work, trim = repairs.split("# keyed")
    exec(work, globals())
    shift_table()
    exec("# keyed" + trim, globals())
    part("BenchRepairs", 0.00045)
    rig = (base / "garage.py").read_text()
    rollers = module_src(rig, "# Floor chocks", "screen((3.276")
    rollers = (
        rollers[: rollers.index("for j in range(3):")]
        + rollers[rollers.index("for x, y in [(2.32") :]
    )
    exec(rollers, dict(globals(), C=4.85))
    desk = module_src(src, "    # Jay's salvaged", "    screen((0.2,")
    desk = (
        desk[: desk.index("    plaque((0.194")] + desk[desk.index("    cup((-0.362") :]
    )
    exec("if True:\n" + desk, globals())
    sofa = module_src(src, "def living():", "    # Throw follows")
    exec(sofa + '    part("RailSofa",0)\nliving()\n', globals())


install()
for script in ["portal.py", "keepsakes.py", "shop.py", "prints.py", "garland.py"]:
    run(script)
(root / "Residence.json").write_text(
    json.dumps(
        dict(modules=fab.modules, replace=sorted(replace), lights=bulbs, prints=prints),
        indent=2,
    )
)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(root / "Residence.blend"), compress=True)
