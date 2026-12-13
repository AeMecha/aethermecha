"""Create D and a separate macro stage. Compare non-shin world state before each MRQ sequence."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scene_tools import *


def import_asset(path, options=None):
    t = u.AssetImportTask()
    t.filename = str(path)
    t.destination_path = F
    t.automated = True
    t.replace_existing = True
    t.save = True
    if options:
        t.options = options
    b.TOOLS.import_asset_tasks([t])
    obj = E.load_asset(F + "/" + path.stem)
    assert obj, path
    return obj


u.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX 0")
opt = u.FbxImportUI()
opt.automated_import_should_detect_type = False
opt.mesh_type_to_import = u.FBXImportType.FBXIT_STATIC_MESH
opt.import_materials = False
opt.import_textures = False
opt.import_as_skeletal = False
oi = opt.static_mesh_import_data
oi.generate_lightmap_u_vs = False
oi.combine_meshes = True
oi.normal_import_method = u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
mesh = import_asset(ROOT / "SM_EX47E_ServiceCasting.fbx", opt)
assert u.get_editor_subsystem(u.StaticMeshEditorSubsystem).get_num_uv_channels(mesh, 0) == 2
source = E.load_asset("/Game/AetherMecha/Research/EX47E_Shin/SM_EX47E_ShinService")
p, q = source.get_bounding_box(), mesh.get_bounding_box()
extent_delta = max(
    abs(a - z)
    for v, w in [(p.min, q.min), (p.max, q.max)]
    for a, z in zip(v.to_tuple(), w.to_tuple())
)
assert extent_delta < 0.1, (p, q)
textures = {}
for path in sorted((ROOT / "Textures").glob("T_*.png")):
    tex = import_asset(path)
    kind = path.stem.split("_")[-1]
    tex.set_editor_property("srgb", kind == "Color")
    tex.set_editor_property(
        "compression_settings",
        u.TextureCompressionSettings.TC_NORMALMAP
        if kind == "Normal"
        else (
            u.TextureCompressionSettings.TC_DEFAULT
            if kind == "Color"
            else u.TextureCompressionSettings.TC_MASKS
        ),
    )
    tex.set_editor_property("never_stream", True)
    if kind == "Normal":
        tex.set_editor_property("flip_green_channel", False)
    b.save(tex)
    textures[path.stem] = tex


def configure(slot, origin, atlas=None, params=None):
    mi = b.dup(PREV + "/MI_" + origin, F + "/MI_" + slot)
    if atlas:
        for ch in ("Color", "Normal", "ORM", "CurvatureWear"):
            M.set_material_instance_texture_parameter_value(
                mi, "Unique " + ch, textures["T_" + atlas + "_" + ch]
            )
    else:
        M.set_material_instance_texture_parameter_value(
            mi, "Unique Normal", E.load_asset("/Engine/EngineMaterials/DefaultNormal")
        )
    for k, val in (params or {}).items():
        if isinstance(val, tuple):
            M.set_material_instance_vector_parameter_value(mi, k, u.LinearColor(*val, 1))
        else:
            M.set_material_instance_scalar_parameter_value(mi, k, val)
    M.update_material_instance(mi)
    b.save(mi)
    return mi


def linear_color(vals):
    return tuple(((x / 255 + 0.055) / 1.055) ** 2.4 for x in vals)


materials = {}
for n in (
    "Porcelain",
    "ServiceLid",
    "Steel",
    "Chrome",
    "Fitting",
    "Graphite",
    "JointDark",
    "Rubber",
    "Gasket",
):
    params = {
        "Porcelain": {"Roughness / metal / relief": (0.32, 0, 0.75)},
        "ServiceLid": {"Roughness / metal / relief": (0.34, 0, 0.68)},
    }.get(n, {})
    materials[n] = configure(n, "C_" + n, "Served", params)
materials["CrownEnamel"] = configure(
    "CrownEnamel",
    "C_Porcelain",
    "Cap",
    {"Roughness / metal / relief": (0.295, 0, 0.84), "Tile width cm": 17},
)
for slot, base, r, m, g, c in [
    ("CoolerAlloy", "Steel", 0.36, 0.91, 0.27, (140, 148, 146)),
    ("MachinedSeat", "Fitting", 0.25, 0.96, 0.41, (165, 174, 171)),
    ("CompressedSeal", "Gasket", 0.63, 0, 0.32, (35, 35, 32)),
    ("OxideBolt", "Steel", 0.35, 0.77, 0.34, (80, 86, 88)),
]:
    materials[slot] = configure(
        slot,
        "B_" + base,
        None,
        {"Roughness / metal / relief": (r, m, g), "Finish reflectance": linear_color(c)},
    )
materials["WitnessLacquer"] = configure(
    "WitnessLacquer",
    "B_Porcelain",
    None,
    {
        "Finish reflectance": linear_color((164, 99, 43)),
        "Roughness / metal / relief": (0.46, 0, 0.35),
    },
)
# Keep the moving fluid inside its existing translucent jacket. Slightly broaden only the outer specular lobe.
jacket = b.dup(PREV + "/M_ReinforcedSleeve", F + "/M_ServicedHose")
rough = M.get_material_property_input_node(jacket, b.PROP.MP_ROUGHNESS)
rough.set_editor_property("code", "return clamp(.385+.22*(Surf.r-.5)+B.x*.10+B.y*.07,.25,.62);")
M.recompile_material(jacket)
b.save(jacket)
mi = b.asset(F, "MI_ReturnSleeve", u.MaterialInstanceConstant, u.MaterialInstanceConstantFactoryNew)
M.set_material_instance_parent(mi, jacket)
M.update_material_instance(mi)
b.save(mi)
materials["Sleeve"] = mi
checks = {}
for view in ("Bay", "Neutral", "Grazing", "Macro"):
    src = "Bay" if view == "Macro" else view
    leg, cam = clone_level(src, view)
    assert b.LEVEL.load_level(PREV + "/L_C_" + src)
    control = matched_state()
    control_leg = next(
        a.static_mesh_component
        for a in b.ACTORS.get_all_level_actors()
        if a.get_actor_label() == "Lantern loader | ShinStarboard"
    )
    inherited = {
        str(s): control_leg.get_material(i)
        for i, s in enumerate(control_leg.get_material_slot_names())
    }
    assert b.LEVEL.load_level(F + "/L_" + view)
    actors = b.ACTORS.get_all_level_actors()
    leg = next(
        a.static_mesh_component
        for a in actors
        if a.get_actor_label() == "Lantern loader | ShinStarboard"
    )
    cam = next(
        a
        for a in actors
        if a.get_actor_label()
        == ("Raking reflection inspection" if src == "Grazing" else "Shin / close product camera")
    )
    leg.set_editor_property("override_materials", [])
    leg.set_static_mesh(mesh)
    for i, key in enumerate(leg.get_material_slot_names()):
        name = str(key)
        mat = materials.get(name, inherited.get(name))
        assert mat, (name, leg.get_material_slot_names())
        leg.set_material(i, mat)
    # Asset editor and any future placements use the same materials.
    if view == "Bay":
        slots = mesh.get_editor_property("static_materials")
        for i, slot in enumerate(slots):
            slot.material_interface = leg.get_material(i)
        mesh.set_editor_property("static_materials", slots)
        b.save(mesh)
    if view == "Macro":
        target = leg.get_world_transform().transform_location(V(0, -22, -16))
        pos = target + V(68, -125, 24)
        cam.set_actor_location(pos, False, False)
        cam.set_actor_rotation(u.MathLibrary.find_look_at_rotation(pos, target), False)
        cc = cam.get_cine_camera_component()
        cc.current_focal_length = 54
        cc.current_aperture = 8
        focus = cc.focus_settings
        focus.manual_focus_distance = (target - pos).length()
        cc.focus_settings = focus
        # Negative fill on the camera side of the independent macro stage opens one
        # legible band of reflection across the cover instead of a light on every face.
        macro_levels = {
            "Floor return": 120,
            "Overhead service softbox": 6800,
            "Hot rear gantry": 10400,
            "Inspection glass strip": 510,
            "Light through hoist grating": 6600,
        }
        for actor in actors:
            if actor.get_actor_label() in macro_levels:
                actor.light_component.set_intensity(macro_levels[actor.get_actor_label()])
        for name, offset, tint, intensity, width, height in [
            ("Toolroom / reflected vertical strip", V(-94, -26, 33), (0.72, 0.86, 1), 270, 16, 100),
            ("Toolroom / warm grazing return", V(114, 2, 30), (1, 0.64, 0.41), 245, 11, 72),
        ]:
            pos = target + offset
            light = next(
                (a for a in actors if a.get_actor_label() == name), None
            ) or b.ACTORS.spawn_actor_from_class(u.RectLight, pos)
            light.set_actor_label(name)
            light.set_actor_rotation(u.MathLibrary.find_look_at_rotation(pos, target), False)
            c = light.light_component
            c.set_mobility(u.ComponentMobility.MOVABLE)
            c.set_light_color(u.LinearColor(*tint, 1))
            c.set_intensity(intensity)
            c.set_editor_property("source_width", width)
            c.set_editor_property("source_height", height)
            c.set_editor_property("attenuation_radius", 300)
    else:
        actual = matched_state()
        assert control == actual, (src, control, actual)
        checks[view] = dict(control=control, service=actual)
    bind(src, view, cam)
# One final isolate tests the ORM alone with color constant and wear disabled.
leg, cam = clone_level("Grazing", "ORMOnly")
for i, key in enumerate(map(str, leg.get_material_slot_names())):
    if not E.does_asset_exist(F + "/Diagnostics/MI_MasksOnly_" + key):
        continue
    mi = b.dup(F + "/Diagnostics/MI_MasksOnly_" + key, F + "/Diagnostics/MI_ORMOnly_" + key)
    M.set_material_instance_texture_parameter_value(
        mi, "Unique CurvatureWear", E.load_asset(F + "/Diagnostics/Control_NoWear")
    )
    M.update_material_instance(mi)
    b.save(mi)
    leg.set_material(i, mi)
bind("Grazing", "ORMOnly", cam)
(OUT / "Matched_scenes.json").write_text(
    json.dumps({"bounds_delta_cm": extent_delta, "scene_checks": checks}, indent=2)
)
print("SERVICE_CASTING_READY")
