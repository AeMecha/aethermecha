"""Non-destructive bar pickup. Reuse the Azure Cloud edit and the original samples."""

import gzip, json
from pathlib import Path
import unreal as u

here = Path(__file__).resolve().parent
ROOT = "/Game/AetherMecha/Cinematics/RefluxCity/"
OLD = ROOT + "SensualPrime"
BAR = ROOT + "RyderBar"
HOME = ROOT + "OffTheClock"
G = BAR + "/AfterHours/"
L = u.get_editor_subsystem(u.LevelEditorSubsystem)
A = u.get_editor_subsystem(u.EditorActorSubsystem)
W = u.get_editor_subsystem(u.UnrealEditorSubsystem)
E = u.EditorAssetLibrary
M = u.MaterialEditingLibrary
P = u.MaterialProperty
V = u.Vector


def load(path):
    obj = E.load_asset(path)
    assert obj, path
    return obj


def save(obj):
    assert obj.get_path_name().startswith(G)
    assert E.save_loaded_asset(obj, False)


def dup(source, name):
    if E.does_asset_exist(G + name):
        return load(G + name)
    o = E.duplicate_asset(source, G + name)
    assert o, name
    return o


def pickup(mesh):
    # Same reference transforms, different Skeleton assets. Keep the bar key times,
    # per-axis scale and absolute local bone transforms, including the 340 end key.
    name = "A_Ryder_Rail"
    if E.does_asset_exist(G + name):
        return load(G + name)
    fac = u.AnimSequenceFactory()
    fac.target_skeleton = mesh.skeleton
    a = u.AssetToolsHelpers.get_asset_tools().create_asset(
        name, G.rstrip("/"), u.AnimSequence, fac
    )
    d = json.loads(gzip.decompress((here.parent / "Source/Ryder.json.gz").read_bytes()))
    assert d["N"] == 341 and len(d["tracks"]) == 91
    ctrl = a.controller
    ctrl.open_bracket("Azure Cloud performance transfer", False)
    try:
        ctrl.set_frame_rate(u.FrameRate(120, 1), False)
        ctrl.set_number_of_frames(u.FrameNumber(120), False)
        ctrl.set_frame_rate(u.FrameRate(24, 1), False)
        ctrl.set_number_of_frames(u.FrameNumber(340), False)
        for name, keys in d["tracks"].items():
            ctrl.add_bone_curve(name, False)
            assert ctrl.set_bone_track_keys(
                name,
                [V(*r[:3]) for r in keys],
                [u.Quat(*r[3:7]) for r in keys],
                [V(*r[7:]) for r in keys],
                False,
            ), name
        for suffix, (ts, vs) in d["face"].items():
            key = next(
                n for n in mesh.get_all_morph_target_names() if str(n).endswith(suffix)
            )
            ident = u.AnimationCurveIdentifier()
            ident.set_curve_identifier(key, u.RawCurveTrackTypes.RCT_FLOAT)
            assert ctrl.add_curve(ident, 4, False)
            ctrl.set_curve_keys(
                ident,
                [
                    u.RichCurveKey(
                        time=t, value=v, interp_mode=u.RichCurveInterpMode.RCIM_LINEAR
                    )
                    for t, v in zip(ts, vs)
                ],
                False,
            )
    finally:
        ctrl.close_bracket(False)
    save(a)
    return a


def bind(seq):
    old = u.SoftObjectPath(OLD + "/L_TheRuby_SensualPrime.L_TheRuby_SensualPrime")
    new = u.SoftObjectPath(G + "L_Rail.L_Rail")
    u.AssetToolsHelpers.get_asset_tools().rename_referencing_soft_object_paths(
        [seq.get_outer()], {old: new}
    )
    missing = [
        str(k.get_display_name())
        for k in seq.get_bindings()
        if not seq.locate_bound_objects(k, world)
    ]
    print("BINDINGS", seq.get_name(), len(missing), missing[:10])
    assert not missing


def scene():
    if not E.does_asset_exist(G + "L_Rail"):
        assert L.load_level(OLD + "/L_TheRuby_SensualPrime")
        assert u.EditorLoadingAndSavingUtils.save_map(
            W.get_editor_world(), G + "L_Rail"
        )
    assert L.load_level(G + "L_Rail")
    assert W.get_editor_world().get_path_name().split(".")[0] == G + "L_Rail"
    return W.get_editor_world()


world = scene()
seq = dup(BAR + "/Edit/LS_Ryder_AzureCloud", "LS_Rail_Action")
parent = dup(OLD + "/Edit/LS_SensualPrime", "LS_Rail")
bind(seq)
bind(parent)
for t in parent.find_tracks_by_type(u.MovieSceneSubTrack):
    for s in t.get_sections():
        if s.get_start_frame() == 2112:
            s.set_sequence(seq)
            s.set_range(2112, 2452)
# MRQ expands infinite-range sections into the warm-up. The end-of-concert
# visibility strips must never evaluate at the bar. Only mute on the local copy.
count = 0
for bind_proxy in parent.get_bindings():
    for vis in bind_proxy.find_tracks_by_type(u.MovieSceneVisibilityTrack):
        for sec in vis.get_sections():
            if sec.get_start_frame() >= 2452:
                sec.set_is_active(False)
                count += 1
