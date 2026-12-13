"""Install and verify the two isolated research maps, their matching cameras and path tracer jobs."""

import json, sys
from pathlib import Path
import unreal as u

here = Path(__file__).resolve().parent
sys.path.insert(
    0,
    str(
        here.parents[1] / "Environments/RefluxCity/NightTransit/Panorama/Authoring/LookDevelopment"
    ),
)
import build_looks as b

F = "/Game/AetherMecha/Research/EX47E_Shin"
bay = "/Game/AetherMecha/Research/MechBay"
E = b.E
M = b.M
P = b.PROP
V = u.Vector
rgb = u.LinearColor
E.make_directory(F)


def imported(path, options=None):
    task = u.AssetImportTask()
    task.filename = str(path)
    task.destination_path = F
    task.automated = True
    task.replace_existing = True
    task.save = True
    if options:
        task.options = options
    b.TOOLS.import_asset_tasks([task])
    ob = E.load_asset(F + "/" + path.stem)
    assert ob, path
    return ob


u.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX 0")
opt = u.FbxImportUI()
opt.automated_import_should_detect_type = False
opt.mesh_type_to_import = u.FBXImportType.FBXIT_STATIC_MESH
opt.import_as_skeletal = False
opt.import_materials = False
opt.import_textures = False
oi = opt.static_mesh_import_data
oi.generate_lightmap_u_vs = False
oi.normal_import_method = u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
oi.combine_meshes = True
mesh = imported(here / "SM_EX47E_ShinService.fbx", opt)
textures = {}
for name in ("Color", "Normal", "ORM", "CurvatureWear"):
    tx = imported(here / "Textures" / ("T_Shin_" + name + ".png"))
    tx.set_editor_property("srgb", name == "Color")
    if name != "Color":
        tx.set_editor_property(
            "compression_settings",
            u.TextureCompressionSettings.TC_NORMALMAP
            if name == "Normal"
            else u.TextureCompressionSettings.TC_MASKS,
        )
    tx.set_editor_property("never_stream", True)
    if name == "Normal":
        tx.set_editor_property("flip_green_channel", False)
    b.save(tx)
    textures[name] = tx
mat = b.asset(F, "M_ShinBaked", u.Material, u.MaterialFactoryNew)
M.delete_all_material_expressions(mat)
uv = b.expr(mat, u.MaterialExpressionTextureCoordinate, -750, 80, coordinate_index=0)


def node(name, y, sampler):
    obj = b.expr(
        mat,
        u.MaterialExpressionTextureSample,
        -420,
        y,
        texture=textures[name],
        sampler_type=sampler,
    )
    assert M.connect_material_expressions(uv, "", obj, "UVs")
    return obj


