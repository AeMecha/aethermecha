"""Into the Abyss. One exposure of Upper Line at frame 408 in its own level."""

import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent / "Condenser04")]
from presets import b, u
from review_views import SOURCE, constant, fix

V = b.V
G = b.P + "/Undercurrent"
P = b.P + "/Abyss"

folder = "Undercurrent / set"
raw = (
    Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
    / "MovieRenders/Undercurrent"
)
FRAME = 408
CAMERAS = {
    "Portrait": ((18800, -4450, 4230, -53, 114, 28, 6480), (2400, 3000)),
    "Wide": ((19700, -5400, 6360, -53.4, 122, 19.5, 8550), (3840, 2160)),
}


def load(view):
    L = G + "/L_" + view
    if not b.E.does_asset_exist(L):
        assert b.LEVEL.load_level(P + "/L_Abyss")
        assert u.EditorLoadingAndSavingUtils.save_map(b.EDITOR.get_editor_world(), L)
    assert b.LEVEL.load_level(L)
    assert b.EDITOR.get_editor_world().get_path_name().split(".")[0] == L
    seq = b.dup(P + "/LS_Abyss", G + "/LS_" + view)
    actors = {}
    for a in b.ACTORS.get_all_level_actors():
        n = a.get_actor_label()
        if str(a.get_folder_path()) == folder:
            b.ACTORS.destroy_actor(a)
            continue
        if isinstance(a, u.LevelSequenceActor):
            a.set_sequence(seq)
        actors[n] = a
    fix(seq)
    return seq, actors


def still(seq, POSE, RES):
    cam = next(k for k in seq.get_bindings() if str(k.get_display_name()) == SOURCE)
    actor = seq.locate_bound_objects(cam, b.EDITOR.get_editor_world())[0]
    comp = actor.get_cine_camera_component()
    film = comp.get_editor_property("filmback")
    film.sensor_width = 36
    film.sensor_height = 36 * RES[1] / RES[0]
    comp.set_editor_property("filmback", film)
    comp.set_editor_property("current_aperture", 8.0)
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
    channels += [
        tracks[t].get_sections()[0].get_all_channels()[0]
        for t in ["CurrentFocalLength", "ManualFocusDistance"]
    ]
    x, y, z, pitch, yaw, mm, d = POSE
    for ch, value in zip(channels, (x, y, z, 0, pitch, yaw, mm, d)):
        constant(ch, float(value))
    seq.set_playback_start(FRAME)
    seq.set_playback_end(FRAME + 1)
    b.EDITOR.set_level_viewport_camera_info(V(x, y, z), u.Rotator(pitch=pitch, yaw=yaw))


def settings(view, size):
    for proof in [True, False]:
        for depth in [False, True]:
            job = view + ("Proof" if proof else "") + ("Z" if depth else "")
            src = (
                "/Game/AetherMecha/Research/MechBay/MRQ_Depth"
                if depth
                else P + "/MRQ_Path"
            )
            cfg = b.dup(src, G + "/MRQ_" + job)
            out = cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
            out.output_directory = u.DirectoryPath(
                "{project_dir}/Saved/MovieRenders/Undercurrent/" + job
            )
            out.use_custom_playback_range = True
            out.custom_start_frame, out.custom_end_frame = FRAME, FRAME + 1
            out.file_name_format = "{frame_number}"
            div = (2 if view == "Portrait" else 3) if proof else 1
            out.output_resolution = u.IntPoint(*(v // div for v in size))
            aa = cfg.find_setting_by_class(u.MoviePipelineAntiAliasingSetting)
            aa.spatial_sample_count, aa.temporal_sample_count = (
                (1, 1) if depth else ((2, 10) if proof else (4, 32))
            )
            cfg.find_or_add_setting_by_class(
                u.MoviePipelineColorSetting
            ).disable_tone_curve = True
            png = cfg.find_setting_by_class(u.MoviePipelineImageSequenceOutput_PNG)
            if png:
                cfg.remove_setting(png)
            b.save(cfg)


def stage(view, actors):
    # Use the research EXR/depth composite rather than the old display-space air pass.
    volume = actors["Night stock"]
    pp = volume.get_editor_property("settings")
    layers = pp.weighted_blendables
    assert all(l.object.get_name() == "M_ReturnDepth" for l in layers.array)
    layers.array = []
    pp.weighted_blendables = layers
    pp.set_editor_property("override_bloom_intensity", True)
    pp.set_editor_property("bloom_intensity", 0.0)
    volume.set_editor_property("settings", pp)
    from dressing import dress

    dress(b, u, G, view, actors, folder)


if __name__ == "__main__":
    for view, (pose, size) in CAMERAS.items():
        seq, actors = load(view)
        stage(view, actors)
        still(seq, pose, size)
        b.save(seq)
        assert b.LEVEL.save_current_level()
        settings(view, size)
        print("UNDERCURRENT_READY", view)
