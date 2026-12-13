"""Build a reversible stage derived from the loaded-step benchmark. No upstream assets are edited."""

from pathlib import Path
import sys
import unreal as u

HERE = Path(__file__).resolve().parent
sys.path.insert(
    0,
    str(HERE.parents[1] / "Environments/RefluxCity/NightTransit/Panorama/Authoring/LookDevelopment"),
)
import build_looks as b

P = "/Game/AetherMecha/Research/"
F = P + "EX47E_PhotographicBay"
OLD = P + "EX47E_LoadTransfer"
BAY = P + "MechBay"
S = b.D + "/SurfaceBenchmark/Materials"
V = u.Vector
C = u.LinearColor
M = b.M


def load(path):
    res = u.load_asset(path)
    assert res, path
    return res


b.E.make_directory(F)
assert b.LEVEL.load_level(OLD + "/L_LoadTransfer")
oldseq = load(OLD + "/LS_LoadTransfer")
world = b.EDITOR.get_editor_world()
labels = {}
for bd in oldseq.get_bindings():
    objects = oldseq.locate_bound_objects(bd, world)
    assert len(objects) == 1, bd.get_name()
    labels[str(bd.get_name())] = objects[0].get_actor_label()
if not b.E.does_asset_exist(F + "/L_ServiceLight"):
    assert u.EditorLoadingAndSavingUtils.save_map(world, F + "/L_ServiceLight")
assert b.LEVEL.load_level(F + "/L_ServiceLight")
actors = {a.get_actor_label(): a for a in b.ACTORS.get_all_level_actors()}
for a in actors.values():
    if str(a.get_folder_path()) == "Photographic set":
        b.ACTORS.destroy_actor(a)
world = b.EDITOR.get_editor_world()
seq = b.dup(OLD + "/LS_LoadTransfer", F + "/LS_ServiceLight")
# Duplication keeps every subframe transform, cut GUID and interpolation. Replace only object bindings.
for bd in seq.get_bindings():
    obj = actors[labels[str(bd.get_name())]]
    uids = seq.locate_bound_objects(bd, world)
    if list(uids) != [obj]:
        u.LevelSequenceEditorBlueprintLibrary.open_level_sequence(seq)
        u.get_editor_subsystem(u.LevelSequenceEditorSubsystem).replace_binding_with_actors([obj], bd)
    assert list(seq.locate_bound_objects(bd, world)) == [obj], str(bd.get_name())
b.save(seq)


def imp(name, options=None):
    task = u.AssetImportTask()
    task.filename = str(HERE / name)
    task.destination_path = F
    task.automated = True
    task.replace_existing = True
    task.save = True
    if options:
        task.options = options
    b.TOOLS.import_asset_tasks([task])
    return load(F + "/" + Path(name).stem)


