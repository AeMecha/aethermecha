"""Pack the serviced atlas and preview materials in the editable Blender assembly. Unreal owns the final layered look."""

import bpy
from pathlib import Path

root = Path(__file__).resolve().parent
file = root / "EX47E_ServiceCasting.blend"
bpy.ops.wm.open_mainfile(filepath=str(file))
for kind in ("Color", "ORM", "Normal", "CurvatureWear"):
    old = bpy.data.images.get("T_Shin_" + kind + ".png")
    assert old, kind
    old.filepath = str(root / "Textures" / ("T_Served_" + kind + ".png"))
    if old.packed_file:
        old.unpack(method="REMOVE")
    old.reload()
    old.name = "T_Served_" + kind + ".png"
    old.colorspace_settings.name = "sRGB" if kind == "Color" else "Non-Color"
    old.pack()
cap = bpy.data.materials["CrownEnamel"]
nodes = cap.node_tree.nodes
links = cap.node_tree.links
shader = nodes.get("Principled BSDF")
shader.inputs["Coat Weight"].default_value = 0.62
shader.inputs["Coat Roughness"].default_value = 0.24
for n in ("ORM", "Normal"):
    tx = nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(str(root / "Textures" / ("T_Cap_" + n + ".png")))
    tx.image.colorspace_settings.name = "Non-Color"
    tx.image.pack()
    if n == "ORM":
        sep = nodes.new("ShaderNodeSeparateColor")
        links.new(tx.outputs[0], sep.inputs[0])
        links.new(sep.outputs[1], shader.inputs["Roughness"])
        links.new(sep.outputs[2], shader.inputs["Metallic"])
    else:
        inv = nodes.new("ShaderNodeVectorMath")
        inv.operation = "MULTIPLY_ADD"
        inv.inputs[1].default_value = (1, -1, 1)
        inv.inputs[2].default_value = (0, 1, 0)
        links.new(tx.outputs[0], inv.inputs[0])
        normal = nodes.new("ShaderNodeNormalMap")
        links.new(inv.outputs[0], normal.inputs["Color"])
        links.new(normal.outputs[0], shader.inputs["Normal"])
for name, r, m in [
    ("MachinedSeat", 0.25, 0.96),
    ("CoolerAlloy", 0.36, 0.91),
    ("CompressedSeal", 0.63, 0),
    ("OxideBolt", 0.35, 0.77),
    ("WitnessLacquer", 0.46, 0),
]:
    mat = bpy.data.materials[name]
    mat.use_nodes = True
    bs = mat.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = mat.diffuse_color
    bs.inputs["Roughness"].default_value = r
    bs.inputs["Metallic"].default_value = m
bpy.context.preferences.filepaths.save_version = 0
# Leave the complete assembly selected for a new export.
bpy.ops.wm.save_as_mainfile(filepath=str(file))
print("SERVICE_ATLAS_PACKED")
