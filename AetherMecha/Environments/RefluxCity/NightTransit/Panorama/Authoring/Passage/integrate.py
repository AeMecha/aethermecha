"""An independent shot in a copy of Upper Line. All source levels and material assets are read only."""

from pathlib import Path
import sys, json

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent / "Condenser04")]
from presets import u, b, F
from review_views import constant, fix, SOURCE
from take import FIRST, MID, LAST, pose, rotor, ORIGIN

V = b.V
G = b.P + "/Passage"
H = "/Game/AetherMecha/Research/PressureHouse"
L = G + "/L_Passage"
label = "Intake 09 / passage"
raw = (
    Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
    / "MovieRenders/Passage"
)
raw.mkdir(parents=True, exist_ok=True)
art = (
    next(p for p in here.parents if (p / "Research/PressureHouse").is_dir())
    / "Research/PressureHouse"
)


def shot_position(x, y, z):
    return V(ORIGIN[0] - x * 100, ORIGIN[1] + y * 100, ORIGIN[2] + z * 100)


OFFSET = 677  # first Upper Line frame on the recorded Night Transit clock


def carriage(seq):
    # Upper Line retains vehicle transforms but omits the interior pose sections.
    # Copy actor-matched body tracks at the original time with their original rates.
    source = u.load_asset(b.P.rsplit("/", 1)[0] + "/LS_Jay_NightTransit")
    assert (
        source.get_tick_resolution().export_text()
        == seq.get_tick_resolution().export_text()
    )
    src = {
        str(k.get_display_name()): k
        for k in source.get_bindings()
        if not k.get_parent().is_valid()
    }
    count = 0
    for k in seq.get_bindings():
        if k.get_parent().is_valid():
            continue
        a = seq.locate_bound_objects(k, b.EDITOR.get_editor_world())[0]
        if not isinstance(a, u.SkeletalMeshActor):
            continue
        orig = src[str(k.get_display_name())]
        for track in k.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack):
            k.remove_track(track)
        for track in orig.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack):
            dest = k.add_track(u.MovieSceneSkeletalAnimationTrack)
            for section in track.get_sections():
                out = dest.add_section()
                out.params = section.params
                out.set_range(
                    section.get_start_frame() - OFFSET, section.get_end_frame() - OFFSET
                )
                count += 1
    assert count == 7, count


def load():
    if not b.E.does_asset_exist(L):
        assert b.LEVEL.load_level(F + "/L_Condenser04")
        assert u.EditorLoadingAndSavingUtils.save_map(b.EDITOR.get_editor_world(), L)
    assert b.LEVEL.load_level(L)
    assert b.EDITOR.get_editor_world().get_path_name().split(".")[0] == L
    seq = b.dup(F + "/LS_Condenser04", G + "/LS_Passage")
    for k in seq.get_bindings():
        if str(k.get_display_name()).startswith("PH09 "):
            k.remove()
    for a in b.ACTORS.get_all_level_actors():
        n = a.get_actor_label()
        if str(a.get_folder_path()) == label:
            b.ACTORS.destroy_actor(a)
        elif isinstance(a, u.LevelSequenceActor):
            a.set_sequence(seq)
        elif n.startswith(
            (
                "Night local / bolted girder ",
                "Local rail ",
                "Pier ",
                "Signal support ",
                "Bracket ",
                "Service beacon ",
            )
        ):
            # Only overlapping spans in this take. The existing route axis remains Y=0.
            if 10000 <= a.get_actor_location().x <= 17000:
                a.set_actor_hidden_in_game(True)
        if n in (
            "Ryder / aisle brass kicker",
            "Jay / warm eyelight",
            "Jay / window edge",
            "Ryder / window book light",
        ):
            a.light_component.set_editor_property("indirect_lighting_intensity", 0.24)
        if n == "Night stock":
            pp = a.get_editor_property("settings")
            pp.set_editor_property("override_motion_blur_amount", True)
            pp.set_editor_property("motion_blur_amount", 0.45)
            a.set_editor_property("settings", pp)
        if isinstance(a, u.RectLight):
            power = {
                "Track / canopy reflection": 310,
                "Service fluorescent / carriage edge": 660,
                "Track / west service bay": 1380,
            }
            if n in power:
                a.light_component.set_intensity(power[n])
            if n.startswith("Night line / station reflection "):
                a.light_component.set_intensity(155.0)
        if n in (
            "Local rail 5",
            "Local rail 9",
            "Night local / bolted girder 10",
            "Night local / bolted girder 17",
        ):
            start, end = {
                "Local rail 5": (9000, 9900),
                "Local rail 9": (17100, 19000),
                "Night local / bolted girder 10": (9500, 9900),
                "Night local / bolted girder 17": (17100, 17500),
            }[n]
            a.set_actor_hidden_in_game(False)
            a.set_actor_location(
                V((start + end) / 2, 0, -16 if "rail" in n else -11), False, False
            )
            a.set_actor_scale3d(
                V((end - start) / (2000 if "rail" in n else 1000), 1, 1)
            )
    fix(seq)
    carriage(seq)
    return seq


