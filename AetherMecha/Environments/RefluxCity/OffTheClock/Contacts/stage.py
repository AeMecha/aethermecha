import sys, json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from workshop import *
from states import props, N, end, shots, duration


def stuff():
    mats = {
        k: load(RAIL + "/MI_" + k)
        for k in "Wool Welt Twine Hull Spare Frame Bottle Lacquer Tread".split()
    }
    mats.update(
        {k: load(RAIL + "/M_" + k) for k in "Stop Milk Mint Ember Pearl Pilot".split()}
    )
    mats["Rubber"] = load(b.P + "/Condenser04/Finishes/MI_Gasket")
    mats["Timber"] = load(G0 + "/MI_Timber")
    mats["Ink"] = load(G0 + "/Residence/MI_Ink")
    for key, tint, r in [
        ("Kraft", (0.58, 0.317, 0.13), 0.54),
        ("Pulp", (0.74, 0.49, 0.262), 0.53),
        ("Grease", (0.374, 0.168, 0.054), 0.36),
        ("Brick", (0.43, 0.042, 0.019), 0.46),
        ("Dough", (0.79, 0.421, 0.146), 0.52),
        ("Toast", (0.549, 0.19, 0.034), 0.4),
        ("Char", (0.132, 0.033, 0.008), 0.54),
        ("Salami", (0.565, 0.042, 0.013), 0.28),
        ("Tomato", (0.47, 0.026, 0.004), 0.36),
        ("Melt", (0.977, 0.566, 0.127), 0.305),
        ("Mozza", (0.92, 0.42, 0.049), 0.3),
        ("Butter", (0.96, 0.732, 0.336), 0.28),
        ("RedFat", (0.925, 0.334, 0.127), 0.28),
        ("Onion", (0.57, 0.25, 0.176), 0.28),
        ("Pepper", (0.049, 0.23, 0.013), 0.294),
        ("Olive", (0.04, 0.014, 0.012), 0.27),
    ]:
        m = b.dup(G0 + "/MI_Cloth", G + "/MI_" + key)
        M.set_material_instance_vector_parameter_value(m, "Albedo", b.COLOR(*tint, 1))
        for param, val in [
            ("Repeat", 4.6),
            ("Minimum roughness", r),
            ("Metal", 0.0),
            ("Roughness spread", 0.14),
            ("Relief scale", 0.14),
        ]:
            M.set_material_instance_scalar_parameter_value(m, param, val)
        M.update_material_instance(m)
        b.save(m)
        mats[key] = m
    exec(
        'for n in ("Focus","Spin"):'
        + geo_code.split('for n in ("Console", "Bench"):')[1].split(
            "    assert all(mats"
        )[0],
        globals(),
        locals(),
    )
    return mats


def smoke():
    m = b.dup(b.P + "/M_CondenserExhaust", G + "/M_CoilSmoke")
    field = M.get_material_property_input_node(m, P.MP_EMISSIVE_COLOR)
    noise = (
        (pano / "stack_steam.ush")
        .read_text()
        .split("struct Steam {")[1]
        .split("float3 source=")[0]
    )
    field.set_editor_property(
        "code",
        (root / "whorl.ush").read_text().replace("__NOISE__", "struct Steam {" + noise),
    )
    assert M.connect_material_expressions(
        b.expr(m, u.MaterialExpressionTime, -750, -600), "", field, "T"
    )
    assert M.connect_material_expressions(
        b.expr(m, u.MaterialExpressionConstant, -750, 670, r=10000.0),
        "",
        field,
        "OpaqueDepth",
    )
    M.recompile_material(m)
    b.save(m)
    return m


