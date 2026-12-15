"""Re-open the three worlds from disk. Never save the inspected maps."""

import sys, json, math
from pathlib import Path
import unreal as u

home = Path(__file__).resolve().parent
sys.path.insert(0, str(home.parent / "Meridian"))
from blocking import parts, cues, shots

g = "/Game/AetherMecha/Cinematics/RefluxCity/OffTheClock/Accord/"
report = {}
for name, count in parts.items():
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
        for key, take in [("Ryder", False), ("Ryder Accord", True)]:
            vis = (
                refs[key]
                .find_tracks_by_type(u.MovieSceneVisibilityTrack)[0]
                .get_sections()[0]
                .get_all_channels()[0]
            )
            assert [
                (k.get_time().frame_number.value, k.get_value()) for k in vis.get_keys()
            ] == [(-4, not take), (504, take), (561, not take)]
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
        for label in ["Jay", "Ryder", "Ryder Accord"]:
            anim = (
                refs[label]
                .find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0]
                .get_sections()[0]
                .params.animation
            )
            tr = actors[label].get_actor_transform()
            snapshots = {}
            for i in range(504, 561):
                pose = ae.get_anim_pose_at_time(anim, i / 24, options)
                bones = {}
                for bone in [
                    "J_Adj_L_FaceEye",
                    "J_Adj_R_FaceEye",
                    "J_Bip_C_Head",
                    "J_Bip_R_Hand",
                    "J_Bip_L_Hand",
                    "J_Bip_R_LowerArm",
                    "J_Bip_R_UpperArm",
                    "J_Bip_L_UpperArm",
                ]:
                    cur = ae.get_bone_pose(pose, bone, u.AnimPoseSpaces.WORLD)
                    ref = ae.get_ref_bone_pose(pose, bone, u.AnimPoseSpaces.WORLD)
                    bones[bone] = [
                        list(cur.translation.to_tuple()),
                        list(cur.rotation.to_tuple()),
                        list(ref.rotation.to_tuple()),
                    ]
                snapshots[i] = bones
            saved[label] = [
                list(tr.translation.to_tuple()),
                list(tr.rotation.to_tuple()),
                snapshots,
            ]
        (home / "EnginePoses.json").write_text(
            json.dumps(saved, separators=(",", ":")) + "\n"
        )
    else:
        # Compare every inserted receipt key against Aside, including pre-roll.
        original = u.load_asset(g.replace("/Accord/", "/Aside/") + "LS_" + name)
        label = str(refs["Receipt"].get_display_name())
        ref = next(
            k for k in original.get_bindings() if str(k.get_display_name()) == label
        )

        def fingerprint(k):
            return [
                (
                    tr.get_class().get_name(),
                    s.get_start_frame(),
                    s.get_end_frame(),
                    [
                        [
                            (key.get_time().frame_number.value, key.get_value())
                            for key in ch.get_keys()
                        ]
                        for ch in s.get_all_channels()
                    ],
                )
                for tr in k.get_tracks()
                for s in tr.get_sections()
            ]

        assert fingerprint(ref) == fingerprint(refs["Receipt"]) and fingerprint(ref)
        old = u.load_asset(g.replace("/Accord/", "/Meridian/") + "SM_RM_Receipt")
        current = actors["Receipt"].static_mesh_component.static_mesh
        assert [v.material_interface for v in old.static_materials] == [
            v.material_interface for v in current.static_materials
        ]
        print("HOME_READY", name, "receipt channels match", label)
    print("HOME_READY", name, rec["sounds"])
(home / "Reopened.json").write_text(json.dumps(report, indent=2))
reference = json.loads((home.parent / "Meridian" / "Reopened.json").read_text())
for name, rec in report.items():
    ref = reference[name]
    assert rec["gates"] == ref["gates"] and rec["bindings"] == ref["bindings"] + int(
        name == "Workshop"
    )
    assert rec["Jay"] == ref["Jay"]
    if name != "Workshop":
        assert rec["Ryder"] == ref["Ryder"]
    for key in ref["sounds"]:
        assert rec["sounds"][key] == ref["sounds"][key]
    extra = set(rec["sounds"]) - set(ref["sounds"])
    assert (
        extra
        == {"Workshop": set(), "Delivery": {"AlleyIn"}, "Supper": {"AlleyOut"}}[name]
    )
assert report["Delivery"]["sounds"]["AlleyIn"] == [326, round(118 / 24, 5), 1]
assert report["Supper"]["sounds"]["AlleyOut"] == [0, round(208 / 24, 5), 1]
approved = json.loads((home.parent / "Aside/Reopened.json").read_text())
for name, rec in report.items():
    for key in ["Ryder", "Jay", "sounds", "gates"]:
        assert rec[key] == approved[name][key]
print(
    "HOME_READY", "All three worlds reopened with their original cut ranges and audio."
)