def mesh(name, asset, where, scale=(1, 1, 1), yaw=0, moving=False):
    a = b.ACTORS.spawn_actor_from_class(u.StaticMeshActor, where, u.Rotator(yaw=yaw))
    a.set_actor_label("PH09 " + name)
    a.set_folder_path(label)
    c = a.static_mesh_component
    if moving:
        c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_static_mesh(u.load_asset(asset))
    assert c.static_mesh
    a.set_actor_scale3d(V(*scale))
    a.set_actor_enable_collision(False)
    return a


def instance(key, src, color, params):
    mi = b.dup(H + "/Finishes/MI_" + src, G + "/MI_" + key)
    b.M.set_material_instance_vector_parameter_value(
        mi, "Finish reflectance", b.COLOR(*color, 1)
    )
    b.M.set_material_instance_vector_parameter_value(
        mi, "Roughness metallic relief", b.COLOR(*params, 1)
    )
    b.M.update_material_instance(mi)
    b.save(mi)
    return mi


def luminous(key, tint):
    m = b.dup(H + "/Finishes/M_" + key, G + "/M_" + key)
    b.M.get_material_property_input_node(
        m, b.PROP.MP_EMISSIVE_COLOR
    ).set_editor_property("constant", b.COLOR(*tint, 1))
    b.M.recompile_material(m)
    b.save(m)
    return m


