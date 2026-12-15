"""Reopen the two maps independently, check binding targets and compare saved poses."""

import unreal as u
from pathlib import Path
import gzip, json, math

here = Path(__file__).resolve().parent
scratch = Path("/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/AfterHours")
data = json.loads(gzip.decompress((here.parent / "Source/Ryder.json.gz").read_bytes()))
r = "/Game/AetherMecha/Cinematics/RefluxCity/"
b = r + "RyderBar/"
c = r + "SensualPrime/"
g = b + "AfterHours/"
load = u.EditorAssetLibrary.load_asset
L = u.get_editor_subsystem(u.LevelEditorSubsystem)
W = u.get_editor_subsystem(u.UnrealEditorSubsystem)
A = u.get_editor_subsystem(u.EditorActorSubsystem)


def read_set(level, main, action):
    assert L.load_level(level)
    world = W.get_editor_world()
    details = []
    for path in [main, action]:
        seq = load(path)
        bound = {}
        moves = {}
        perf = {}
        for bind in seq.get_bindings():
            targets = sorted(
                o.get_path_name().split(":")[-1]
                for o in seq.locate_bound_objects(bind, world)
            )
            assert targets, bind.get_display_name()
            bound[bind.get_id().export_text()] = targets
            for tr in bind.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack):
                for section in tr.get_sections():
                    p = section.params
                    if p.animation:
                        n = p.animation.get_name()
                        perf[bind.get_id().export_text(), section.get_start_frame()] = (
                            section.get_end_frame(),
                            p.start_frame_offset.value,
                            p.play_rate.export_text(),
                            "Ryder"
                            if n in ("A_Ryder_AzureCloud", "A_Ryder_Rail")
                            else n,
                        )
            if path == action:
                for tr in bind.find_tracks_by_type(u.MovieScene3DTransformTrack):
                    for sec in tr.get_sections():
                        moves[bind.get_id().export_text(), sec.get_start_frame()] = [
                            [
                                (k.get_time().frame_number.value, k.get_value())
                                for k in ch.get_keys()
                            ]
                            for ch in sec.get_all_channels()
                        ]
        cuts = sorted(
            (
                s.get_start_frame(),
                s.get_end_frame(),
                str(s.get_camera_binding_id().export_text()),
            )
            for tr in seq.find_tracks_by_type(u.MovieSceneCameraCutTrack)
            for s in tr.get_sections()
        )
        audio = sorted(
            (s.get_start_frame(), s.get_end_frame(), s.get_sound().get_name())
            for tr in seq.find_tracks_by_type(u.MovieSceneAudioTrack)
            for s in tr.get_sections()
            if s.get_sound()
        )
        details.append((bound, moves, cuts, audio, perf))
    return details


def compare():
    before = read_set(
        c + "L_TheRuby_SensualPrime",
        c + "Edit/LS_SensualPrime",
        b + "Edit/LS_Ryder_AzureCloud",
    )
    after = read_set(g + "L_Rail", g + "LS_Rail", g + "LS_Rail_Action")
    for aa, bb in zip(before, after):
        print("RAIL_MATCH", [(len(x), len(y), x == y) for x, y in zip(aa, bb)])
        assert aa == bb
    assert load(g + "LS_Rail").find_tracks_by_type(u.MovieSceneSubTrack)[
        0
    ].get_sections()[0].get_sequence() == load(g + "LS_Rail_Action")
    actors = A.get_all_level_actors()
    ry = next(o for o in actors if o.get_actor_label() == "Azure Cloud | Ryder")
    mesh = ry.skeletal_mesh_component.skeletal_mesh_asset
    action = load(g + "LS_Rail_Action")
    actor_binding = next(
        bind
        for bind in action.get_bindings()
        if ry in action.locate_bound_objects(bind, W.get_editor_world())
    )
    assert actor_binding.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[
        0
    ].get_sections()[0].params.animation == load(g + "A_Ryder_Rail")
    parent = load(g + "LS_Rail")
    assert (parent.get_playback_start(), parent.get_playback_end()) == (2112, 2452)
    assert not any(
        s.get_start_frame() >= 2452 and s.is_active()
        for bind in parent.get_bindings()
        for t in bind.find_tracks_by_type(u.MovieSceneVisibilityTrack)
        for s in t.get_sections()
    )
    water = {}
    for bind in action.get_bindings():
        name = str(bind.get_display_name())
        if name.startswith("Azure Cloud | Cordial | "):
            section = bind.find_tracks_by_type(u.MovieSceneVisibilityTrack)[
                0
            ].get_sections()[0]
            ch = section.get_all_channels()[0]
            assert (section.get_start_frame(), section.get_end_frame()) == (0, 340)
            water[name.split(" | ")[-1]] = [
                (k.get_time().frame_number.value, k.get_value()) for k in ch.get_keys()
            ]
    assert water == {
        "free jet": [(0, False), (134, True), (209, False)],
        "filling and meniscus": [(0, False), (139, True), (210, False)],
    }
    assert mesh.get_name() == "SK_Ryder_Accord"
    old = load(b + "Performance/A_Ryder_AzureCloud")
    new = load(g + "A_Ryder_Rail")
    for suffix in data["face"]:

        def keys(anim, m):
            k = next(
                n for n in m.get_all_morph_target_names() if str(n).endswith(suffix)
            )
            return [list(x) for x in u.AnimationLibrary.get_float_keys(anim, k)]

        a = keys(old, load("/Game/AetherMecha/Characters/Ryder/SK_Ryder"))
        z = keys(new, mesh)
        assert a[0] and a == z, suffix
    ae = u.AnimPoseExtensions
    opts = u.AnimPoseEvaluationOptions()
    errors = [0.0, 0.0, 0.0]
    for i in range(341):
        poses = [ae.get_anim_pose_at_time(a, i / 24, opts) for a in [old, new]]
        for name in data["tracks"]:
            x, y = [ae.get_bone_pose(p, name, u.AnimPoseSpaces.WORLD) for p in poses]
            q, w = x.rotation.to_tuple(), y.rotation.to_tuple()
            err = min(math.dist(q, w), math.dist(q, [-v for v in w]))
            errs = [
                math.dist(x.translation.to_tuple(), y.translation.to_tuple()),
                math.degrees(4 * math.asin(err / 2)),
                math.dist(x.scale3d.to_tuple(), y.scale3d.to_tuple()),
            ]
            errors = list(map(max, errors, errs))
    print("RAIL_DELTAS", errors)
    assert max(errors) < 0.001
    report = {
        "actors_per_sequence": [len(x[0]) for x in after],
        "local_transform_tracks": len(after[1][1]),
        "local_cut_ranges": [s[:2] for s in after[1][2]],
        "local_audio": after[1][3],
        "liquid_visibility": water,
        "poses": 341,
        "bones": len(data["tracks"]),
        "matched_facial_curves": list(data["face"]),
        "max_error_cm_degrees_scale": errors,
    }
    (scratch / "match.json").write_text(json.dumps(report, indent=2))
    return report


result = compare()
import gc

# Release editor subsystem wrappers before the embedded interpreter tears down.
A = W = L = load = None
gc.collect()
print("RAIL_READY", result)
