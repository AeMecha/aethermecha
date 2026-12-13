"""Isolate baked color from other channels on C's original mesh under the grazing rig."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scene_tools import *


def flat_material(name, rgb, srgb):
    from_path = ROOT / "Textures" / (name + ".png")
    task = u.AssetImportTask()
    task.filename = str(from_path)
    task.destination_path = F + "/Diagnostics"
    task.automated = True
    task.save = True
    b.TOOLS.import_asset_tasks([task])
    tex = E.load_asset(F + "/Diagnostics/" + name)
    tex.set_editor_property("srgb", srgb)
    if not srgb:
        tex.set_editor_property("compression_settings", u.TextureCompressionSettings.TC_MASKS)
    b.save(tex)
    return tex


matnames = (
    "Porcelain",
    "ServiceLid",
    "Steel",
    "Fitting",
    "Chrome",
    "Graphite",
    "Gasket",
    "Rubber",
    "JointDark",
)
flat = {n: flat_material("Control_" + n, None, True) for n in matnames}
zero = flat_material("Control_NoWear", None, False)
for name in ("ColorOnly", "MasksOnly"):
    leg, cam = clone_level("Grazing", name)
    for i, slot in enumerate(map(str, leg.get_material_slot_names())):
        if slot not in flat:
            continue
        mi = b.dup(PREV + "/MI_C_" + slot, F + "/Diagnostics/MI_" + name + "_" + slot)
        if name == "MasksOnly":
            M.set_material_instance_texture_parameter_value(mi, "Unique Color", flat[slot])
        else:
            M.set_material_instance_texture_parameter_value(mi, "Unique CurvatureWear", zero)
            M.set_material_instance_texture_parameter_value(
                mi, "Unique ORM", flat_material("Control_ORM_" + slot, None, False)
            )
        M.update_material_instance(mi)
        b.save(mi)
        leg.set_material(i, mi)
    bind("Grazing", name, cam)
print("CASTING_DIAGNOSTICS_READY")
