"""Repoint each copied possessable by its original actor path. Labels are not unique."""

from pathlib import Path
import gc, json
import unreal as u

here = Path(__file__).resolve().parent
R = "/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape"
G = R + "/Nightglass"
E = u.EditorAssetLibrary
A = u.get_editor_subsystem(u.EditorActorSubsystem)
W = u.get_editor_subsystem(u.UnrealEditorSubsystem)
L = u.get_editor_subsystem(u.LevelEditorSubsystem)


def sections(seq):
    for tr in seq.get_tracks():
        if isinstance(tr, u.MovieSceneSubTrack):
            yield from tr.get_sections()


def resolve(seq):
    world = W.get_editor_world()
    data = {}
    for b in seq.get_bindings():
        if b.get_parent().is_valid():
            continue
        objs = seq.locate_bound_objects(b, world)
        assert len(objs) == 1, (seq.get_name(), b.get_name(), objs)
        data[b.get_id().export_text()] = objs[0].get_name()
    return data


def bind():
    assert L.load_level(R + "/L_Reflux_PumpExchange")
    original = E.load_asset(R + "/Edit/LS_LockNine_Standalone")
    paths = {
        s.get_sequence().get_name(): s.get_sequence().get_path_name().split(".")[0]
        for s in sections(original)
    }
    expected = {}
    for n, path in paths.items():
        expected[n] = resolve(E.load_asset(path))
        print("ACTORS", n, len(expected[n]))
    assert L.load_level(G + "/L_Exchange")
    world = W.get_editor_world()
    master = E.load_asset(G + "/LS_LockNine")
    actors = {a.get_name(): a for a in A.get_all_level_actors()}
    copies = {}
    for n, src in paths.items():
        dst = G + "/Performance/" + n
        if E.does_asset_exist(dst):
            copies[n] = E.load_asset(dst)
            assert sorted(resolve(copies[n]).values()) == sorted(expected[n].values())
            continue
        q = E.duplicate_asset(src, dst)
        assert q, src
        cuts = [
            s
            for t in q.find_tracks_by_type(u.MovieSceneCameraCutTrack)
            for s in t.get_sections()
        ]
        refs = {s.get_camera_binding_id().export_text(): [] for s in cuts}
        for s in cuts:
            refs[s.get_camera_binding_id().export_text()].append(s)
        for b in q.get_bindings():
            if b.get_parent().is_valid():
                continue
            key = expected[n][b.get_id().export_text()]
            actor = actors[key]
            c = q.add_possessable(actor)
            c.set_name(b.get_name())
            c.set_display_name(b.get_display_name())
            if isinstance(actor, u.CameraActor):
                for s in refs.pop(q.get_binding_id(b).export_text(), []):
                    s.set_camera_binding_id(q.get_binding_id(c))
            b.move_binding_contents(c)
            b.remove()
        assert not refs, (n, list(refs)[:3])
        assert sorted(resolve(q).values()) == sorted(expected[n].values()), n
        print("ROOTS OK", n)
        bad = [
            b.get_name()
            for b in q.get_bindings()
            if not q.locate_bound_objects(b, world)
        ]
        assert not bad, (n, len(bad), bad[:6])
        assert E.save_loaded_asset(q, False)
        copies[n] = q
        print("BOUND", n, len(expected[n]))
    for sec in sections(master):
        n = sec.get_sequence().get_name()
        if n in copies:
            sec.set_sequence(copies[n])
    assert E.save_loaded_asset(master, False)
    (here / "BindingIndex.json").write_text(
        json.dumps({k: sorted(v.values()) for k, v in expected.items()}, indent=1)
        + "\n"
    )


bind()
gc.collect()
u.SystemLibrary.collect_garbage()
print("NINE_READY binding")
