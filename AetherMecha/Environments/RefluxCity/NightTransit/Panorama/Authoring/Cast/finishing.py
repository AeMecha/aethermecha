import sys, json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stagekit import *


def cast_grade():
    mesh = load(G + "/SK_Ryder_Cast")
    slots = list(mesh.materials)
    assert not any(
        "Ryder_Rivets" in v["m"]
        for v in json.loads((HERE / "Ryder_revised.json").read_text())[
            "objects"
        ].values()
    )
    ear = b.asset(
        G,
        "MI_Cast_Ryder_Ear",
        u.MaterialInstanceConstant,
        u.MaterialInstanceConstantFactoryNew,
    )
    skin = load(G + "/M_Cast_Skin")
    M.set_material_instance_parent(ear, skin)
    M.set_material_instance_texture_parameter_value(
        ear, "Surface", load("/Engine/EngineResources/WhiteSquareTexture")
    )
    M.set_material_instance_vector_parameter_value(
        ear, "Tint", u.LinearColor(0.505, 0.216, 0.109, 1)
    )
    M.update_material_instance(ear)
    b.save(ear)
    special = [
        s for s in slots if str(s.material_slot_name) in ("Ryder_Ear", "Ryder_Rivets")
    ]
    assert len(special) == 1
    slot = special[0]
    slot.material_slot_name = "Ryder_Ear"
    slot.material_interface = ear
    mesh.materials = slots
    b.save(mesh)
    data = json.loads((HERE / "Unreal_revised.json").read_text())
    for d in data:
        if d["name"] == "Ryder":
            d["slots"] = [str(s.material_slot_name) for s in mesh.materials]
    (HERE / "Unreal_revised.json").write_text(json.dumps(data, indent=1))
    # Keep the profile without a white scatter fringe on the lips or ear.
    M.get_material_property_input_node(skin, b.PROP.MP_OPACITY).r = 0.989
    M.recompile_material(skin)
    b.save(skin)
    for n, tint in [
        ("Ryder_Face", (0.87, 0.804, 0.767)),
        ("Ryder_Skin", (0.848, 0.787, 0.772)),
        ("JayRef_Face", (0.81, 0.76, 0.765)),
        ("JayRef_Skin", (0.83, 0.795, 0.772)),
    ]:
        m = load(G + "/MI_Cast_" + n)
        M.set_material_instance_vector_parameter_value(
            m, "Tint", u.LinearColor(*tint, 1)
        )
        M.update_material_instance(m)
        b.save(m)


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
        assert mesh == load(G + "/SK_" + name + "_Cast")
        clip = (
            k.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0]
            .get_sections()[0]
            .params.animation
        )
        assert clip == load(BASE + "/A_" + name + "_Warmth")
        shapes = [str(n) for n in mesh.get_all_morph_target_names()]
        source = json.loads((HERE / "Unreal_sources.json").read_text())[name]
        assert (
            sorted(source["morphs"]) == sorted(shapes)
            and source["skeleton"] == mesh.skeleton.get_path_name()
        )
        item = info[name] = {"motion": clip.get_path_name(), "curves": {}, "travel": {}}
        for suffix in [
            "MTH_A",
            "MTH_I",
            "MTH_U",
            "MTH_E",
            "MTH_O",
            "MTH_Up",
            "EYE_Close",
            "BRW_Fun",
            "BRW_Sorrow",
        ]:
            ts, vs = u.AnimationLibrary.get_float_keys(
                clip, next(q for q in shapes if q.endswith("Fcl_" + suffix))
            )
            v = [a for t, a in zip(ts, vs) if 716 <= round(24 * t) < 922]
            item["curves"][suffix] = [len(v), round(min(v), 4), round(max(v), 4)]
        ae = u.AnimPoseExtensions
        poses = [
            ae.get_anim_pose_at_time(clip, f / 24, u.AnimPoseEvaluationOptions())
            for f in range(716, 922, 3)
        ]
        for bone in [
            "J_Bip_C_Head",
            "J_Bip_C_Hips",
            "J_Bip_L_Shoulder",
            "J_Bip_R_UpperArm",
            "J_Bip_C_Neck",
        ]:
            tr = [ae.get_bone_pose(p, bone, u.AnimPoseSpaces.WORLD) for p in poses]
            item["travel"][bone] = {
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
    (HERE / "Validation.json").write_text(json.dumps(info, indent=2))
    print("WARMTH_READY checked", info["bindings"])


cast_grade()
validate()