print("RAIL_MUTED", count)
parent.set_playback_start(2112)
parent.set_playback_end(2452)
parent.set_view_range_start(88.0)
parent.set_view_range_end(2452 / 24)
actors = {a.get_actor_label(): a for a in A.get_all_level_actors()}


def role(n):
    return actors["Azure Cloud | " + n]


def binding(ob):
    return next(
        k for k in seq.get_bindings() if ob in seq.locate_bound_objects(k, world)
    )


for ob in actors.values():
    if isinstance(ob, u.LevelSequenceActor):
        print("LEVEL PLAYER", ob.get_actor_label(), ob.get_sequence())
        if "Sensual Prime master" in ob.get_actor_label():
            ob.set_sequence(parent)
        elif "soundtrack" in ob.get_actor_label():
            ob.set_sequence(load(ROOT + "TheRuby/LS_TheRuby_SoundAndLight"))
        elif "Jay repairs" in ob.get_actor_label():
            ob.set_sequence(load(ROOT + "TheRuby/LS_TheRuby_JayRepair"))
        playback = ob.playback_settings
        playback.auto_play = False
        ob.set_editor_property("playback_settings", playback)
ry = role("Ryder")
sk = ry.skeletal_mesh_component
mesh = load(HOME + "/Accord/SK_Ryder_Accord")
take = pickup(mesh)
sk.set_skeletal_mesh_asset(mesh)
for i, slot in enumerate(mesh.materials):
    sk.set_material(i, slot.material_interface)
sk.set_animation(take)
sect = (
    binding(ry)
    .find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0]
    .get_sections()[0]
)
p = sect.params
p.animation = take
sect.params = p


# Shape the rail pools, keeping the same cues, shot clock and background program.
def pool(n, rgb, cd, edge, angle):
    o = role(n)
    comp = o.light_component
    comp.set_light_color(u.LinearColor(*rgb, 1))
    comp.set_source_radius(edge)
    comp.set_inner_cone_angle(angle * 0.43)
    comp.set_outer_cone_angle(angle)
    k = binding(comp)
    ch = (
        k.find_tracks_by_type(u.MovieSceneFloatTrack)[0]
        .get_sections()[0]
        .get_all_channels()[0]
    )
    for key in ch.get_keys():
        key.set_value(cd)


pool("Amber over the rail", (0.34, 0.61, 1), 15.0, 18.0, 49)
pool("Burgundy rim", (1, 0.079, 0.06), 23.0, 9.0, 47)
pool("Back bar practical", (0.58, 0.56, 0.82), 6.6, 18.0, 50)
pool("Cool edge", (0.085, 0.25, 1.0), 12.0, 9.0, 46)


def spot(tag, pos, target, intensity, color, radius, cone, source):
    label = "After Hours | " + tag
    o = actors.get(label) or A.spawn_actor_from_class(u.SpotLight, V(*pos))
    o.set_actor_label(label)
    o.set_folder_path("After Hours")
    c = o.light_component
    c.set_mobility(u.ComponentMobility.MOVABLE)
    o.set_actor_location_and_rotation(
        V(*pos), u.MathLibrary.find_look_at_rotation(V(*pos), V(*target)), False, True
    )
    c.set_editor_property("intensity_units", u.LightUnits.CANDELAS)
    c.set_light_color(u.LinearColor(*color, 1))
    c.set_intensity(intensity)
    c.set_attenuation_radius(radius)
    c.set_source_radius(source)
    c.set_inner_cone_angle(cone * 0.35)
    c.set_outer_cone_angle(cone)
    c.set_cast_shadows(True)
    c.set_volumetric_scattering_intensity(0.12)


spot(
    "Bottles", (3720, 1368, 184), (3825, 1428, 137), 23, (0.056, 0.53, 1.0), 192, 42, 7
)
spot(
    "House returns",
    (3948, 1370, 194),
    (3870, 1423, 137),
    16,
    (1, 0.21, 0.057),
    170,
    44,
    10,
)
spot(
    "Rail return",
    (3821, 1028, 185),
    (3910, 982, 146),
    17,
    (0.055, 0.46, 1),
    166,
    31,
    10,
)
spot(
    "Back edge", (3834, 1225, 198), (3905, 1184, 149), 7, (1, 0.032, 0.085), 166, 34, 11
)
spot(
    "Service pool",
    (3850, 1060, 192),
    (3892, 1133, 131),
    3,
    (0.44, 0.68, 1.0),
    143,
    33,
    13,
)