base = node("Color", -250, u.MaterialSamplerType.SAMPLERTYPE_COLOR)
normal = node("Normal", 140, u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
orm = node("ORM", 500, u.MaterialSamplerType.SAMPLERTYPE_MASKS)
# Keep per-material reflectance stable across bevel islands and distant mips.
# Read authored scan variation and edge masks within each material's own physical range.
wear = node("CurvatureWear", 760, u.MaterialSamplerType.SAMPLERTYPE_MASKS)


def scalar(name, d, y):
    return b.expr(
        mat, u.MaterialExpressionScalarParameter, -380, y, parameter_name=name, default_value=d
    )


tint = b.expr(
    mat,
    u.MaterialExpressionVectorParameter,
    -400,
    -530,
    parameter_name="Reflectance",
    default_value=rgb(0.39, 0.38, 0.30, 1),
)
metal = scalar("Metallic substrate", 0.01, 990)
rough = scalar("Base roughness", 0.37, 1180)
paint = scalar("Enamel mask", 1, 1390)
base_node = b.custom(
    mat,
    "float var=clamp(dot(C.rgb,float3(.25,.60,.15))/max(.015,dot(T.rgb,float3(.25,.60,.15))),.16,1.20);float w=saturate(W.g*P);return lerp(T.rgb*(.08+.92*var)*(1.-.15*W.b),float3(.125,.14,.14),w*.83);",
    b.RGB,
    60,
    -260,
    C=base,
    T=tint,
    W=wear,
    P=paint,
)
rough_node = b.custom(
    mat,
    "return saturate(R+clamp(G.g-R,-.13,.17)+.035*W.b);",
    b.SCALAR,
    60,
    180,
    R=rough,
    G=orm,
    W=wear,
)
metal_node = b.custom(
    mat, "return lerp(M,.89,saturate(W.g*P));", b.SCALAR, 60, 440, M=metal, W=wear, P=paint
)
for n, channel, prop in (
    (base_node, "", P.MP_BASE_COLOR),
    (normal, "RGB", P.MP_NORMAL),
    (orm, "R", P.MP_AMBIENT_OCCLUSION),
    (rough_node, "", P.MP_ROUGHNESS),
    (metal_node, "", P.MP_METALLIC),
):
    assert M.connect_material_property(n, channel, prop)
grain = scalar("Machining grain", 0.0, 1590)
assert M.connect_material_property(grain, "", P.MP_ANISOTROPY)
M.recompile_material(mat)
b.save(mat)
inst = {}
finishes = {
    "Porcelain": ((168, 165, 146), 0.37, 0.01, 0.06),
    "ServiceLid": ((151, 155, 145), 0.32, 0.01, 0.08),
    "Steel": ((105, 113, 114), 0.40, 0.89, 0.24),
    "Chrome": ((188, 196, 195), 0.21, 0.97, 0.48),
    "Fitting": ((148, 147, 137), 0.29, 0.94, 0.35),
    "Graphite": ((57, 65, 68), 0.43, 0.72, 0.14),
    "Rubber": ((36, 39, 38), 0.72, 0, 0),
    "Gasket": ((29, 32, 33), 0.64, 0, 0),
    "JointDark": ((43, 45, 45), 0.58, 0.56, 0.1),
}
for name, (color, r, m, gain) in finishes.items():
    mi = b.asset(F, "MI_" + name, u.MaterialInstanceConstant, u.MaterialInstanceConstantFactoryNew)
    M.set_material_instance_parent(mi, mat)
    M.set_material_instance_vector_parameter_value(
        mi, "Reflectance", rgb(*[((x / 255 + 0.055) / 1.055) ** 2.4 for x in color], 1)
    )
    for par, val in [
        ("Machining grain", gain),
        ("Metallic substrate", m),
        ("Base roughness", r),
        ("Enamel mask", float(name in ("Porcelain", "ServiceLid"))),
    ]:
        M.set_material_instance_scalar_parameter_value(mi, par, val)
    M.update_material_instance(mi)
    b.save(mi)
    inst[name] = mi
clay = b.asset(F, "M_InspectionClay", u.Material, u.MaterialFactoryNew)
M.delete_all_material_expressions(clay)
nc = b.expr(clay, u.MaterialExpressionConstant3Vector, -200, -40, constant=rgb(0.26, 0.26, 0.26, 1))
nr = b.expr(clay, u.MaterialExpressionConstant, -200, 160, r=0.49)
assert M.connect_material_property(nc, "", P.MP_BASE_COLOR) and M.connect_material_property(
    nr, "", P.MP_ROUGHNESS
)
M.recompile_material(clay)
b.save(clay)
orig = E.load_asset(
    "/Game/AetherMecha/Environments/RefluxCity/OpeningDream/EX47E_Industrial/Modules/SM_EX47E_ShinStarboard"
)
old_box = orig.get_bounding_box()
new_box = mesh.get_bounding_box()
assert (
    max(
        abs(x - y)
        for a, c in ((old_box.min, new_box.min), (old_box.max, new_box.max))
        for x, y in zip(a.to_tuple(), c.to_tuple())
    )
    < 0.10
), (old_box, new_box)
static = u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
assert static.get_num_uv_channels(mesh, 0) == 2
old_opt = (
    "/Game/AetherMecha/Environments/RefluxCity/OpeningDream/EX47E_Industrial/Materials/M_EX47E_"
)
slots = mesh.get_editor_property("static_materials")
assigned = []
for index, slot in enumerate(slots):
    name = str(slot.material_slot_name)
    if name in ("Sleeve", "Coolant", "Amber"):
        m = E.load_asset(old_opt + name)
    else:
        m = inst.get(name, mat)
    assert m, name
    mesh.set_material(index, m)
    assigned.append(m)
    assert mesh.get_material(index) == m
b.save(mesh)


def sequence(name, camera):
    seq = b.asset(F, "LS_" + name, u.LevelSequence, u.LevelSequenceFactoryNew)
    for tr in seq.get_tracks():
        seq.remove_track(tr)
    for bd in seq.get_bindings():
        bd.remove()
    seq.set_display_rate(u.FrameRate(24, 1))
    seq.set_playback_start(-48)
    seq.set_playback_end(5)
    bind = seq.add_possessable(camera)
    cut = seq.add_track(u.MovieSceneCameraCutTrack).add_section()
    cut.set_range(-48, 5)
    cut.set_camera_binding_id(seq.get_binding_id(bind))
    b.save(seq)


def mrq(name):
    cfg = b.dup(bay + "/MRQ_C", F + "/MRQ_" + name)
    output = cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
    output.output_directory = u.DirectoryPath("{project_dir}/Saved/MovieRenders/EX47E_Shin/" + name)
    b.save(cfg)


def configure_camera(camera, source, point, target, focus=55.0):
    camera.set_actor_location(point, False, False)
    camera.set_actor_rotation(u.MathLibrary.find_look_at_rotation(point, target), False)
    cc = camera.get_cine_camera_component()
    prior = source.get_cine_camera_component()
    cc.filmback = prior.filmback
    cc.post_process_settings = prior.post_process_settings
    cc.current_focal_length = focus
    cc.current_aperture = 8
    cc.post_process_blend_weight = 1.0
    fs = cc.focus_settings
    fs.manual_focus_distance = (point - target).length()
    cc.focus_settings = fs


def fingerprint():
    vals = []
    for a in b.ACTORS.get_all_level_actors():
        if isinstance(a, (u.Light, u.ExponentialHeightFog)):
            comp = a.light_component if isinstance(a, u.Light) else None
            vals.append(
                (
                    a.get_actor_label(),
                    [round(v, 4) for v in a.get_actor_location().to_tuple()],
                    [round(v, 4) for v in a.get_actor_rotation().to_tuple()],
                    comp.intensity if comp else "fog",
                    tuple(getattr(comp.light_color, k) for k in ("r", "g", "b", "a"))
                    if comp
                    else "fog",
                )
            )
    return sorted(vals)


comparison = {}
for version in ("Original", "Refined"):
    assert b.LEVEL.load_level(bay + "/L_ServiceBay")
    world = b.EDITOR.get_editor_world()
    target_map = F + "/L_" + version
    if not E.does_asset_exist(target_map):
        assert u.EditorLoadingAndSavingUtils.save_map(world, target_map)
    assert b.LEVEL.load_level(target_map)
    actors = b.ACTORS.get_all_level_actors()
    leg = next(a for a in actors if a.get_actor_label() == "Lantern loader | ShinStarboard")
    wide = next(
        a
        for a in actors
        if isinstance(a, u.CineCameraActor) and a.get_actor_label() != "Shin / close product camera"
    )
    if version == "Refined":
        c = leg.static_mesh_component
        c.set_editor_property("override_materials", [])
        c.set_static_mesh(mesh)
        for index, material in enumerate(assigned):
            c.set_material(index, material)
    beauty_materials = [
        leg.static_mesh_component.get_material(j)
        for j in range(leg.static_mesh_component.get_num_materials())
    ]
    pos = V(165, -289, 100)
    target = V(76, -43, 79)
    cam = next(
        (a for a in actors if a.get_actor_label() == "Shin / close product camera"), None
    ) or b.ACTORS.spawn_actor_from_class(u.CineCameraActor, pos)
    cam.set_actor_label("Shin / close product camera")
    configure_camera(cam, wide, pos, target, 43)
    sequence(version + "Detail", cam)
    sequence(version + "Wide", wide)
    for name in ("Detail", "Wide"):
        mrq(version + name)
    assert b.LEVEL.save_current_level()
    comparison[version] = fingerprint()
    # A second isolated copy serves the white-light inspection. Nothing in the cinematic bay is relit.
    target_map = F + "/L_" + version + "Neutral"
    if not E.does_asset_exist(target_map):
        assert u.EditorLoadingAndSavingUtils.save_map(b.EDITOR.get_editor_world(), target_map)
    assert b.LEVEL.load_level(target_map)
    for a in b.ACTORS.get_all_level_actors():
        if isinstance(a, u.StaticMeshActor):
            if a.get_actor_label() == "Lantern loader | ShinStarboard":
                for j in range(a.static_mesh_component.get_num_materials()):
                    a.static_mesh_component.set_material(j, clay)
            else:
                b.ACTORS.destroy_actor(a)
        elif isinstance(a, u.Light):
            lc = a.light_component
            lc.set_light_color(rgb(1, 1, 1, 1))
        elif isinstance(a, u.ExponentialHeightFog):
            b.ACTORS.destroy_actor(a)
    cameras = [a for a in b.ACTORS.get_all_level_actors() if isinstance(a, u.CineCameraActor)]
    cam = next(a for a in cameras if a.get_actor_label() == "Shin / close product camera")
    configure_camera(cam, cam, V(199, -380, 114), V(76, -37, 77), 38)
    # Optical neutral backdrop, identical in both inspection maps.
    card = b.ACTORS.spawn_actor_from_class(u.StaticMeshActor, V(72, 185, 83))
    card.set_actor_label("Neutral inspection backing")
    card.static_mesh_component.set_static_mesh(E.load_asset("/Engine/BasicShapes/Cube"))
    card.set_actor_scale3d(V(8, 0.02, 7))
    card.static_mesh_component.set_material(0, clay)
    sequence(version + "Neutral", cam)
    mrq(version + "Neutral")
    assert b.LEVEL.save_current_level()
    finish_map = F + "/L_" + version + "Finish"
    assert u.EditorLoadingAndSavingUtils.save_map(b.EDITOR.get_editor_world(), finish_map)
    assert b.LEVEL.load_level(finish_map)
    finish_actors = b.ACTORS.get_all_level_actors()
    finish_leg = next(
        a.static_mesh_component
        for a in finish_actors
        if a.get_actor_label() == "Lantern loader | ShinStarboard"
    )
    for j, finish in enumerate(beauty_materials):
        finish_leg.set_material(j, finish)
    finish_camera = next(
        a for a in finish_actors if a.get_actor_label() == "Shin / close product camera"
    )
    sequence(version + "Finish", finish_camera)
    mrq(version + "Finish")
    assert b.LEVEL.save_current_level()
assert comparison["Original"] == comparison["Refined"]
print(
    "SHIN_IMPORT_VALIDATED",
    old_box,
    new_box,
    [str(s.material_slot_name) for s in slots],
    len(comparison["Original"]),
)
