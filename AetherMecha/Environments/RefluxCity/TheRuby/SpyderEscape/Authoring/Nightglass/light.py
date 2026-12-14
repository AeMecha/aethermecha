"""Lock Nine. Existing picture and performance, on a separate stage."""

import gc
from pathlib import Path
import unreal as u

R = "/Game/AetherMecha/Cinematics/RefluxCity"
S = R + "/SpyderEscape"
G = S + "/Nightglass"
RAW = (
    Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
    / "MovieRenders/LockNight"
)
E = u.EditorAssetLibrary
A = u.get_editor_subsystem(u.EditorActorSubsystem)
W = u.get_editor_subsystem(u.UnrealEditorSubsystem)
L = u.get_editor_subsystem(u.LevelEditorSubsystem)
M = u.MaterialEditingLibrary
TOOLS = u.AssetToolsHelpers.get_asset_tools()
END = 1705


def load(p):
    x = E.load_asset(p)
    assert x, p
    return x


def save(asset):
    assert E.save_loaded_asset(asset, False), asset


def fresh(name, source=None):
    dst = G + "/" + name
    if E.does_asset_exist(dst):
        assert E.delete_asset(dst)
    obj = (
        E.duplicate_asset(source, dst)
        if source
        else TOOLS.create_asset(name, G, u.LevelSequence, u.LevelSequenceFactoryNew())
    )
    assert obj, dst
    return obj


