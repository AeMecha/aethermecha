"""Small performance accents layered on the original, conformed carriage take."""

import math, gzip, json, struct
from pathlib import Path
from common import (
    u,
    b,
    N,
    G,
    remap,
    new,
    old,
    transform,
    binding,
    key,
    lens,
    rail,
    smooth,
    constant,
    V,
)

transit = Path(__file__).resolve().parents[3]


def mark(f, on, settle, leave, end):
    return smooth((f - on) / (settle - on)) * smooth((end - f) / (end - leave))


def accent(f, jay):
    # Close, settle, open. The lids don't inherit the slow-down of the torso track.
    closes = (
        [29, 129, 213, 327, 472, 548, 696, 883, 994, 1117]
        if jay
        else [58, 176, 275, 407, 537, 657, 755, 870, 993, 1072, 1161]
    )
    blink = sum(
        0.992 * math.exp(-(((f - n) / (1.25 if f < n else 1.85)) ** 2)) for n in closes
    )
    if jay:
        smile = (
            0.14 * mark(f, 263, 280, 290, 316)
            + 0.245 * mark(f, 478, 530, 582, 631)
            + 0.20 * mark(f, 756, 810, 831, 872)
        )
        worry = (
            0.10
            + 0.14 * mark(f, 15, 57, 126, 186)
            + 0.18 * mark(f, 1047, 1112, 1190, 1219)
        )
    else:
        smile = (
            0.16 * mark(f, 248, 265, 301, 346)
            + 0.24 * mark(f, 431, 472, 538, 588)
            + 0.23 * mark(f, 620, 649, 729, 792)
            + 0.15 * mark(f, 818, 857, 884, 923)
        )
        worry = 0.064 + 0.047 * mark(f, 961, 1009, 1131, 1215)
    return dict(
        EYE_Close=blink,
        EYE_Fun=0.49 * smile * (1 - blink),
        MTH_Up=smile,
        BRW_Fun=0.51 * smile,
        BRW_Sorrow=worry * (1 - 3 * smile),
    )


def qmul(a, b):
    x, y, z, w = a
    X, Y, Z, W = b
    return (
        w * X + x * W + y * Z - z * Y,
        w * Y - x * Z + y * W + z * X,
        w * Z + x * Y - y * X + z * W,
        w * W - x * X - y * Y - z * Z,
    )


def offset(f, bone, jay):
    if "Eye" in bone:
        yaw = (
            2.8 * mark(f, 44, 48, 81, 86)
            - 4.7 * mark(f, 163, 168, 198, 213)
            + 3.6 * mark(f, 308, 312, 369, 379)
            - 3.6 * mark(f, 476, 481, 597, 615)
            + 4.1 * mark(f, 1103, 1108, 1142, 1153)
            if jay
            else 3.4 * mark(f, 136, 141, 212, 234)
            - 2.8 * mark(f, 386, 392, 446, 458)
            + 3.8 * mark(f, 592, 597, 755, 763)
            - 3.4 * mark(f, 918, 925, 971, 982)
        )
        return (0, 0, yaw)
    if bone.endswith("Head"):
        nod = (
            1.8 * mark(f, 186, 197, 202, 224)
            - 1.25 * mark(f, 536, 545, 547, 559)
            - 1.3 * mark(f, 1112, 1144, 1182, 1208)
            if jay
            else -1.6 * mark(f, 246, 257, 259, 280)
            + 1.35 * mark(f, 655, 670, 688, 711)
            - 1.2 * mark(f, 844, 862, 874, 900)
        )
        return (nod, 0, 0)
    delay = next(
        i * 1.6
        for i, s in enumerate(("Index", "Middle", "Ring", "Little"))
        if s in bone
    )
    f -= delay
    curl = (
        3 * mark(f, 52, 89, 125, 151) + 4 * mark(f, 1059, 1128, 1194, 1219)
        if jay
        else -4 * mark(f, 663, 680, 716, 736) + 3 * mark(f, 950, 975, 1014, 1042)
    )
    return (0, curl * (1 if "_L_" in bone else -1), 0)


