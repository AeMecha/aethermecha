"""Uncut alternate angles on squeeze, load, tap and follow-through."""

exec((__import__("pathlib").Path(__file__).resolve().parent / "start.py").read_text())
seq, actors = c.clone(G, "Pickup", "Pickup", "Witness")
for tr in seq.find_tracks_by_type(u.MovieSceneCameraCutTrack):
    seq.remove_track(tr)
ct = seq.add_track(u.MovieSceneCameraCutTrack)
for label, origin, target, lens, first, end in [
    ("Long edge", (-110, 498, 93), (0, 467, 75), 24, 0, 150),
    ("Sill", (-103, 240, 84), (-5, 311, 105), 23, 150, 201),
    ("Palm", (-253, 190, 103), (-180, 235, 114), 25, 201, 273),
    ("Walk", (-206, -56, 137), (-119, 135, 123), 32, 273, 360),
]:
    cut(seq, ct, make_camera(seq, label, origin, target, lens), first, end)
c.save(seq)
setting("Witness", "Profile", 222, 960, 2, 100)
cfg = load(G + "/MRQ_Profile")
cfg.find_setting_by_class(
    u.MoviePipelineOutputSetting
).output_directory = u.DirectoryPath(
    "{project_dir}/Saved/MovieRenders/Threshold/Profile"
)
b.save(cfg)
print("HOME_READY", "Profile")
