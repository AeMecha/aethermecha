"""Pack the final Unreal-ready maps in the editable Blender asset. Convert DirectX Y for Blender."""

from pathlib import Path
import bpy

root = Path(__file__).resolve().parent
path = root / "Starboard_Shin.blend"
bpy.ops.wm.open_mainfile(filepath=str(path))
mesh = bpy.data.objects["EX47E_ShinStarboard"]
maps = {}
for name in ("Color", "ORM", "Normal", "CurvatureWear"):
    filename = "T_Shin_" + name + ".png"
    previous = bpy.data.images.get(filename)
    if previous:
        bpy.data.images.remove(previous, do_unlink=True)
    img = bpy.data.images.load(str(root / "Textures" / filename), check_existing=False)
    img.use_fake_user = True
    img.colorspace_settings.name = "sRGB" if name == "Color" else "Non-Color"
    img.pack()
    maps[name] = img
for slot in mesh.material_slots:
    mat = slot.material
    if mat.name in ("Coolant", "Amber", "Sleeve"):
        continue
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    bs = nodes.new("ShaderNodeBsdfPrincipled")
    bs.location = (380, 100)
    output = nodes.new("ShaderNodeOutputMaterial")
    output.location = (700, 100)
    links.new(bs.outputs[0], output.inputs["Surface"])
    coords = nodes.new("ShaderNodeUVMap")
    coords.uv_map = "BakedAtlas"
    coords.location = (-900, 0)

    def texture(name, y):
        tex = nodes.new("ShaderNodeTexImage")
        tex.label = name
        tex.image = maps[name]
        tex.location = (-650, y)
        links.new(coords.outputs[0], tex.inputs[0])
        return tex

    albedo = texture("Color", 450)
    links.new(albedo.outputs["Color"], bs.inputs["Base Color"])
    orm = texture("ORM", 100)
    split = nodes.new("ShaderNodeSeparateColor")
    split.location = (-340, 150)
    links.new(orm.outputs[0], split.inputs[0])
    links.new(split.outputs[1], bs.inputs["Roughness"])
    links.new(split.outputs[2], bs.inputs["Metallic"])
    dx = texture("Normal", -300)
    sep = nodes.new("ShaderNodeSeparateColor")
    sep.location = (-360, -270)
    links.new(dx.outputs[0], sep.inputs[0])
    neg = nodes.new("ShaderNodeMath")
    neg.operation = "SUBTRACT"
    neg.inputs[0].default_value = 1.0
    neg.location = (-180, -390)
    links.new(sep.outputs[1], neg.inputs[1])
    combine = nodes.new("ShaderNodeCombineColor")
    combine.location = (0, -230)
    for i, o in enumerate([sep.outputs[0], neg.outputs[0], sep.outputs[2]]):
        links.new(o, combine.inputs[i])
    normal = nodes.new("ShaderNodeNormalMap")
    normal.uv_map = "BakedAtlas"
    normal.location = (190, -130)
    links.new(combine.outputs[0], normal.inputs["Color"])
    links.new(normal.outputs[0], bs.inputs["Normal"])
    aniso = next(
        (s for s in bs.inputs if s.name.startswith("Anisotrop") and "Rotat" not in s.name), None
    )
    if aniso:
        aniso.default_value = {"Chrome": 0.48, "Fitting": 0.35, "Steel": 0.24}.get(mat.name, 0)
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        from mathutils import Vector

        s = area.spaces.active
        s.region_3d.view_distance = 2.0
        s.region_3d.view_location = (0, 0, -0.43)
        s.region_3d.view_rotation = Vector((1.6, 3, 0.7)).to_track_quat("Z", "Y")
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(path))
