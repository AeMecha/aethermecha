"""Install only the Latch pickup. Keep Cinder's exterior and drone bindings."""

exec((__import__("pathlib").Path(__file__).resolve().parent / "start.py").read_text())
seq, actors = c.clone(G0 + "/Cinder", "Supper", "Supper", "Pickup")
world = b.EDITOR.get_editor_world()
with gzip.open(raw / "Carry.json.gz", "rt") as stream:
    data = json.load(stream)
stop = data["stop"]
seq.set_playback_end(stop)
seq.set_view_range_end(stop / 24)
seq.set_work_range_end(stop / 24)
for tr in list(seq.get_tracks()):
    if isinstance(tr, (u.MovieSceneCameraCutTrack, u.MovieSceneAudioTrack)):
        seq.remove_track(tr)
vis = {"Passing": [[0, True], [258, False]], "Locked": [[0, False], [258, True]]}
for name, row in data["objects"].items():
    ob = actors[name]
    k = track(ob)
    for typ in (u.MovieSceneVisibilityTrack, u.MovieSceneSkeletalAnimationTrack):
        for tr in k.find_tracks_by_type(typ):
            k.remove_track(tr)
    if name == "Ryder":
        actor_animation("Pickup", name, ob, k, data, stop)
    move(k, ob, name, row, vis, stop, None)


def lens(label, loc, target, mm):
    if label not in actors:
        return make_camera(seq, label, loc, target, mm)
    ob = actors[label]
    ob.set_actor_location_and_rotation(
        V(*loc), u.MathLibrary.find_look_at_rotation(V(*loc), V(*target)), False, True
    )
    cc = ob.get_cine_camera_component()
    cc.current_focal_length = mm
    fs = cc.focus_settings
    fs.manual_focus_distance = math.dist(loc, target)
    cc.focus_settings = fs
    return track(ob)


views = [
    (0, track(actors["Supper 01"])),
    (25, track(actors["Supper 02"])),
    (75, track(actors["Supper 03"])),
    (116, lens("Right side up", (-84, 551, 102), (0, 450, 104), 24.5)),
    (150, track(actors["Supper 05"])),
    (192, lens("One arm", (-265, 141, 131), (-105, 234, 120), 25)),
    (241, lens("Hold to close", (-249, 228, 130), (-196, 271, 115), 40)),
    (266, lens("Threshold", (-246, 66, 106), (-85, 285, 102), 24)),
    (295, lens("Last light", (70, 194, 17), (0, 363, 21), 38)),
    (319, lens("Home again", (-299, -15, 116), (-124, 84, 114), 28)),
]
ct = seq.add_track(u.MovieSceneCameraCutTrack)
for (start, k), end in zip(views, [i for i, _ in views[1:]] + [stop]):
    cut(seq, ct, k, start, end)
if "Sill spill" not in actors:
    light("Sill spill", (0, 401, 11), (-7, 269, 0), (1, 0.45, 0.145), 4.6, 103, 5, 280)
if (home / "Sound/Return.wav").exists():
    audio(seq, "Return", 0, 1)
c.save(seq)
for name, i, j in [("Return", 0, stop)]:
    setting("Pickup", name, j - i, 1280, 3, i)
    cfg = load(G + "/MRQ_" + name)
    cfg.find_setting_by_class(
        u.MoviePipelineOutputSetting
    ).output_directory = u.DirectoryPath(
        "{project_dir}/Saved/MovieRenders/Latch/" + name
    )
    b.save(cfg)
print("HOME_READY", G, stop)
