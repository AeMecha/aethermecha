"""Rebake the one animation shared by the three local review maps."""

exec((__import__("pathlib").Path(__file__).resolve().parent / "start.py").read_text())
seq, actors = c.clone(G0 + "/Cinder", "Supper", "Supper", "Pickup")
world = b.EDITOR.get_editor_world()
a = actors["Ryder"]
k = next(k for k in seq.get_bindings() if a in seq.locate_bound_objects(k, world))
for tr in k.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack):
    k.remove_track(tr)
with gzip.open(raw / "Carry.json.gz", "rt") as stream:
    data = json.load(stream)
actor_animation("Pickup", "Ryder", a, k, data, data["stop"])
c.save(seq)
print("HOME_READY", "refresh")
