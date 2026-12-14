"""Layer the rehearsal on linked copies. Do not modify any source animation or Skeleton."""

import sys, gzip, struct, json, math
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stagekit import *
from acting import offset, qmul, transit
from beats import expression, body, mark


def quat(v, q, base):
    d = (0.0, 0.0, 0.0, 1.0)
    for i, r in enumerate(q):
        p = [0.0, 0.0, 0.0, math.cos(math.radians(r) / 2)]
        p[i] = math.sin(math.radians(r) / 2)
        d = qmul(p, d)
    inv = tuple(-x for x in base[:3]) + (base[-1],)
    k = qmul(v, qmul(inv, qmul(d, base)))
    n = math.sqrt(sum(x * x for x in k))
    return u.Quat(*(x / n for x in k))


def bones(ctl, name):
    who = name == "Jay"
    bg = name == "Neoma"
    path = (
        transit / "Source" / (name + "_Transit_bind.json")
        if not who
        else transit.parent / "DreamsTunnel/Source/joints.json"
    )
    ref = json.loads(path.read_text())
    ref = ref.get("ref", ref)
    with gzip.open(
        transit
        / "Source"
        / (name + ("_Transit" if bg else "_TrainExchange") + ".motion.gz")
    ) as f:
        h = json.loads(f.read(struct.unpack("<I", f.read(4))[0]))
        for bone in h["bones"]:
            rows = f.read(h["frames"] * 28)
            eye = "Eye" in bone
            if bg and not (eye or bone.endswith(("Head", "Neck"))):
                continue
            if not bg:
                ctl.add_bone_curve(bone, False)
            keys = list(struct.iter_unpack("<7f", rows))
            base = ref[bone][2][3:7]
            frames = range(721 if bg else 1221)
            pos = []
            rots = []
            for frame in frames:
                t = frame if bg else c.remap(min(frame, 1219), c.new, c.old)
                j = int(t)
                v = [
                    x + (y - x) * (t - j)
                    for x, y in zip(keys[j], keys[min(j + 1, len(keys) - 1)])
                ]
                if bg:
                    # Standing rider catches a passing window, then lets her chin settle.
                    q = (
                        mark(frame, 71, 79, 125, 138)
                        if eye
                        else mark(frame, 76, 107, 126, 164)
                    )
                    s = 0.38 if bone.endswith("Neck") else 1.0 if eye else 0.62
                    a = (
                        s * (q * 2.3 - 5.6 * mark(frame, 148, 177, 197, 230)),
                        0,
                        s * q * (5 if eye else 14),
                    )
                else:
                    w = mark(frame, 708, 716, 921, 930)
                    accented = eye or bone.endswith(("Head", "Neck", "Chest"))
                    accentfinger = (
                        bone.endswith(("Index1", "Middle1", "Ring1", "Little1"))
                        and ("_R_" if who else "_L_") in bone
                    )
                    baseq = (
                        offset(frame, bone, who)
                        if eye or bone.endswith("Head") or accentfinger
                        else (0.0,) * 3
                    )
                    a = (
                        [x + w * y for x, y in zip(baseq, body(frame, bone, who))]
                        if accented
                        else baseq
                    )
                pos.append(V(*v[:3]))
                rots.append(quat(v[3:], a, base))
            assert ctl.set_bone_track_keys(
                bone, pos, rots, [V(1, 1, 1)] * len(frames), False
            )


def curve(control, a, name, values):
    ident = u.AnimationCurveIdentifier()
    ident.set_curve_identifier(name, u.RawCurveTrackTypes.RCT_FLOAT)
    if not u.AnimationLibrary.does_curve_exist(a, name, u.RawCurveTrackTypes.RCT_FLOAT):
        assert control.add_curve(ident, 4, False)
    data = [
        u.RichCurveKey(
            time=f / 24, value=x, interp_mode=u.RichCurveInterpMode.RCIM_LINEAR
        )
        for f, x in enumerate(values)
    ]
    control.set_curve_keys(ident, data, False)


def faces(ctrl, src, a, sk, who):
    shapes = list(map(str, sk.skeletal_mesh_asset.get_all_morph_target_names()))
    scores = [expression(i, who == "Jay") for i in range(1220)]
    for k in scores[0]:
        n = next(x for x in shapes if x.endswith("Fcl_" + k))
        old = [0.0] * 1220
        if u.AnimationLibrary.does_curve_exist(src, n, u.RawCurveTrackTypes.RCT_FLOAT):
            t, v = u.AnimationLibrary.get_float_keys(src, n)
            for ts, x in zip(t, v):
                old[round(ts * 24)] = x
        vs = [
            x + (s[k] - x) * mark(i, 711, 716, 921, 928)
            for i, (x, s) in enumerate(zip(old, scores))
        ]
        curve(ctrl, a, n, vs)


