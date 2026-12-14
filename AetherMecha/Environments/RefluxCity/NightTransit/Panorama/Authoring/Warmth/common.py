"""Local shots only. The source maps, media and their sequences are read-only."""

import sys, math
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path[:0] = [
    str(here.parent / "Condenser04"),
    str(here.parents[2] / "RecordedExchange/Authoring"),
]
from presets import u, b
from review_views import fix, constant as constant, SOURCE as SOURCE
from edit import old, new, remap

V = b.V
N = b.P.rsplit("/", 1)[0]
G = b.P + "/Warmth"
RAW = (
    Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
    / "MovieRenders/Warmth"
)
RAW.mkdir(exist_ok=True, parents=True)


def clone(src, level, ls, part):
    path = G + "/L_" + part
    if not b.E.does_asset_exist(path):
        assert b.LEVEL.load_level(src + "/L_" + level)
        assert u.EditorLoadingAndSavingUtils.save_map(b.EDITOR.get_editor_world(), path)
    assert b.LEVEL.load_level(path)
    world = b.EDITOR.get_editor_world()
    assert world.get_path_name().split(".")[0] == path
    seq = b.dup(src + "/LS_" + ls, G + "/LS_" + part)
    actors = {}
    for a in b.ACTORS.get_all_level_actors():
        if isinstance(a, u.LevelSequenceActor):
            a.set_sequence(seq)
        actors[a.get_actor_label()] = a
    fix(seq)
    return seq, actors


def binding(seq, label):
    return next(k for k in seq.get_bindings() if str(k.get_display_name()) == label)


def key(ch, f, v):
    ch.add_key(
        u.FrameNumber(f), float(v), interpolation=u.MovieSceneKeyInterpolation.LINEAR
    )


def transform(k):
    return k.find_tracks_by_type(u.MovieScene3DTransformTrack)[0].get_sections()[0]


def lens(seq, k):
    child = next(q for q in seq.get_bindings() if q.get_parent() == k)
    return {
        str(t.get_display_name()): t.get_sections()[0].get_all_channels()[0]
        for t in child.find_tracks_by_type(u.MovieSceneFloatTrack)
    }


def rail(f, ext=False):
    t = (677 + f if ext else remap(f, new, old)) / 24
    return 340 * t + 37 * math.sin(0.13 * t), 0.32 * math.sin(
        3.57 * t
    ) + 0.15 * math.sin(7.14 * t + 0.63)


def smooth(t):
    t = max(0, min(t, 1))
    return t * t * (3 - 2 * t)


def settings(part, job, first, end, width=1280, samples=3):
    pt = job.endswith("Path")
    z = job.endswith("Depth")
    preset = (
        "/Game/AetherMecha/Research/MechBay/MRQ_Depth"
        if z
        else b.P + "/NightMarket/MRQ_Wide"
        if pt
        else N + "/MRQ_NightTransit_Master"
        if part == "Coach"
        else b.P + "/Passage/MRQ_Motion"
    )
    cfg = b.dup(preset, G + "/MRQ_" + job)
    out = cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
    out.output_directory = u.DirectoryPath(
        "{project_dir}/Saved/MovieRenders/Warmth/" + job
    )
    out.use_custom_playback_range = True
    out.custom_start_frame = first
    out.custom_end_frame = end
    out.file_name_format = "{frame_number}"
    out.zero_pad_frame_numbers = 6
    out.output_resolution = u.IntPoint(width, width * 9 // 16)
    out.output_frame_step = 1
    cfg.find_or_add_setting_by_class(u.MoviePipelineImageSequenceOutput_EXR)
    cfg.find_or_add_setting_by_class(
        u.MoviePipelineColorSetting
    ).disable_tone_curve = True
    for kind in [
        u.MoviePipelineImageSequenceOutput_JPG,
        u.MoviePipelineImageSequenceOutput_PNG,
    ]:
        s = cfg.find_setting_by_class(kind)
        if s:
            cfg.remove_setting(s)
    aa = cfg.find_setting_by_class(u.MoviePipelineAntiAliasingSetting)
    aa.temporal_sample_count = 1 if z else samples
    aa.spatial_sample_count = 2 if pt else 1
    if not z and not pt:
        aa.engine_warm_up_count = 12
        aa.render_warm_up_count = 8
        cv = cfg.find_or_add_setting_by_class(u.MoviePipelineConsoleVariableSetting)
        for name, x in [
            ("r.MotionBlurQuality", 4),
            ("r.Lumen.Reflections.DownsampleFactor", 1),
            ("r.Shadow.Virtual.OnePassProjection.MaxLightsPerPixel", 32),
            ("r.DynamicGlobalIlluminationMethod", 1),
            ("r.ReflectionMethod", 1),
            ("r.Lumen.DiffuseIndirect.Allow", 1),
        ]:
            cv.add_or_update_console_variable(name, float(x))
    b.save(cfg)
    (RAW / (job + ".job")).write_text(f"{part} {end - first}\n")


def save(seq):
    b.save(seq)
    assert b.LEVEL.save_current_level()
    print("WARMTH_READY", seq.get_name())
