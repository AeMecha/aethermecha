"""Reopen the independent map and sample the saved UE animation at 24 Hz."""

import sys, json, math
from pathlib import Path
import unreal as u

home = Path(__file__).resolve().parent
sys.path.insert(0, str(home.parent / "Meridian"))
from blocking import parts, cues, shots

g = "/Game/AetherMecha/Cinematics/RefluxCity/OffTheClock/Tact/"
report = {}
for name, count in [("Workshop", parts["Workshop"])]:
    assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(g + "L_" + name)
    seq = u.load_asset(g + "LS_" + name)
    assert (
        seq.get_playback_start() == 0
        and seq.get_playback_end() == count
        and seq.get_display_rate().numerator == 24 * seq.get_display_rate().denominator
    )
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    actors = {
        a.get_actor_label(): a
        for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
    }
    if name != "Workshop":
        assert (
            actors["Receipt"]
            .static_mesh_component.static_mesh.get_path_name()
            .startswith(g + "SM_RM_Receipt.")
        )
    else:
        mesh = actors["Ryder Accord"].skeletal_mesh_component.skeletal_mesh_asset
        assert (
            mesh.get_name() == "SK_Ryder_Accord"
            and len(mesh.get_all_morph_target_names()) == 79
        )
    hair = actors["Jay full hair"]
    assert (
        hair.get_component_by_class(u.GroomComponent)
        .get_editor_property("groom_asset")
        .get_name()
        == "GR_Jay_LayeredSweep"
    )
    assert (
        hair.get_attach_parent_actor() == actors["Jay"]
        and str(hair.get_attach_parent_socket_name()) == "J_Bip_C_Head"
    )
    assert (
        actors["On the table"].static_mesh_component.static_mesh.get_name()
        == "SM_RM_OffDuty"
    )
    assert (
        hair.get_component_by_class(u.GroomComponent).get_material(0).get_name()
        == "M_HoneyOak"
    )
    refs = {}
    for k in seq.get_bindings():
        who = seq.locate_bound_objects(k, world)
        assert len(who) == 1, str(k.get_display_name())
        label = who[0].get_actor_label()
        assert label not in refs, label
        refs[label] = k
    gates = sorted(
        [s.get_start_frame(), s.get_end_frame()]
        for s in seq.find_tracks_by_type(u.MovieSceneCameraCutTrack)[0].get_sections()
    )
    frames = [round(x[0] * 24) for x in shots[name]] + [count]
    assert gates == [list(x) for x in zip(frames, frames[1:])]
    sounds = {}
    for tr in seq.find_tracks_by_type(u.MovieSceneAudioTrack):
        (sec,) = tr.get_sections()
        sound = sec.get_sound()
        sounds[sound.get_name()[3:]] = [
            sec.get_start_frame(),
            round(sound.duration, 5),
            round(sec.get_all_channels()[0].get_default(), 4),
        ]
    for tag, start, gain in cues(name):
        f, sec, v = sounds[tag]
        assert f == start and abs(v - gain) < 0.0001 and f + sec * 24 <= count + 0.01, (
            tag,
            f,
            sec,
            v,
        )
    rec = report[name] = dict(bindings=len(refs), gates=gates, sounds=sounds)
    if name == "Workshop":
        for key, expected in {
            "Bench": [(-4, True)],
            "BenchIdle": [(-4, False)],
            "Ryder": [(-4, True), (218, False), (469, True), (504, False), (561, True)],
            "Ryder Accord": [(-4, False), (504, True), (561, False)],
            "Ryder Tact": [(-4, False), (218, True), (469, False)],
        }.items():
            vis = (
                refs[key]
                .find_tracks_by_type(u.MovieSceneVisibilityTrack)[0]
                .get_sections()[0]
                .get_all_channels()[0]
            )
            assert [
                (k.get_time().frame_number.value, k.get_value()) for k in vis.get_keys()
            ] == expected
        assert (
            actors["Ryder"].skeletal_mesh_component.skeletal_mesh_asset.get_name()
            == "SK_Ryder_KiKi"
        )
        assert (
            mesh.skeleton
            == actors["Ryder"].skeletal_mesh_component.skeletal_mesh_asset.skeleton
        )
        cam = actors["Workshop 11"].get_cine_camera_component()
        assert (
            abs(cam.current_focal_length - 38.5) < 1e-4
            and abs(cam.current_aperture - 4.5) < 1e-4
        )
    for a in ["Jay", "Ryder"] + (["Ryder Accord"] if name == "Workshop" else []):
        (section,) = (
            refs[a]
            .find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0]
            .get_sections()
        )
        anim = section.params.animation
        version = (
            "Accord"
            if a == "Ryder Accord"
            else ("Aside" if (name, a) == ("Workshop", "Ryder") else "Meridian")
        )
        assert f"/OffTheClock/{version}/" in anim.get_path_name()
        assert (
            anim.get_name() == "A_" + a.split()[0] + "_" + name
            and abs(anim.get_play_length() - count / 24) < 0.001
        )
        names = actors[
            a
        ].skeletal_mesh_component.skeletal_mesh_asset.get_all_morph_target_names()
        rec[a] = {}
        for shape in ["MTH_A", "Act_Jaw", "EYE_Close", "Act_CornerL"] + (
            [
                "Act_Breath",
                "Act_ChinEase",
                "Act_LowerLidL",
                "Act_LowerLidR",
                "Act_BrowReleaseL",
                "Act_BrowReleaseR",
                "Act_Sleeve00",
                "Act_Sleeve03",
                "Act_Sleeve08",
            ]
            if name == "Workshop" and a == "Ryder Accord"
            else []
        ):
            key = next(x for x in names if str(x).endswith("Fcl_" + shape))
            times, values = u.AnimationLibrary.get_float_keys(anim, key)
            assert max(values) > 0.025, (name, a, shape)
            rec[a][shape] = [len(times), round(max(values), 3)]
    if name == "Workshop":
        # Read the saved animation's component-space pose, independent of the authoring code.
        ae = u.AnimPoseExtensions
        options = u.AnimPoseEvaluationOptions()
        saved = {}
        for label in ["Ryder Tact"]:
            anim = (
                refs[label]
                .find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0]
                .get_sections()[0]
                .params.animation
            )
            tr = actors[label].get_actor_transform()
            assert "/Tact/A_Ryder_Workshop." in anim.get_path_name()
            targets = actors[
                label
            ].skeletal_mesh_component.skeletal_mesh_asset.get_all_morph_target_names()
            assert len(targets) == 88
            for j in range(24):
                shape = next(
                    k for k in targets if str(k).endswith("Act_Tact%02d" % j)
                )
                times, values = u.AnimationLibrary.get_float_keys(anim, shape)
                assert max(values) > 0.1
            snapshots = {}
            for i in range(216, 504):
                pose = ae.get_anim_pose_at_time(anim, i / 24, options)
                bones = {}
                for side in "LR":
                    for post in ["Shoulder", "UpperArm", "LowerArm", "Hand"] + [
                        finger + str(j)
                        for finger in ("Thumb", "Index", "Middle", "Ring", "Little")
                        for j in (1, 2, 3)
                    ]:
                        bone = "J_Bip_" + side + "_" + post
                        cur = ae.get_bone_pose(pose, bone, u.AnimPoseSpaces.WORLD)
                        bones[bone] = [
                            list(cur.translation.to_tuple()),
                            list(cur.rotation.to_tuple()),
                            list(cur.scale3d.to_tuple()),
                        ]
                snapshots[i] = bones
            (
                Path(
                    "/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/Tact"
                )
                / "World.json"
            ).write_text(json.dumps(snapshots))
    approved = json.loads((home.parent / "Accord/Reopened.json").read_text())[
        "Workshop"
    ]
    approved["bindings"] += 1
    assert rec == approved, (rec, approved)
    with __import__("gzip").open(
        "/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/Tact/Ryder.json.gz",
        "rt",
    ) as stream:
        score = json.load(stream)
    for label, data in score["objects"].items():
        (sec,) = (
            refs[label]
            .find_tracks_by_type(u.MovieScene3DTransformTrack)[0]
            .get_sections()
        )
        for j, ch in enumerate(sec.get_all_channels()[:6]):
            if not ch.get_keys():
                assert all(abs(ch.get_default() - r[j]) < 0.0001 for r in data)
            else:
                for key in ch.get_keys():
                    frame = key.get_time().frame_number.value
                    assert abs(key.get_value() - data[frame][j]) < 0.0001
    print(
        "HOME_READY",
        "Saved Workshop and Accord reaction verified, camera cuts and sound tracks match.",
    )