def replace(label, a):
    actors[label].skeletal_mesh_component.set_animation(a)
    sec = (
        c.binding(seq, label)
        .find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0]
        .get_sections()[0]
    )
    p = sec.params
    p.animation = a
    sec.params = p


def install(name, label):
    foreground = name in SEATS
    src = load(
        BASE + "/A_" + name + "_Warmth" if foreground else c.N + "/A_Neoma_Local"
    )
    if not foreground:
        a = b.dup(src.get_path_name(), G + "/A_" + name + "_KiKi")
    sk = actors[label].skeletal_mesh_component
    if foreground:
        sk.set_skeletal_mesh_asset(load(G + "/SK_" + name + "_KiKi"))
        mesh = sk.skeletal_mesh_asset
        shared = load(PRE + "/SK_" + name + "_Cast").skeleton
        local = b.dup(shared.get_path_name(), G + "/Rig_" + name)
        assert shared != local
        for k in map(str, mesh.get_all_morph_target_names()):
            if not local.get_curve_meta_data_morph_target(k):
                local.add_curve_meta_data(k)
                local.set_curve_meta_data_morph_target(k, True)
        if not local.compatible_skeletons:
            local.add_compatible_skeleton(shared)
        b.save(local)
        mesh.skeleton = local
        b.save(mesh)
        fac = u.AnimSequenceFactory()
        fac.target_skeleton = local
        a = b.asset(G, "A_" + name + "_Acting", u.AnimSequence, lambda: fac)
        sk.set_editor_property("override_materials", [])
        sk.set_forced_lod(1)
    assert sk.skeletal_mesh_asset.skeleton == a.get_editor_property("skeleton")
    ctrl = a.controller
    ctrl.open_bracket("KiKi rehearsal", False)
    try:
        if foreground:
            ctrl.remove_all_bone_tracks(False)
            ctrl.set_frame_rate(u.FrameRate(120, 1), False)
            ctrl.set_number_of_frames(u.FrameNumber(120), False)
            ctrl.set_frame_rate(u.FrameRate(24, 1), False)
            ctrl.set_number_of_frames(u.FrameNumber(1220), False)
        bones(ctrl, name)
        if foreground:
            faces(ctrl, src, a, sk, name)
    finally:
        ctrl.close_bracket(False)
    b.save(a)
    replace(label, a)
    print("LOADED", name, a.get_play_length())


def rest():
    # The seated worker releases the last of a head turn and lets the chin fall.
    name = "Harlan"
    label = name + " / off shift"
    s = (
        c.binding(seq, label)
        .find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0]
        .get_sections()[0]
    )
    a = b.dup(s.params.animation.get_path_name(), G + "/A_Harlan_Rest")
    path = transit.parent / "OpeningDream/Source"
    ref = json.loads((path / "Platform_miner_pose.json").read_text())
    with gzip.open(path / "AzureGate/Wait_Harlan.json.gz", "rt") as stream:
        table = json.load(stream)
    ctl = a.controller
    ctl.open_bracket("Seat behind Jay", False)
    try:
        n = "Bip01-Head"
        v = table[n]
        qs = []
        for i, row in enumerate(v):
            t = mark(i, 81, 117, 146, 187)
            qs.append(quat(row[3:], (-7 * t, 3 * t, -8 * t), ref[n][2][3:7]))
        assert ctl.set_bone_track_keys(
            n, [V(*p[:3]) for p in v], qs, [V(*ref[n][4])] * len(v), False
        )
    finally:
        ctl.close_bracket(False)
    b.save(a)
    replace(label, a)


seq, actors = c.clone(PRE, "Coach", "Coach", "Coach")
for name, label in SEATS.items():
    install(name, label)
install("Neoma", "Neoma / by the vestibule rail")
rest()
actors["Jay / hair under beanie"].get_component_by_class(u.GroomComponent).set_material(
    0, load(G + "/M_CapFibers")
)
seq.set_playback_start(716)
seq.set_playback_end(922)
setup("Coach", "Lines", 716, 922, 1600, 5)
setup("Coach", "PairPath", 826, 827, 2560, 40)
setup("Coach", "ReactionPath", 786, 787, 2240, 32)
c.save(seq)