def perform(seq, actors, who, label):
    jay = who == "Jay"
    a = b.dup(
        N + "/RecordedExchange/A_" + who + "_TrainExchange_Recorded",
        G + "/A_" + who + "_Warmth",
    )
    mesh = actors[label].skeletal_mesh_component
    shapes = list(map(str, mesh.skeletal_mesh_asset.get_all_morph_target_names()))
    control = a.controller
    pose = json.loads(
        (
            transit / "Source/Ryder_Transit_bind.json"
            if not jay
            else transit.parent / "DreamsTunnel/Source/joints.json"
        ).read_text()
    )
    pose = pose.get("ref", pose)
    control.open_bracket("Carriage listening pass", False)
    frames = range(new[-1] + 1)
    try:
        with gzip.open(transit / "Source" / (who + "_TrainExchange.motion.gz")) as fp:
            h = json.loads(fp.read(struct.unpack("<I", fp.read(4))[0]))
            for bone in h["bones"]:
                raw = fp.read(h["frames"] * 28)
                if not (
                    "Eye" in bone
                    or bone.endswith("Head")
                    or (
                        bone.endswith(("Index1", "Middle1", "Ring1", "Little1"))
                        and ("_R_" if jay else "_L_") in bone
                    )
                ):
                    continue
                keys = list(struct.iter_unpack("<7f", raw))
                base = pose[bone][2][3:7]
                inv = tuple(-x for x in base[:3]) + (base[-1],)
                pos = []
                rots = []
                for f in frames:
                    t = remap(f, new, old)
                    l = int(t)
                    p = keys[l]
                    r = keys[min(l + 1, len(keys) - 1)]
                    v = [x + (y - x) * (t - l) for x, y in zip(p, r)]
                    pos.append(V(*v[:3]))
                    # One-axis delta in character bind space, independent of bone orientation.
                    d = [math.radians(x) * 0.5 for x in offset(f, bone, jay)]
                    add = tuple(math.sin(x) for x in d) + (math.cos(sum(d)),)
                    q = qmul(v[3:], qmul(inv, qmul(add, base)))
                    n = math.sqrt(sum(x * x for x in q))
                    rots.append(u.Quat(*(x / n for x in q)))
                assert control.set_bone_track_keys(
                    bone, pos, rots, [V(1, 1, 1)] * len(frames), False
                )
        values = [accent(i, jay) for i in frames]
        for tag in values[0]:
            name = next(n for n in shapes if n.endswith("Fcl_" + tag))
            ident = u.AnimationCurveIdentifier()
            ident.set_curve_identifier(name, u.RawCurveTrackTypes.RCT_FLOAT)
            if not u.AnimationLibrary.does_curve_exist(
                a, name, u.RawCurveTrackTypes.RCT_FLOAT
            ):
                control.add_curve(ident, 4, False)
            control.set_curve_keys(
                ident,
                [
                    u.RichCurveKey(
                        time=f / 24,
                        value=row[tag],
                        interp_mode=u.RichCurveInterpMode.RCIM_LINEAR,
                    )
                    for f, row in enumerate(values)
                ],
                False,
            )
    finally:
        control.close_bracket(False)
    b.save(a)
    mesh.set_animation(a)
    s = (
        binding(seq, label)
        .find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0]
        .get_sections()[0]
    )
    p = s.params
    p.animation = a
    s.params = p


def treat(seq, actors):
    for who, label in [
        ("Jay", "Jay / observation seat"),
        ("Ryder", "Ryder / aisle seat"),
    ]:
        perform(seq, actors, who, label)
    shadow = b.dup(N + "/M_LowerLine_WindowShadow", G + "/M_GirderShadow")
    node = b.M.get_material_property_input_node(shadow, b.PROP.MP_EMISSIVE_COLOR)
    node.set_editor_property(
        "code",
        """
float x=P.x-(340.*Sec+37.*sin(.13*Sec));
float h=P.z+.23*x+.13*P.y+6.5*sin(Sec*.72)+3.*sin(Sec*.37);
return 1.-.37*(1.-smoothstep(1.4,10.6,abs(h-210.)));
""",
    )
    b.M.recompile_material(shadow)
    b.save(shadow)
    for name in [
        "Jay / warm eyelight",
        "Ryder / aisle brass kicker",
        "Jay / window edge",
        "Ryder / window book light",
        "Jay / blue carriage practical",
        "Jay / passing sign",
    ]:
        actors[name].light_component.set_light_function_material(shadow)
    for name, lo, hi, p0, p1, aim, mm, stop in [
        (
            "01 / wheels above the ward",
            0,
            63,
            (107, -33, 221),
            (102, -17, 221),
            (-43, 44, 212),
            36,
            3.7,
        ),
        (
            "02b / a voice from the aisle",
            170,
            270,
            (113, 16, 224),
            (107, 25, 222),
            (-42, 50, 214),
            38,
            3.6,
        ),
        (
            "05b / rider in the next bay",
            798,
            882,
            (98, 10, 220),
            (91, 18, 219),
            (-43, 50, 214),
            39,
            3.6,
        ),
    ]:
        comp = actors[name].get_cine_camera_component()
        comp.current_focal_length = mm
        comp.current_aperture = stop
        k = binding(seq, name)
        channels = transform(k).get_all_channels()[:6] + [
            lens(seq, k)["ManualFocusDistance"]
        ]
        for ch in channels:
            constant(ch, 0)
        for f in range(lo, hi + 1):
            x, z = rail(f)
            e = smooth((f - lo) / (hi - lo))
            p = [a + (d - a) * e for a, d in zip(p0, p1)]
            r = u.MathLibrary.find_look_at_rotation(V(*p), V(*aim))
            for ch, v in zip(
                channels,
                (x + p[0], p[1], p[2] + 0.8 * z, 0, r.pitch, r.yaw, math.dist(p, aim)),
            ):
                key(ch, f, v)