def plant(seq):
    colors = {
        "Ice": luminous("Ice", (0.7, 3.9, 5.9)),
        "Scarlet": luminous("Scarlet", (9, 0.165, 0.1)),
        "RubyLens": luminous("RubyLens", (2.9, 0.12, 0.044)),
        "Window": luminous("Window", (6.85, 3.5, 1.18)),
        "Red": instance("Pressure", "Red", (0.136, 0.059, 0.047), (0.44, 0.026, 0.65)),
        "Ochre": instance(
            "RailPaint", "Ochre", (0.22, 0.139, 0.054), (0.43, 0.04, 0.67)
        ),
        "Teal": instance(
            "LineSteel", "Teal", (0.055, 0.073, 0.081), (0.38, 0.107, 0.69)
        ),
    }
    for key, info in json.loads((art / "Assembly.json").read_text()).items():
        xyz = [a + 100 * p for a, p in zip(ORIGIN, info["pivot"])]
        a = mesh(key[6:], H + "/" + key, V(*xyz))
        c = a.static_mesh_component
        for slot in info["slots"]:
            if slot in colors and not (
                slot == "Teal" and key.endswith(("ExtractionBell", "Gallery"))
            ):
                c.set_material(c.get_material_index(slot), colors[slot])
    wheel = mesh(
        "Running impeller",
        F + "/SM_C04_Wheel",
        shot_position(-5.08, 0.444, 6.92),
        (1.925,) * 3,
        moving=True,
    )
    tr = (
        seq.add_possessable(wheel).add_track(u.MovieScene3DTransformTrack).add_section()
    )
    tr.set_range(-96, 506)
    channels = tr.get_all_channels()
    for ch, value in zip(
        channels, (*wheel.get_actor_location().to_tuple(), 0, 0, 0, 1.925, 1.925, 1.925)
    ):
        ch.set_default(value)
    for f in range(FIRST - 8, LAST + 10):
        channels[4].add_key(
            u.FrameNumber(f),
            rotor(f),
            interpolation=u.MovieSceneKeyInterpolation.LINEAR,
        )
    # Reference a return rack already in this ward.
    rack = mesh(
        "Near return",
        b.P + "/SM_ReturnSaddle",
        V(13378, -845, 109),
        (0.43, 0.43, 0.43),
        0,
    )
    for i in range(rack.static_mesh_component.get_num_materials()):
        rack.static_mesh_component.set_material(i, colors["Teal"])
    edge = mesh(
        "Transfer riser",
        b.P + "/SM_ReturnSaddle",
        V(17140, -3190, 249),
        (0.65, 0.65, 0.65),
        -10,
    )
    for i in range(edge.static_mesh_component.get_num_materials()):
        edge.static_mesh_component.set_material(i, colors["Teal"])
    mist = b.dup(b.P + "/M_CondenserExhaust", G + "/M_JointBleed")
    code = (here.parent / "stack_steam.ush").read_text()
    code = code.replace(
        next(line for line in code.splitlines() if line.startswith("float3 source=")),
        "float3 source=C-float3(43,12,128);",
    )
    for k, v in [
        ("1190.", "282."),
        ("530.*h*h,170.*h", "102.*h*h,34.*h"),
        ("90.,64.", "19.,17."),
        ("92.+285.", "22.+64."),
        (".0045", ".020"),
        (".0026", ".011"),
    ]:
        code = code.replace(k, v)
    b.M.get_material_property_input_node(
        mist, b.PROP.MP_EMISSIVE_COLOR
    ).set_editor_property("code", code)
    b.M.recompile_material(mist)
    b.save(mist)
    plume = mesh(
        "Riser bleed",
        "/Engine/BasicShapes/Cube",
        shot_position(-9.89, -3.03, 5.61),
        (3.9, 2.4, 6.1),
    )
    plume.static_mesh_component.set_material(0, mist)
    plume.static_mesh_component.set_cast_shadow(False)

    def soft(n, p, t, col, intensity, w, h, r):
        c = b.lamp(
            "Pass / " + n,
            shot_position(*p).to_tuple(),
            shot_position(*t).to_tuple(),
            col,
            intensity,
            w * 100,
            h * 100,
            r * 100,
            0.105,
        )
        c.get_owner().set_folder_path(label)

    soft("crown", (-8, -7, 16), (-1, 0, 6), (0.31, 0.53, 1), 255, 8, 3, 28)
    soft("step", (-6.7, -2.87, 10.56), (-5, 0, 7), (0.32, 0.8, 1), 28, 1.6, 0.31, 7)
    soft("motor", (-5, 2.63, 7), (-5, 0, 7), (0.19, 0.73, 1), 133, 2.5, 2, 7)
    soft(
        "interlock",
        (-0.5, -3.1, 6.48),
        (-1.52, -0.6, 6.1),
        (1, 0.065, 0.029),
        18,
        0.29,
        0.34,
        5,
    )
    soft(
        "rim", (7, -3.74, 13.34), (6, 0.44, 7.48), (0.19, 0.64, 1), 416, 1.84, 0.75, 12
    )
    for i, x in enumerate((3.95, 12.75, 21.55)):
        soft(
            "workroom",
            (x, 3.92, 5.21),
            (x, 1.2, 3.3),
            (1, 0.48, 0.165),
            [406, 133, 210][i],
            3.2,
            0.39,
            8,
        )
        soft(
            "hot well",
            (x, 2.12, 8.77),
            (x, 6, 7.3),
            (1, 0.47, 0.15),
            [598, 261, 346][i],
            4.8,
            1.6,
            11,
        )
    for x in (-7.9, -2.27, 3.92, 10.69):
        soft(
            "gallery",
            (x, -3, 4.297),
            (x, -2.45, 1.62),
            (1, 0.46, 0.20),
            76,
            0.44,
            0.39,
            6,
        )
    soft(
        "bleed glint",
        (-9.05, -4.34, 5.83),
        (-9.21, -2.17, 4.64),
        (1, 0.095, 0.022),
        32,
        0.18,
        0.76,
        3.6,
    )
    soft(
        "rail edge",
        (-14, -14.7, 4.2),
        (-14.1, -7, 1.98),
        (0.33, 0.61, 0.96),
        296,
        4.25,
        0.21,
        10.5,
    )
    soft(
        "crown return",
        (-21, -9.8, 6.35),
        (-28.8, -7.25, 2.93),
        (0.295, 0.62, 0.88),
        595,
        2.8,
        0.41,
        16.5,
    )
    soft(
        "undercroft",
        (-13.0, -13.3, -4.85),
        (-12.5, -8, -1.46),
        (0.11, 0.5, 0.88),
        330,
        3.2,
        0.25,
        10.0,
    )
    soft(
        "underbridge",
        (12, -5.7, -3.2),
        (10, -6.82, -0.2),
        (0.08, 0.5, 1),
        336,
        4,
        0.34,
        15,
    )
    soft(
        "passage",
        (-9, -11.2, 5.66),
        (-9, -7, 2.44),
        (1, 0.48, 0.156),
        225,
        2.3,
        0.44,
        8.2,
    )
    soft(
        "arch edge",
        (-17, -12.14, 5.88),
        (-18.5, -7.29, 2.2),
        (0.25, 0.68, 1),
        355,
        2.1,
        0.54,
        8.4,
    )