u.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX 0")
opt = u.FbxImportUI()
opt.automated_import_should_detect_type = False
opt.mesh_type_to_import = u.FBXImportType.FBXIT_STATIC_MESH
opt.import_materials = False
opt.import_textures = False
opt.import_as_skeletal = False
opt.static_mesh_import_data.generate_lightmap_u_vs = False
opt.static_mesh_import_data.combine_meshes = True
opt.static_mesh_import_data.normal_import_method = u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
mesh = imp("SM_ServiceManifold.fbx", opt)
mask = imp("T_ServiceFloorHistory.png")
mask.srgb = False
mask.compression_settings = u.TextureCompressionSettings.TC_MASKS
mask.address_x = u.TextureAddress.TA_CLAMP
mask.address_y = u.TextureAddress.TA_CLAMP
b.save(mask)
bay = actors["Ribbed service pit"].static_mesh_component
old = load(BAY + "/MI_OiledConcrete")
inter = old.parent
base = inter.parent
m = b.dup(base.get_path_name().split(".")[0], F + "/M_ServiceSlab")
# Fresh expressions from the old master; preserve parameters and outside-floor shading.
if not b.E.does_asset_exist(F + "/MI_FloorHistory"):
    wp = b.expr(m, u.MaterialExpressionWorldPosition, -1600, 1250)
    nrm = b.expr(m, u.MaterialExpressionVertexNormalWS, -1600, 1480)
    coord = b.custom(
        m,
        "return (P.xy+float2(400,320))/800.;",
        u.CustomMaterialOutputType.CMOT_FLOAT2,
        -1350,
        1180,
        P=wp,
    )
    gate = b.custom(
        m,
        "return (1-smoothstep(1.,8.,abs(P.z)))*smoothstep(.84,.99,N.z)*smoothstep(0.,.025,min(min(U.x,U.y),min(1-U.x,1-U.y)));",
        b.SCALAR,
        -810,
        1200,
        P=wp,
        N=nrm,
        U=coord,
    )
    hist = b.expr(
        m,
        u.MaterialExpressionTextureSample,
        -1080,
        1000,
        texture=mask,
        sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS,
    )
    assert M.connect_material_expressions(coord, "", hist, "UVs")
    for prop, code, y, typ in [
        (
            b.PROP.MP_BASE_COLOR,
            "float v=dot(Old.rgb,float3(.22,.65,.13));float mott=clamp(v/.039,.5,1.6); float3 slab=Old.rgb*(1.42-.97*H.r)+H.g*.035;float3 stripe=float3(.237,.136,.050)*lerp(.78,1.09,mott);return lerp(Old.rgb,lerp(slab,stripe,H.b*.89),G);",
            1370,
            b.RGB,
        ),
        (
            b.PROP.MP_ROUGHNESS,
            "return lerp(Old,clamp(Old+.10-.57*H.r-.18*H.g-.13*H.b,.19,.93),G);",
            1510,
            b.SCALAR,
        ),
        (
            b.PROP.MP_NORMAL,
            "return normalize(float3(Old.xy*(1+G*(.54-.82*H.r)),Old.z));",
            1650,
            b.RGB,
        ),
    ]:
        orig = M.get_material_property_input_node(m, prop)
        assert orig
        node = b.custom(m, code, typ, 350, y, Old=orig, H=hist, G=gate)
        assert M.connect_material_property(node, "", prop)
    M.recompile_material(m)
    b.save(m)
mi1 = b.dup(inter.get_path_name().split(".")[0], F + "/MI_BaseSlab")
M.set_material_instance_parent(mi1, m)
M.update_material_instance(mi1)
b.save(mi1)
floor = b.dup(old.get_path_name().split(".")[0], F + "/MI_FloorHistory")
M.set_material_instance_parent(floor, mi1)
M.update_material_instance(floor)
b.save(floor)
for i, s in enumerate(bay.get_material_slot_names()):
    if str(s) in ["Patch", "Slab"]:
        bay.set_material(i, floor)


def flat(name, base_color, rough, emission=None):
    m = b.asset(F, name, u.Material, u.MaterialFactoryNew)
    M.delete_all_material_expressions(m)
    t = b.expr(m, u.MaterialExpressionConstant3Vector, -300, 0, constant=C(*base_color, 1))
    M.connect_material_property(t, "", b.PROP.MP_BASE_COLOR)
    v = b.expr(m, u.MaterialExpressionConstant, -300, 160, r=rough)
    M.connect_material_property(v, "", b.PROP.MP_ROUGHNESS)
    if emission:
        t = b.expr(m, u.MaterialExpressionConstant3Vector, -300, 320, constant=C(*emission, 1))
        M.connect_material_property(t, "", b.PROP.MP_EMISSIVE_COLOR)
    M.recompile_material(m)
    b.save(m)
    return m


lampglass = flat("M_ServiceDiffuser", (0.45, 0.46, 0.43), 0.38, (15, 24, 30))
gauge = flat("M_DialEnamel", (0.46, 0.405, 0.29), 0.49)


def mark(a):
    a.set_folder_path("Photographic set")
    return a


