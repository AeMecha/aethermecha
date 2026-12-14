import sys, json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stagekit import *


from beats import expression


def validate():
    assert b.LEVEL.load_level(G + "/L_Coach")
    seq = load(G + "/LS_Coach")
    world = b.EDITOR.get_editor_world()
    missing = [
        str(k.get_display_name())
        for k in seq.get_bindings()
        if not seq.locate_bound_objects(k, world)
    ]
    assert not missing, missing
    info = {
        "bindings": len(seq.get_bindings()),
        "cuts": sorted(
            [s.get_start_frame(), s.get_end_frame()]
            for s in seq.find_tracks_by_type(u.MovieSceneCameraCutTrack)[
                0
            ].get_sections()
        ),
    }
    assert (
        info
        == json.loads((HERE.parent / "Warmth/Inspection.json").read_text())["Coach"]
    )
    for name, label in SEATS.items():
        k = c.binding(seq, label)
        mesh = seq.locate_bound_objects(k, world)[
            0
        ].skeletal_mesh_component.skeletal_mesh_asset
        assert mesh == load(G + "/SK_" + name + "_KiKi")
        clip = (
            k.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0]
            .get_sections()[0]
            .params.animation
        )
        assert clip == load(G + "/A_" + name + "_Acting")
        shapes = [str(n) for n in mesh.get_all_morph_target_names()]
        source = json.loads((HERE.parent / "Cast/Unreal_sources.json").read_text())[
            name
        ]
        assert set(source["morphs"]) < set(shapes) and len(shapes) == 64
        assert (
            mesh.skeleton
            == load(G + "/Rig_" + name)
            == clip.get_editor_property("skeleton")
        )
        assert all(mesh.skeleton.get_curve_meta_data_morph_target(n) for n in shapes)
        original = load(source["skeleton"])
        assert original == load(PRE + "/SK_" + name + "_Cast").skeleton
        assert all(
            not original.get_curve_meta_data_morph_target(n)
            for n in set(shapes) - set(source["morphs"])
        )
        item = info[name] = {
            "motion": clip.get_path_name(),
            "rig": mesh.skeleton.get_path_name(),
            "legacyShapes": len(source["morphs"]),
            "allShapes": len(shapes),
            "curves": {},
            "travel": {},
        }
        for suffix in expression(716, name == "Jay"):
            ts, vs = u.AnimationLibrary.get_float_keys(
                clip, next(q for q in shapes if q.endswith("Fcl_" + suffix))
            )
            v = {round(t * 24): a for t, a in zip(ts, vs) if 716 <= round(24 * t) < 922}
            err = max(
                abs(v[f] - expression(f, name == "Jay")[suffix])
                for f in range(716, 922)
            )
            assert err < 1e-4, (suffix, err)
            item["curves"][suffix] = [
                len(v),
                round(min(v.values()), 4),
                round(max(v.values()), 4),
                round(err, 8),
            ]
        ae = u.AnimPoseExtensions
        poses = [
            ae.get_anim_pose_at_time(clip, f / 24, u.AnimPoseEvaluationOptions())
            for f in range(716, 922)
        ]
        for bone in [
            "J_Bip_C_Head",
            "J_Bip_C_Hips",
            "J_Bip_L_Shoulder",
            "J_Bip_R_UpperArm",
            "J_Bip_C_Neck",
            "J_Bip_L_Hand",
            "J_Bip_R_Hand",
            "J_Adj_L_FaceEye",
            "J_Adj_R_FaceEye",
        ]:
            tr = [ae.get_bone_pose(p, bone, u.AnimPoseSpaces.WORLD) for p in poses]
            item["travel"][bone] = {
                "maxDeltaCm": round(
                    max(
                        math.dist(
                            [getattr(t.translation, k) for k in "xyz"],
                            [getattr(r.translation, k) for k in "xyz"],
                        )
                        for t, r in zip(tr, tr[1:])
                    ),
                    4,
                ),
                "positionRangeCm": [
                    round(max(a) - min(a), 3)
                    for a in zip(
                        *[
                            (t.translation.x, t.translation.y, t.translation.z)
                            for t in tr
                        ]
                    )
                ],
                "angleFromStartDeg": round(
                    max(
                        2
                        * math.degrees(
                            math.acos(
                                min(
                                    1.0,
                                    abs(
                                        sum(
                                            getattr(t.rotation, i)
                                            * getattr(tr[0].rotation, i)
                                            for i in "xyzw"
                                        )
                                    ),
                                )
                            )
                        )
                        for t in tr
                    ),
                    3,
                ),
            }
    info["range"] = [seq.get_playback_start(), seq.get_playback_end()]
    assert info["range"] == [716, 922]
    for label, asset in [
        ("Neoma / by the vestibule rail", "A_Neoma_KiKi"),
        ("Harlan / off shift", "A_Harlan_Rest"),
    ]:
        k = c.binding(seq, label)
        assert k.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[
            0
        ].get_sections()[0].params.animation == load(G + "/" + asset)
        info[label] = asset
    (HERE / "Validation.json").write_text(json.dumps(info, indent=2))
    print("WARMTH_READY checked", info["bindings"])


validate()
