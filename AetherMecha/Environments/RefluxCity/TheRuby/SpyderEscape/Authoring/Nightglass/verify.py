"""Compare the saved Nightglass stage and every performed camera angle with the original."""

from pathlib import Path
import gc, json
import unreal as u

here = Path(__file__).resolve().parent
E = u.EditorAssetLibrary
R = "/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape"
G = R + "/Nightglass"


def signature(q):
    cuts = {}
    for tr in q.get_tracks():
        if isinstance(tr, u.MovieSceneSubTrack):
            for s in tr.get_sections():
                n = s.get_sequence().get_name()
                if n != "LS_Practicals":
                    cuts[s.get_start_frame(), s.get_end_frame(), n] = (
                        s.parameters.start_frame_offset.value
                    )
        if isinstance(tr, u.MovieSceneAudioTrack):
            for s in tr.get_sections():
                cuts[
                    s.get_start_frame(),
                    s.get_end_frame(),
                    s.get_sound().get_path_name(),
                ] = None
    return cuts


def cams(q):
    lookup = {
        q.get_binding_id(b).export_text(): b.get_name()
        for b in q.get_bindings()
        if not b.get_parent().is_valid()
    }
    return sorted(
        [
            [
                s.get_start_frame(),
                s.get_end_frame(),
                lookup[s.get_camera_binding_id().export_text()],
            ]
            for tr in q.find_tracks_by_type(u.MovieSceneCameraCutTrack)
            for s in tr.get_sections()
        ]
    )


def check():
    assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(G + "/L_Exchange")
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    master = E.load_asset(G + "/LS_LockNine")
    source = E.load_asset(R + "/Edit/LS_LockNine_Standalone")
    expected = json.loads((here / "BindingIndex.json").read_text())
    assert signature(master) == signature(source)
    assert master.get_playback_end() == 1705
    report = {}
    stock = {
        s.get_sequence().get_name(): s.get_sequence()
        for t in source.get_tracks()
        if isinstance(t, u.MovieSceneSubTrack)
        for s in t.get_sections()
    }
    for tr in master.get_tracks():
        if not isinstance(tr, u.MovieSceneSubTrack):
            continue
        for s in tr.get_sections():
            q = s.get_sequence()
            n = q.get_name()
            if n in report:
                continue
            assert q.get_path_name().startswith(G + "/")
            bindings = q.get_bindings()
            objects = [q.locate_bound_objects(b, world) for b in bindings]
            bad = [b.get_name() for b, objs in zip(bindings, objects) if len(objs) != 1]
            assert not bad, (n, len(bad), bad[:5])
            if n != "LS_Practicals":
                assert (
                    sorted(
                        o[0].get_name()
                        for o, b in zip(objects, bindings)
                        if not b.get_parent().is_valid()
                    )
                    == expected[n]
                )
                assert cams(stock[n]) == cams(q), n
                assert len(stock[n].get_bindings()) == len(bindings)
            report[n] = dict(resolved=len(bindings), cameras=cams(q))
    assert len(report) == 14
    (here / "Checked.json").write_text(json.dumps(report, indent=2) + "\n")


check()
gc.collect()
u.SystemLibrary.collect_garbage()
print("NINE_READY verified")