def create():
    seq, actors = c.clone(G, "Preflight", "Preflight", "Contacts")
    assert (
        b.EDITOR.get_editor_world().get_path_name().split(".")[0] == G + "/L_Contacts"
    )
    for t in list(seq.get_tracks()):
        seq.remove_track(t)
    for binding in list(seq.get_bindings()):
        if not binding.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack):
            binding.remove()
    for name, a in list(actors.items()):
        if "ContactTest" in map(str, a.tags) or isinstance(a, u.CineCameraActor):
            A.destroy_actor(a)
            actors.pop(name)
    mats = stuff()
    items = json.loads((root / "Parts.json").read_text())
    rigging(b, u, G, mats, [n[6:] for n in items])

    def mark(a):
        a.tags = ["ContactTest"]
        return a

    for src, dst in [
        ("ServiceTable", "Supper"),
        ("ServiceSketch", "BenchRepairs"),
        ("TestStand", "SwingTray"),
        ("Deck", "DeskLife"),
    ]:
        actors[dst].static_mesh_component.set_static_mesh(load(G + "/SM_RM_" + src))
    for src, dst in [("Focus", "Console"), ("Spin", "Bench")]:
        actors[dst].static_mesh_component.set_material(0, mats[src])
    # All keyed actors have a usable pose even outside editor playback.
    # Hold isolated stills. Sample the roll at 1/8 frame to keep the
    # rotating hub and the retained load registered through MRQ sub-samples.
    times = (
        list(range(N)) + [N + i / 8 for i in range(25 * 8)] + list(range(N + 25, end))
    )
    data = [props(f) for f in times]
    for key, pose in data[5].items():
        if key.startswith("Shutter"):
            a = actors[key]
        elif key == "Wisp":
            a = mark(
                geo(
                    "Wisp",
                    "/Engine/BasicShapes/Cube",
                    [100 * x for x in pose[:3]],
                    scale=pose[6:],
                    folder="Contact tests",
                )
            )
            a.static_mesh_component.set_material(0, smoke())
            a.static_mesh_component.set_cast_shadow(False)
        else:
            n = "Impeller" if key.startswith("Fan ") else key
            a = mark(
                geo(
                    key,
                    G + "/SM_RM_" + n,
                    [100 * x for x in pose[:3]],
                    folder="Contact tests",
                )
            )
            a.set_actor_rotation(R(roll=pose[3], pitch=pose[4], yaw=pose[5]), False)
        k = seq.add_possessable(a)
        sec = k.add_track(u.MovieScene3DTransformTrack).add_section()
        sec.set_range(-4, end + 3)
        for j, ch in enumerate(sec.get_all_channels()):
            values = [
                float(1 if j >= len(pose) else rec[key][j] * (100 if j < 3 else 1))
                for rec in data
            ]
            ch.set_default(values[5])
            if len(set(values)) > 1:
                for f, val in enumerate(values):
                    if f > 0 and f < end - 1 and val == values[f - 1] == values[f + 1]:
                        continue
                    time = times[f]
                    # Never interpolate a wrapped Euler angle across a pole. The housing
                    # changes state with the asymmetric bumper on the first post-strike key.
                    jump = (
                        key.startswith("Fan ")
                        and f < len(values) - 1
                        and (
                            abs(val - values[f + 1]) > 60
                            or time < N + 13 <= times[f + 1]
                        )
                    )
                    interp = (
                        u.MovieSceneKeyInterpolation.CONSTANT
                        if time < N or jump
                        else u.MovieSceneKeyInterpolation.LINEAR
                    )
                    ch.add_key(
                        u.FrameNumber(int(time)),
                        val,
                        float(time - int(time)),
                        interpolation=interp,
                    )
        if key in ["Receipt", "Fleet", "Bruised", "Wisp"]:
            tr = k.add_track(u.MovieSceneVisibilityTrack)
            s = tr.add_section()
            s.set_range(-4, end + 3)
            ch = s.get_all_channels()[0]
            ch.set_default(True)
            for f, v in [
                (0, False),
                (4, True),
                (N, False),
                (N + dict(Receipt=33, Wisp=27).get(key, 13), True),
            ]:
                ch.add_key(u.FrameNumber(f), not v if key == "Fleet" else v)
            a.set_actor_hidden_in_game(key == "Fleet")
    # Keep the transient in the playable sequence as well as the encoded proof.
    cue = G + "/SW_FoldImpact"
    if not b.E.does_asset_exist(cue):
        task = u.AssetImportTask()
        task.filename = str(root / "Source" / "SW_FoldImpact.wav")
        task.destination_name = "SW_FoldImpact"
        task.destination_path = G
        task.automated = task.save = True
        b.TOOLS.import_asset_tasks([task])
    sound = load(cue)
    sound.set_sound_asset_compression_type(u.SoundAssetCompressionType.PCM)
    sound.set_editor_property(
        "loading_behavior", u.SoundWaveLoadingBehavior.FORCE_INLINE
    )
    b.save(sound)
    assert abs(sound.duration - 3.0) < 0.001
    track = seq.add_track(u.MovieSceneAudioTrack)
    track.set_display_name("Shutter contact")
    s = track.add_section()
    s.set_sound(sound)
    s.set_range(N + 12, N + 12 + 72)
    held(seq, end)
    seq.set_view_range_end(end / 24)
    seq.set_work_range_end(end / 24)
    track = seq.add_track(u.MovieSceneCameraCutTrack)
    for i, (name, p, t, mm) in enumerate(shots):
        cut(seq, track, make_camera(seq, "Proof / " + name, p, t, mm), i, i + 1)
    for start, finish, name, p, t, mm in [
        (0, 18, "Contact", (173, 483, 117), (0, 449, 114), 29),
        (18, 51, "Skid", (102, 390, 36), (0, 476, 30), 26),
        (51, duration, "Receipt", (-27, 346, 45), (0, 477, 24), 36),
    ]:
        cut(
            seq,
            track,
            make_camera(seq, "Test / " + name, p, t, mm),
            N + start,
            N + finish,
        )
    for nm, p, t, col, power, w, h, d in [
        (
            "Exterior door rail",
            (-29, 391, 222),
            (0, 457, 51),
            (0.35, 0.65, 0.82),
            35,
            73,
            12,
            360,
        ),
        (
            "Charging dock",
            (76, 528, 91),
            (0, 470, 34),
            (0.43, 0.71, 0.76),
            8,
            14,
            42,
            209,
        ),
        (
            "Reflected shelf task light",
            (-185, -141, 167),
            (-177, -76, 44),
            (0.75, 0.84, 0.83),
            7,
            45,
            19,
            186,
        ),
    ]:
        light(nm, p, t, col, power, w, h, d)
        mark(next(o for o in A.get_all_level_actors() if o.get_actor_label() == nm))
    c.save(seq)
    for job, w, s in [
        ("Layout", 1280, 3),
        ("ProofPath", 1440, 10),
        ("PropsPath", 2560, 64),
    ]:
        setting("Contacts", job, N, w, s)
    setting("Contacts", "Impact", duration, 1280, 2, start=N)
    print("HOME_READY", end, len(seq.get_bindings()))


create()
