"""Into the Abyss. One exposure of Upper Line at frame 408 in its own level."""

import json
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent / "Condenser04")]
from presets import b, u
from review_views import SOURCE, constant, fix

V = b.V
G = b.P + "/Abyss"
P = b.P + "/Passage"
L = G + "/L_Abyss"
folder = "Abyss / framing"
raw = (
    Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
    / "MovieRenders/Abyss"
)
FRAME = 408
POSE = (18800, -4450, 4230, -53, 114, 28, 6480)
RES = (4, 5)


def load():
    if not b.E.does_asset_exist(L):
        assert b.LEVEL.load_level(P + "/L_Passage")
        assert u.EditorLoadingAndSavingUtils.save_map(b.EDITOR.get_editor_world(), L)
    assert b.LEVEL.load_level(L)
    assert b.EDITOR.get_editor_world().get_path_name().split(".")[0] == L
    seq = b.dup(P + "/LS_Passage", G + "/LS_Abyss")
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


def still(seq):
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


def settings():
    for job, mult, s, t in [
        ("Scout", 216, 1, 4),
        ("PathProof", 270, 2, 12),
        ("Path", 600, 4, 32),
    ]:
        cfg = b.dup(
            P + ("/MRQ_PathC" if job.startswith("Path") else "/MRQ_ScoutC"),
            G + "/MRQ_" + job,
        )
        out = cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
        out.output_directory = u.DirectoryPath(
            "{project_dir}/Saved/MovieRenders/Abyss/" + job
        )
        out.custom_start_frame, out.custom_end_frame = FRAME, FRAME + 1
        out.output_resolution = u.IntPoint(RES[0] * mult, RES[1] * mult)
        aa = cfg.find_setting_by_class(u.MoviePipelineAntiAliasingSetting)
        aa.spatial_sample_count = s
        aa.temporal_sample_count = t
        b.save(cfg)


def survey(actors):
    raw.mkdir(parents=True, exist_ok=True)
    index = {}
    for n, a in actors.items():
        if (
            not isinstance(a, u.StaticMeshActor)
            or not a.static_mesh_component.static_mesh
        ):
            continue
        c = a.static_mesh_component
        index[n] = [
            str(c.static_mesh.get_name()),
            a.get_actor_location().to_tuple(),
            a.get_actor_scale3d().to_tuple(),
            a.get_actor_rotation().yaw,
            [v.to_tuple() for v in a.get_actor_bounds(False)],
            [m.get_name() if m else None for m in c.get_materials()],
        ]
    (raw / "index.json").write_text(json.dumps(index, indent=1))


if __name__ == "__main__":
    seq, actors = load()
    survey(actors)
    from framing import rigging, stage

    stage(b, u, actors, folder, G)
    rigging(b, u, G, P, folder)
    still(seq)
    b.save(seq)
    assert b.LEVEL.save_current_level()
    settings()
    print("ABYSS_SAVED")