def preset(job, width, step, samples):
    cfg = fresh("MRQ_" + job, S + "/Edit/MRQ_LockNine_Standalone1080")
    out = cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
    out.output_directory = u.DirectoryPath(
        "{project_dir}/Saved/MovieRenders/LockNight/" + job
    )
    out.use_custom_playback_range = True
    out.custom_start_frame = 0
    out.custom_end_frame = END
    out.output_resolution = u.IntPoint(width, width * 9 // 16)
    out.zero_pad_frame_numbers = 6
    out.output_frame_step = step
    cfg.remove_setting(
        cfg.find_setting_by_class(u.MoviePipelineImageSequenceOutput_JPG)
    )
    cfg.find_or_add_setting_by_class(u.MoviePipelineImageSequenceOutput_EXR)
    cfg.find_or_add_setting_by_class(
        u.MoviePipelineColorSetting
    ).disable_tone_curve = True
    aa = cfg.find_setting_by_class(u.MoviePipelineAntiAliasingSetting)
    aa.temporal_sample_count = samples
    aa.render_warm_up_count = 8
    cv = cfg.find_setting_by_class(u.MoviePipelineConsoleVariableSetting)
    for name, value in (
        ("r.DynamicGlobalIlluminationMethod", 1),
        ("r.ReflectionMethod", 1),
        ("r.Lumen.DiffuseIndirect.Allow", 1),
        ("r.Lumen.Reflections.Allow", 1),
        ("r.Lumen.Reflections.DownsampleFactor", 1),
        ("r.MotionBlurQuality", 4),
        ("r.VolumetricFog.GridPixelSize", 6),
        ("r.VolumetricFog.GridSizeZ", 128),
    ):
        cv.add_or_update_console_variable(name, float(value))
    save(cfg)


def fixture_layer(master):
    q = fresh("LS_Practicals")
    q.set_display_rate(master.get_display_rate())
    q.set_playback_start(0)
    q.set_playback_end(END)
    tr = master.add_track(u.MovieSceneSubTrack)
    tr.set_display_name("Nightglass / return and emergency circuits")
    sect = tr.add_section()
    sect.set_range(0, END)
    sect.set_sequence(q)
    p = sect.parameters
    p.hierarchical_bias = 2450
    sect.parameters = p
    return q


def tint(q, actor, primary, after=None):
    # Keep the master dimmer animation and the ordered trip/recovery. Tint only.
    comp = actor.light_component
    comp.set_light_color(u.LinearColor(*primary, 1.0))
    owner = q.add_possessable(actor)
    sub = q.add_possessable(comp)
    sub.set_parent(owner)
    track = sub.add_track(u.MovieSceneColorTrack)
    track.set_property_name_and_path("LightColor", "LightColor")
    sec = track.add_section()
    sec.set_range(0, END)
    for i, ch in enumerate(sec.get_all_channels()):
        ch.set_default((*primary, 1.0)[i])
        if after:
            for f, clr in [(0, primary), (1144, primary), (1149, after)]:
                ch.add_key(
                    u.FrameNumber(f),
                    (*clr, 1.0)[i],
                    interpolation=u.MovieSceneKeyInterpolation.LINEAR,
                )


def slats():
    shade = fresh("M_ThroughVent", R + "/NightTransit/Panorama/Nightglass/M_Wayside")
    node = M.get_material_property_input_node(
        shade, u.MaterialProperty.MP_EMISSIVE_COLOR
    )
    node.set_editor_property(
        "code",
        """
float u=P.y+.38*P.x-.56*P.z;
float v=P.z+.14*P.x+.17*P.y;
float rib=abs(frac((u+49.)/267.)-.5)*267.;
float edge=abs(frac((v+12.)/110.)-.5)*110.;
float rail=abs(frac((v+.09*u)/42.)-.5)*42.;
return (.32+.68*smoothstep(3.,43.,rib))*(.51+.49*smoothstep(4.,22.,edge))*(.78+.22*smoothstep(1.,14.,rail));
""",
    )
    M.recompile_material(shade)
    save(shade)
    return shade


def relight(q, actors):
    shade = slats()
    lens = load(R + "/NightTransit/Panorama/Hush/M_Milk")
    # World-space louvers give the actors and walls the same shadow as they move.
    spill = (0.115, 0.34, 0.44)
    green = (0.08, 0.39, 0.29)
    steel = (0.18, 0.39, 0.56)
    dark = (0.06, 0.16, 0.215)
    alarm = (0.50, 0.012, 0.009)
    keys = {
        "light across the listener": steel,
        "spill under the return duct": (0.17, 0.41, 0.55),
        "Face across the stall": (0.14, 0.35, 0.40),
        "face then flood": steel,
        "amber from the breaker": (0.16, 0.36, 0.42),
        "return from shutter jamb": green,
        "rail light across their fingers": steel,
        "landing service light": spill,
        "soft return at the inspection window": (0.19, 0.43, 0.54),
        "light from second doorway": green,
        "blue emergency return": steel,
        "floor spill": dark,
        "door edge on an open hand": steel,
        "the woman listens": green,
        "grate return in the next bay": green,
        "light off the passage": dark,
        "worn lamp above the rail": spill,
        "rim beyond the second door": (0.16, 0.46, 0.64),
        "soft rescue light off the landing": (0.37, 0.018, 0.011),
        "inspection slit in Wrens eyes": (0.24, 0.48, 0.60),
        "red floor bounce below Wren": (0.23, 0.013, 0.009),
        "jamb bounce in Wrens near eye": green,
        "key": spill,
        "edge": steel,
        "passing lamp": (0.12, 0.38, 0.44),
        "reflected work lamp": (0.20, 0.49, 0.65),
        "white edge across the hooked stalker": (0.34, 0.55, 0.63),
        "broken switchboard worklight": steel,
        "edge of the valve bank": (0.43, 0.12, 0.05),
        "service slit on the wet mouth": (0.24, 0.47, 0.63),
        "borrowed light along the living cheek": (0.37, 0.56, 0.72),
    }
    for a in actors:
        name = a.get_actor_label()
        n = name.split(" | ")[-1]
        if isinstance(a, u.StaticMeshActor):
            if n in (
                "ceiling strip",
                "inset tile light",
                "recessed amber lamp",
                "opal lens",
            ):
                a.static_mesh_component.set_material(0, lens)
            continue
        if not isinstance(a, u.Light):
            continue
        c = a.light_component
        p = a.get_actor_location()
        after = None
        clr = keys.get(n)
        if name.startswith("Market pool"):
            clr = (0.09, 0.34, 0.32) if p.x < 0 else (0.16, 0.39, 0.54)
        elif name.startswith("Vault reflected light"):
            clr = (0.22, 0.47, 0.63)
        elif name.startswith("Rail bounce"):
            clr = (0.09, 0.29, 0.40)
        elif name.startswith("Breaker bank"):
            clr = green
        elif n.startswith("overhead bounce"):
            clr = steel
        elif n.startswith("amber spillage"):
            clr = spill
            after = alarm if p.x < 0 else (0.30, 0.009, 0.006)
        elif n.startswith("warm spill"):
            clr = green
            after = (0.38, 0.012, 0.006)
        elif n == "watchman shoulder fill":
            clr = spill
        if not clr:
            continue
        tint(q, a, clr, after)
        if isinstance(a, (u.RectLight, u.SpotLight)) and not name.startswith(
            "Lock Nine finish"
        ):
            c.set_light_function_material(shade)
        if name.startswith(
            ("Market pool", "Rail bounce", "Refuge | amber", "Breaker bank")
        ):
            c.set_editor_property("source_radius", 11.0)
            c.set_editor_property("source_length", 32.0)
    for i, (p, target, w, h, power, radius, rgb) in enumerate(
        [
            (
                (909, -920, 325),
                (530, -580, 172),
                38,
                134,
                1160,
                685,
                (0.12, 0.49, 0.68),
            ),
            (
                (-920, -723, 390),
                (-553, -244, 76),
                49,
                192,
                1540,
                880,
                (0.11, 0.38, 0.51),
            ),
            (
                (843, 810, 420),
                (408, 1465, 165),
                120,
                48,
                2380,
                1010,
                (0.12, 0.43, 0.58),
            ),
            (
                (-835, 1743, 328),
                (-317, 973, 173),
                59,
                180,
                1900,
                1170,
                (0.09, 0.37, 0.45),
            ),
            ((-303, 3254, 304), (76, 2860, 117), 41, 120, 490, 630, (0.08, 0.36, 0.52)),
            ((301, 3664, 283), (6, 3897, 128), 60, 94, 280, 527, (0.11, 0.37, 0.44)),
        ]
    ):
        at = u.Vector(*p)
        a = A.spawn_actor_from_class(
            u.RectLight, at, u.MathLibrary.find_look_at_rotation(at, u.Vector(*target))
        )
        a.set_actor_label("Nightglass / side return " + str(i))
        c = a.light_component
        c.set_mobility(u.ComponentMobility.MOVABLE)
        c.set_light_color(u.LinearColor(*rgb, 1))
        c.set_intensity(power)
        c.set_attenuation_radius(radius)
        c.set_source_width(w)
        c.set_source_height(h)
        c.set_light_function_material(shade)
        c.set_volumetric_scattering_intensity(0.45)
        if i >= 4:
            owner = q.add_possessable(a)
            sub = q.add_possessable(c)
            sub.set_parent(owner)
            tr = sub.add_track(u.MovieSceneFloatTrack)
            tr.set_property_name_and_path("Intensity", "Intensity")
            sec = tr.add_section()
            sec.set_range(0, END)
            ch = sec.get_all_channels()[0]
            for f, mul in [(0, 1), (1143, 1), (1145, 0), (1154, 0), (1166, 0.66)]:
                ch.add_key(
                    u.FrameNumber(f),
                    float(mul * power),
                    interpolation=u.MovieSceneKeyInterpolation.LINEAR,
                )


def setup():
    assert L.load_level(S + "/L_Reflux_PumpExchange")
    assert u.EditorLoadingAndSavingUtils.save_map(
        W.get_editor_world(), G + "/L_Exchange"
    )
    assert L.load_level(G + "/L_Exchange")
    assert W.get_editor_world().get_path_name().startswith(G + "/L_Exchange.")
    actors = A.get_all_level_actors()
    player = next(a for a in actors if a.get_actor_label() == "Play | Lock Nine")
    player.modify()
    prefs = player.playback_settings
    prefs.auto_play = False
    player.set_editor_property("playback_settings", prefs)
    master = fresh("LS_LockNine", S + "/Edit/LS_LockNine_Standalone")
    player.set_sequence(master)
    q = fixture_layer(master)
    relight(q, actors)
    save(q)
    save(master)
    assert L.save_current_level()
    preset("Scout", 960, 27, 2)
    preset("Exchange", 1920, 1, 5)


setup()
gc.collect()
u.SystemLibrary.collect_garbage()
print("NINE_READY stage")