a = mark(b.ACTORS.spawn_actor_from_class(u.StaticMeshActor, V(0, 0, 0)))
a.set_actor_label("Pressure bank, work light and pit feeder")
c = a.static_mesh_component
c.set_static_mesh(mesh)
mats = {
    "Housing": load(S + "/MI_DarkPlate"),
    "Galvanized": load(S + "/MI_BrushedMetal"),
    "Copper": load(S + "/MI_Oxidized"),
    "Rubber": load(S + "/MI_Gasket"),
    "Ochre": load(P + "EX47E_ServiceCasting/MI_WitnessLacquer"),
    "Ink": load(S + "/MI_Gasket"),
    "Ceramic": gauge,
    "Gauge": gauge,
    "Luminous": lampglass,
}
for i, s in enumerate(c.get_material_slot_names()):
    c.set_material(i, mats[str(s)])
for label, power in [
    ("Overhead service softbox", 3400),
    ("Hot rear gantry", 7600),
    ("Inspection glass strip", 610),
    ("Floor return", 370),
    ("Light through hoist grating", 5400),
]:
    actors[label].light_component.set_intensity(power)


def rect(name, p, t, rgb, lm, w, h, rad, air):
    c = b.lamp(name, p, t, rgb, lm, w, h, rad, air)
    mark(c.get_owner())
    return c


rect(
    "Pressure bank fluorescent spill",
    (33, 410, 100),
    (25, 403, 45),
    (0.59, 0.80, 0.90),
    240,
    72,
    4,
    213,
    0.37,
)
rect(
    "Inspection door sidelight",
    (255, 112, 184),
    (83, -43, 62),
    (0.60, 0.76, 1),
    4600,
    29,
    97,
    570,
    0.91,
)
rect("Amber work return", (-105, 116, 63), (84, -54, 54), (1, 0.44, 0.19), 1580, 19, 28, 365, 0.55)
rect(
    "Gantry spill across wet concrete",
    (200, 309, 82),
    (150, -108, 0),
    (0.72, 0.82, 0.91),
    880,
    22,
    10,
    610,
    1.1,
)
p = V(133, 345, 226)
target = V(138, -85, 3)
a = mark(
    b.ACTORS.spawn_actor_from_class(u.SpotLight, p, u.MathLibrary.find_look_at_rotation(p, target))
)
a.set_actor_label("Caged service light through ladder")
sc = a.light_component
sc.set_mobility(u.ComponentMobility.MOVABLE)
sc.set_intensity(6200)
sc.set_light_color(C(0.65, 0.81, 1, 1))
sc.set_editor_property("attenuation_radius", 680)
sc.set_editor_property("inner_cone_angle", 12)
sc.set_editor_property("outer_cone_angle", 25)
sc.set_volumetric_scattering_intensity(1.45)
fog = actors["Cool suspended dust"].get_component_by_class(u.ExponentialHeightFogComponent)
fog.set_editor_property("fog_density", 0.021)
fog.set_editor_property("volumetric_fog_extinction_scale", 1.15)
fog.set_editor_property("volumetric_fog_scattering_distribution", 0.36)
cc = actors["Slab level / loaded step"].get_cine_camera_component()
cc.current_aperture = 5.6
cc.focus_settings = u.CameraFocusSettings(
    focus_method=u.CameraFocusMethod.MANUAL, manual_focus_distance=272
)
assert b.LEVEL.save_current_level()
for name in ["Still", "DepthStill", "Motion", "DepthMotion"]:
    single = "Still" in name
    depth = "Depth" in name
    cfg = b.dup(BAY + "/MRQ_Depth" if depth else OLD + "/MRQ_Path", F + "/MRQ_" + name)
    out = cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
    out.output_resolution = u.IntPoint(1920, 1080) if single else u.IntPoint(1280, 720)
    out.output_directory = u.DirectoryPath(
        "{project_dir}/Saved/MovieRenders/EX47E_PhotographicBay/" + name
    )
    out.use_custom_playback_range = True
    out.custom_start_frame, out.custom_end_frame = (94, 95) if single else (0, 132)
    out.file_name_format = "{frame_number}"
    aa = cfg.find_setting_by_class(u.MoviePipelineAntiAliasingSetting)
    aa.spatial_sample_count = 1 if depth else (32 if single else 24)
    aa.temporal_sample_count = 1 if depth else 4
    aa.engine_warm_up_count = 12
    aa.render_warm_up_count = 1
    b.save(cfg)
print("PHOTO_READY", len(labels))
