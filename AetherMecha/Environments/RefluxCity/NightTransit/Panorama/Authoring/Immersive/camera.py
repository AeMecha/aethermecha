"""Alternative lenses and positions in the unmodified Condenser 04 level."""

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "Condenser04"))
from presets import b, u, F
from review_views import constant, SOURCE

G = b.P + "/Immersive"
TEMP = (
    Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
    / "MovieRenders/Immersive"
)
TEMP.mkdir(parents=True, exist_ok=True)


def setup(job, poses, span):
    seq = b.dup(F + "/LS_Condenser04", G + "/LS_" + job)
    world = b.EDITOR.get_editor_world()
    assert all(
        seq.locate_bound_objects(binding, world)
        for binding in seq.get_bindings()
        if not binding.get_parent().is_valid()
    )
    cam = next(i for i in seq.get_bindings() if str(i.get_display_name()) == SOURCE)
    channels = list(
        cam.find_tracks_by_type(u.MovieScene3DTransformTrack)[0]
        .get_sections()[0]
        .get_all_channels()
    )[:6]
    child = next(i for i in seq.get_bindings() if i.get_parent() == cam)
    tracks = {
        str(tr.get_display_name()): tr
        for tr in child.find_tracks_by_type(u.MovieSceneFloatTrack)
    }
    tr = tracks.get("CurrentFocalLength")
    if tr is None:
        tr = child.add_track(u.MovieSceneFloatTrack)
        tr.set_property_name_and_path("CurrentFocalLength", "CurrentFocalLength")
        sec = tr.add_section()
        sec.set_range(-96, seq.get_playback_end() + 2)
    channels += [
        tr.get_sections()[0].get_all_channels()[0],
        tracks["ManualFocusDistance"].get_sections()[0].get_all_channels()[0],
    ]
    data = [
        (f, [x, y, z, 0, pitch, yaw, mm, focus])
        for f, (x, y, z, pitch, yaw, mm, focus) in poses
    ]
    for j, ch in enumerate(channels):
        constant(ch, float(data[0][1][j]))
        if len(set(row[j] for f, row in data)) > 1:
            for f, row in data:
                ch.add_key(
                    u.FrameNumber(f),
                    float(row[j]),
                    interpolation=u.MovieSceneKeyInterpolation.LINEAR,
                )
    b.save(seq)
    cfg = b.dup(F + "/MRQ_Wide", G + "/MRQ_" + job)
    out = cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
    out.output_directory = u.DirectoryPath(
        "{project_dir}/Saved/MovieRenders/Immersive/" + job
    )
    out.custom_start_frame, out.custom_end_frame = span
    b.save(cfg)
    (TEMP / (job + ".count")).write_text(str(span[1] - span[0]))
    print("CAMERA_SAVED", job, span, tracks.keys())


if __name__ == "__main__":
    assert b.LEVEL.load_level(F + "/L_Condenser04")
    sys.path.insert(0, str(HERE))
    from camera_path import START, END, MATCH, CANYON, flyby

    setup("UrbanCanyon", [(MATCH, CANYON)], (399, 409))
    setup(
        "ArchitecturalFlyby",
        [(f, flyby(f)) for f in range(START - 2, END + 3)],
        (START, END),
    )