def camera(seq):
    cam = next(k for k in seq.get_bindings() if str(k.get_display_name()) == SOURCE)
    channels = list(
        cam.find_tracks_by_type(u.MovieScene3DTransformTrack)[0]
        .get_sections()[0]
        .get_all_channels()
    )[:6]
    child = next(k for k in seq.get_bindings() if k.get_parent() == cam)
    tracks = {
        str(tr.get_display_name()): tr
        for tr in child.find_tracks_by_type(u.MovieSceneFloatTrack)
    }
    tr = tracks.get("CurrentFocalLength")
    if tr is None:
        tr = child.add_track(u.MovieSceneFloatTrack)
        tr.set_property_name_and_path("CurrentFocalLength", "CurrentFocalLength")
        tr.add_section().set_range(-96, 506)
    channels.extend(
        [
            tr.get_sections()[0].get_all_channels()[0],
            tracks["ManualFocusDistance"].get_sections()[0].get_all_channels()[0],
        ]
    )
    data = [(f, pose(f)) for f in range(FIRST - 6, LAST + 7)]
    for j, ch in enumerate(channels):
        constant(ch, 0)
        for f, (x, y, z, pitch, yaw, mm, focus) in data:
            ch.add_key(
                u.FrameNumber(f),
                [x, y, z, 0.0, pitch, yaw, mm, focus][j],
                interpolation=u.MovieSceneKeyInterpolation.LINEAR,
            )
    seq.set_playback_start(FIRST)
    seq.set_playback_end(LAST + 1)
    x, y, z, pitch, yaw, mm, d = pose(MID)
    b.EDITOR.set_level_viewport_camera_info(V(x, y, z), u.Rotator(pitch=pitch, yaw=yaw))


def settings():
    for job, first, last in [
        ("ScoutA", FIRST - 3, FIRST),
        ("ScoutB", MID - 3, MID),
        ("ScoutC", LAST - 3, LAST),
        ("PathA", FIRST, FIRST),
        ("PathB", MID, MID),
        ("PathC", LAST, LAST),
        ("Motion", FIRST, LAST),
    ]:
        pt = job.startswith("Path")
        cfg = b.dup(F + ("/MRQ_Path" if pt else "/MRQ_Wide"), G + "/MRQ_" + job)
        out = cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
        out.output_directory = u.DirectoryPath(
            "{project_dir}/Saved/MovieRenders/Passage/" + job
        )
        out.custom_start_frame, out.custom_end_frame = first, last + 1
        aa = cfg.find_setting_by_class(u.MoviePipelineAntiAliasingSetting)
        if not pt:
            cfg.find_setting_by_class(
                u.MoviePipelineConsoleVariableSetting
            ).add_or_update_console_variable(
                "r.Shadow.Virtual.OnePassProjection.MaxLightsPerPixel", 32.0
            )
        if pt:
            aa.temporal_sample_count = 32
        elif job.startswith("Scout"):
            out.output_resolution = u.IntPoint(1280, 720)
            aa.temporal_sample_count = 4
        b.save(cfg)
        (raw / (job + ".count")).write_text(str(last - first + 1))


if __name__ == "__main__":
    seq = load()
    plant(seq)
    camera(seq)
    b.save(seq)
    assert b.LEVEL.save_current_level()
    settings()
    print("PASSAGE_SAVED", G)
