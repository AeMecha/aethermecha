"""Read-only check of the experimental sequences in their original world."""

from pathlib import Path
import sys, json

sys.path.insert(0, str(Path(__file__).resolve().parent))
from camera import b, u, G, F, SOURCE, TEMP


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
        if str(parent.get_display_name()) == SOURCE:
            continue
        for tr in k.get_tracks():
            for sec in tr.get_sections():
                bindings.append(
                    [obj.get_name(), str(k.get_display_name()), section(tr, sec)]
                )
    return sorted(master, key=str), sorted(bindings, key=str)


assert b.LEVEL.load_level(F + "/L_Condenser04")
world = b.EDITOR.get_editor_world()
reference = snapshot(F + "/LS_Condenser04", world)
for name in ("UrbanCanyon", "ArchitecturalFlyby"):
    actual = snapshot(G + "/LS_" + name, world)
    assert actual == reference, name
result = dict(
    master=[s[:4] for s in reference[0]],
    noncamera_sections_matched_per_sequence=len(reference[1]),
)
(TEMP / "sequence.json").write_text(json.dumps(result, indent=2))
print("IMMERSIVE_SEQUENCE_CHECK", len(reference[1]))
