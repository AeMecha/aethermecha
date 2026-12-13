"""Read-only check of the experimental sequence against both original sequences."""

from pathlib import Path
import sys, json

sys.path.insert(0, str(Path(__file__).resolve().parent))
from integrate import b, u, G, F, SOURCE, raw, OFFSET, FIRST, LAST, rotor, label, art


def value(v):
    return v.export_text() if hasattr(v, "export_text") else str(v)


def snapshot(path, world):
    seq = u.load_asset(path)
    master = []
    bindings = []

    def section(tr, s):
        rec = [tr.get_class().get_name(), s.get_start_frame(), s.get_end_frame()]
        if isinstance(tr, u.MovieSceneAudioTrack):
            rec.append(s.get_sound().get_path_name())
        if isinstance(tr, u.MovieSceneMediaTrack):
            rec.extend(
                [
                    s.media_texture.get_path_name(),
                    s.media_source.get_path_name(),
                    s.looping,
                ]
            )
        if isinstance(tr, u.MovieSceneCameraCutTrack):
            camera = seq.find_binding_by_id(
                s.get_camera_binding_id().get_editor_property("guid")
            )
            rec.append(seq.locate_bound_objects(camera, world)[0].get_actor_label())
        for c in s.get_all_channels():
            if (
                not hasattr(c, "get_keys")
                or not hasattr(c, "has_default")
                or c.get_class().get_name() == "MovieSceneScriptingObjectPathChannel"
            ):
                continue
            rec.append(
                [
                    value(c.get_default()) if c.has_default() else None,
                    [
                        [k.get_time().frame_number.value, value(k.get_value())]
                        for k in c.get_keys()
                    ],
                ]
            )
        return rec

    for tr in seq.get_tracks():
        master.extend(section(tr, s) for s in tr.get_sections())
    for k in seq.get_bindings():
        parent = k.get_parent() if k.get_parent().is_valid() else k
        obj = seq.locate_bound_objects(parent, world)[0]
        if str(parent.get_display_name()).startswith("PH09 "):
            assert obj.get_actor_label() == "PH09 Running impeller"
            track = k.find_tracks_by_type(u.MovieScene3DTransformTrack)[0]
            channel = track.get_sections()[0].get_all_channels()[4]
            values = {
                key.get_time().frame_number.value: key.get_value()
                for key in channel.get_keys()
            }
            for f in range(FIRST - 1, LAST + 2):
                assert abs(values[f] - rotor(f)) < 1.0e-4
            continue
        if str(parent.get_display_name()) == SOURCE:
            continue
        for tr in k.get_tracks():
            if isinstance(tr, u.MovieSceneSkeletalAnimationTrack):
                assert path == G + "/LS_Passage"
                continue
            for sec in tr.get_sections():
                bindings.append(
                    [obj.get_name(), str(k.get_display_name()), section(tr, sec)]
                )
    return sorted(master, key=str), sorted(bindings, key=str)


assert b.LEVEL.load_level(F + "/L_Condenser04")
world = b.EDITOR.get_editor_world()
reference = snapshot(F + "/LS_Condenser04", world)
assert b.LEVEL.load_level(G + "/L_Passage")
world = b.EDITOR.get_editor_world()
actual = snapshot(G + "/LS_Passage", world)
assert actual[0] == reference[0], "Master section mismatch"
assert actual[1] == reference[1], "Motion or actor binding mismatch"
cut = u.load_asset(G + "/LS_Passage")
assert (cut.get_playback_start(), cut.get_playback_end()) == (FIRST, LAST + 1)
assert (
    sum(str(k.get_display_name()).startswith("PH09 ") for k in cut.get_bindings()) == 1
)
parts = [
    a.static_mesh_component.static_mesh.get_name()
    for a in b.ACTORS.get_all_level_actors()
    if str(a.get_folder_path()) == label and isinstance(a, u.StaticMeshActor)
]
assert sorted(k for k in parts if k.startswith("SM_PH_")) == sorted(
    json.loads((art / "Assembly.json").read_text())
)


def rides(take, shift):
    return {
        str(k.get_display_name()): (
            s.get_start_frame() + shift,
            s.get_end_frame() + shift,
            s.params.export_text(),
        )
        for k in take.get_bindings()
        for tr in k.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)
        for s in tr.get_sections()
    }


riders = rides(cut, OFFSET)
interior = u.load_asset(b.P.rsplit("/", 1)[0] + "/LS_Jay_NightTransit")
before = rides(interior, 0)
assert len(riders) == 7
for name, rec in riders.items():
    assert before[name] == rec, name
result = dict(
    confirmed_passenger_clips=list(riders),
    master=[s[:4] for s in reference[0]],
    matched_inherited_noncamera_sections=len(reference[1]),
    shot_meshes=parts,
    verified_rotor_frames=LAST - FIRST + 1,
    upper_line=[FIRST, LAST],
)
(raw / "sequence.json").write_text(json.dumps(result, indent=2))
print("PASSAGE_CHECK_OK", len(reference[1]), parts)