spot(
    "Back shelf",
    (3690, 1370, 195),
    (3625, 1413, 148),
    19,
    (0.25, 0.15, 0.94),
    169,
    51,
    9,
)
spot(
    "Violet return",
    (3826, 1234, 221),
    (3907, 1180, 164),
    8,
    (0.27, 0.14, 0.95),
    163,
    34,
    10,
)
# Reserve stock set back on the lip. Same cut-glass bottle as the one in KiKi's hand.
reserve = load(BAR + "/Glass/SM_Azure_Decanter")
for i, (x, y, h) in enumerate(
    [
        (3585, 1401, 1.16),
        (3596, 1392, 0.97),
        (3607, 1398, 1.04),
        (3653, 1401, 1.14),
        (3665, 1401, 1.14),
        (3712, 1396, 0.88),
        (3723, 1396, 1.11),
        (3735, 1397, 0.95),
        (3769, 1404, 1.1),
        (3781, 1399, 1.1),
        (3805, 1401, 0.92),
        (3835, 1403, 1.24),
        (3848, 1398, 1.07),
        (3859, 1400, 1.07),
        (3892, 1391, 1.08),
        (3904, 1394, 0.93),
        (3928, 1392, 1.16),
    ]
):
    label = f"After Hours | Reserve {i:02d}"
    pos = V(x, y, 119 + 23.8 * h)
    actor = actors.get(label) or A.spawn_actor_from_class(u.StaticMeshActor, pos)
    actor.set_actor_label(label)
    actor.set_folder_path("After Hours/Reserve")
    actor.static_mesh_component.set_mobility(u.ComponentMobility.MOVABLE)
    actor.static_mesh_component.set_static_mesh(reserve)
    actor.set_actor_enable_collision(False)
    actor.set_actor_location(pos, False, True)
    actor.set_actor_scale3d(V(1.12, 1.12, h))
# Local copies keep KiKi's painted features, pink iris and animated groom intact.
kk = role("KiKi").skeletal_mesh_component
for i, s in enumerate(kk.skeletal_mesh_asset.materials):
    old = s.material_interface
    if not old:
        continue
    n = old.get_name().removeprefix("M_KiKi_")
    print("KIKI", i, n)
    colors = {
        "Face": (0.67, 0.58, 0.575),
        "Skin": (0.72, 0.61, 0.59),
        "Arms": (0.72, 0.61, 0.59),
        "Dress": (0.91, 0.67, 0.76),
        "SideSilk": (0.77, 0.51, 0.68),
        "Lashes": (0.009, 0.006, 0.019),
        "Brows": (0.024, 0.016, 0.063),
        "Liner": (0.011, 0.005, 0.018),
        "Iris": (0.68, 0.46, 0.63),
        "Sclera": (0.62, 0.66, 0.78),
    }
    if n not in colors:
        continue
    m = dup(old.get_path_name().split(".")[0], "M_Rail_" + n)
    skin = n in ("Face", "Skin", "Arms")
    original = M.get_material_property_input_node(m, P.MP_BASE_COLOR)
    if isinstance(original, u.MaterialExpressionMultiply):
        tint = M.get_inputs_for_material_expression(m, original)[1]
        tint.constant = u.LinearColor(*colors[n], 1.0)
    elif isinstance(original, u.MaterialExpressionTextureSample):
        color = M.create_material_expression(
            m, u.MaterialExpressionMultiply, -230, -160
        )
        tint = M.create_material_expression(
            m, u.MaterialExpressionConstant3Vector, -470, -260
        )
        tint.constant = u.LinearColor(*colors[n], 1.0)
        assert M.connect_material_expressions(original, "RGB", color, "A")
        assert M.connect_material_expressions(tint, "", color, "B")
        assert M.connect_material_property(color, "", P.MP_BASE_COLOR)
    spec = M.get_material_property_input_node(
        m, P.MP_SPECULAR
    ) or M.create_material_expression(m, u.MaterialExpressionConstant, -185, 235)
    spec.r = 0.155 if skin else (0.31 if n in ("Dress", "SideSilk") else 0.06)
    M.connect_material_property(spec, "", P.MP_SPECULAR)
    rough = M.get_material_property_input_node(m, P.MP_ROUGHNESS)
    if isinstance(rough, u.MaterialExpressionConstant):
        rough.r = 0.645 if skin else (0.49 if n == "Dress" else 0.385)
    M.recompile_material(m)
    save(m)
    kk.set_material(i, m)

save(seq)
save(parent)
assert L.save_current_level()
for cfgname, start, stop, width, samples, step in [
    ("Scout", 2112, 2452, 1280, 1, 18),
    ("Print", 2112, 2452, 1920, 3, 1),
]:
    cfg = dup(HOME + "/Together/MRQ_WorkshopFull", "MRQ_" + cfgname)
    out = cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
    out.output_directory = u.DirectoryPath(
        "{project_dir}/Saved/MovieRenders/AfterHours/" + cfgname
    )
    out.use_custom_playback_range = True
    out.custom_start_frame = start
    out.custom_end_frame = stop
    out.output_resolution = u.IntPoint(width, width * 9 // 16)
    out.output_frame_step = step
    cfg.find_setting_by_class(
        u.MoviePipelineAntiAliasingSetting
    ).temporal_sample_count = samples
    game = cfg.find_or_add_setting_by_class(u.MoviePipelineGameOverrideSetting)
    game.texture_streaming = getattr(u.MoviePipelineTextureStreamingMethod, "NONE")
    game.use_lod_zero = False
    game.flush_streaming_managers = False
    game.cinematic_quality_settings = False
    save(cfg)
print("RAIL_READY", take.get_name())
