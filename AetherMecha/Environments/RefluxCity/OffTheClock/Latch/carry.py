"""Ryder at the sill, 24 Hz, world centimetres. Continuation of Cinder."""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "Purchase"))
from contacts import *
import stroke

save = p.scratch.parent / "Latch"
N = p.N = 985
stop = 360
f = stroke.f = np.arange(N)
p.t = f / 24
p.part = "Supper"
p.approach()
# Retain the original pickup and approach. Extend the walking solve to stop at the wall switch.
src = Path(p.__file__).read_text()
src = src[src.index("def dinner_props():") : src.index("def make(name):")]
i = src.index("(8.06, 0, 258")
j = src.index("(41, -186", i)
src = (
    src[:i]
    + """(7.88, -3, 290, 155),
                (8.42, -44, 242, 101),
                (9.17, -125, 224, 72),
                (9.95, -175, 229.4, 12),
                (11.18, -175, 229.4, 12),
                (11.96, -166, 216, 124),
                (12.85, -146, 192, 191),
                (13.88, -119, 104, 178),
                (14.96, -130, 27, 165),
                (15.1, -131, 19, 165),
                (15.39, -186, -148, 0),
                (16.56, -186, -173, 0),
                """
    + src[j:]
)
src = (
    src.replace("240", "360").replace("239", "359").replace("[0, 359]", "[0, 245, 359]")
)
src = src.replace("seated = step(10.12, 11.32)", "seated = step(15.12,16.32)").replace(
    "11.38, 11.89", "16.38, 16.89"
)
src = src.replace(
    "    # Smooth through",
    """    if not jay and part=="Supper":
        rest=step(7.76,9.35)
        look=look*(1-rest)+rest*(9*beat(9.63,.42)+13*beat(11.84,.52)-7*beat(13.6,.55))
        lean=lean*(1-rest)+rest*(5+6*beat(10.57,.81))
        nod=nod*(1-rest)-rest*(6+18*wave(9.52,10.24,10.86,11.61))
        tilt=tilt*(1-rest)-rest*2.4*beat(10.74,.56)
    # Smooth through""",
)
src = (
    src.replace("12 * wave(11, 11.84, 12.68, 13.59)", "0 * t")
    .replace("- 1.67*step(10.91,11.39)", "- 0*t")
    .replace("- 1.87 * beat(11.37, 0.161)", "- 0*t")
)
# The supper insert would open the lid before the new return ends.
# Suppress that cue in this copy, including the hidden toppings.
assert "    lid = 104 * step(" in src
src = (
    src[: src.index("    lid = 104 * step(")]
    + "    lid = 0 * t\n"
    + src[src.index("    peel = step(") :]
)
exec(src, p.__dict__)
score = p.bake(False)
# Use the middle of each side wall as a moving handhold, then pivot
# the supported carton into the left arm. All children move in the same space.
old = p.obj["Carton"].copy()
zero = f * 0.0
one = 1.0 + zero
tuck = window(206, 242, 298, 348)
angle = 180 * (1 - ease(112, 148)) - 0.9 * pulse(150, 2)
before = p.heading * p.rot("x", -old[:, 3])
after = p.heading * p.rot("x", -angle)
center = p.rel(old[:, :3] + before.apply(p.xyz(0, 0, 2.56)))
center[:, 0] += tuck * 9 + 0.85 * pulse(130, 6) + 3 * window(228, 249, 270, 286)
center[:, 1] += 7.8 * pulse(130, 9) - 10 * tuck - 3.3 * window(217, 230, 274, 299)
center[:, 2] += (
    17 * window(195, 218, 312, 342)
    + 2 * pulse(261, 8)
    + 2.1 * pulse(130, 6)
    - 1.08 * pulse(151, 3)
)
cen = p.world(center)
cart = cen - after.apply(p.xyz(0, 0, 2.56))
props = ["Carton", "Seven", "Slice", "Fold", "Frill", "Stretch", "Crease", "Spill"]
for label in props:
    box = p.obj[label]
    box[:, :3] = cart + after.apply(before.inv().apply(box[:, :3] - old[:, :3]))
    box[:, 3] = angle
# give the lid a little compressibility in the hands
p.obj["Crease"] = np.c_[
    p.obj["Crease"],
    one,
    one,
    1 - 0.029 * window(89, 96, 112, 120) - 0.016 * pulse(149, 6),
]
push = window(252, 257, 259, 263)
p.obj["Release"][:, 1] += 0.31 * push


def hand(s):
    n = "J_Bip_" + s + "_"
    sg = 1 if s == "L" else -1
    w = n + "Hand"
    orig, q = p.fk(w)
    beforepose = {
        k: p.local(k)[1]
        for k in p.tracks
        if k.startswith(n) and any(d in k for d in p.digits)
    }
    # Stagger unloading. Thumb, then outer two fingers slide while the opposite grip turns.
    shift = 0 if s == "L" else -4
    closed = window(82, 97, 120 + shift, 130 + shift) + ease(131 + shift, 144 + shift)
    prep = window(197, 224, 306, 341) if s == "L" else window(231, 249, 280, 301)
    press = window(235, 255, 259, 281)
    p.articulate(
        p.orient,
        n,
        sg,
        p.t,
        [
            ("side" if s == "L" else "rest", one),
            ("release", press if s == "R" else zero),
        ],
        0.09 * pulse(258, 3),
    )
    for k, prev in beforepose.items():
        # The two grips come from the established supper rig.
        qs = R.from_quat(prev.as_quat()[np.where(f < 130, 110, 170)])
        contact = mix(prev, qs, ease(87, 98))
        if "Thumb" in k or "Little" in k or "Ring" in k:
            contact = mix(
                contact,
                p.local(k)[1]
                if sg == 1
                else R.from_quat(prev.as_quat()[0] * one[:, None]),
                0.59 * (1 - closed) * window(99, 111, 143, 158),
            )
        local(k, mix(contact, p.local(k)[1], prep))
    ref = mix(
        R.from_quat(q.as_quat()[105] * one[:, None]),
        R.from_quat(q.as_quat()[170] * one[:, None]),
        ease(116, 142),
    )
    bank = (
        path(
            (82, 0),
            (103, -7),
            (115, -19),
            (124, -3),
            (130, 3),
            (134, 6),
            (139, -15),
            (146, 0),
            (151, 3),
            (159, 0),
        )
        if s == "R"
        else path(
            (82, 0),
            (104, -8),
            (116, -14),
            (126, 0),
            (132, 3),
            (137, 4),
            (142, -8),
            (150, 1.5),
            (163, 0),
        )
    )
    Q = p.rot("x", bank)
    palm = Q * ref
    rib = p.xyz(sg * 18.75, -13.28, 1.0 - 1.86 * ease(99, 147))
    wrist = center + Q.apply(rib)
    acquire = ease(79, 92)
    wrist = p.blend(orig, wrist, acquire)
    palm = mix(q, palm, acquire)
    if s == "L":
        sup = p.rot("z", 116) * p.rot("y", -8) * p.rot("x", 178) * p.bind(w)
        palm = mix(palm, sup, prep)
        wrist = p.blend(
            wrist, center + p.xyz(6, -4.0, -7.3), window(208, 227, 308, 328)
        )
        wrist += p.xyz(
            8 * pulse(205, 5) + 8 * pulse(330, 6),
            0,
            -8.9 * window(198, 211, 214, 230) - 9 * window(303, 316, 329, 341),
        )
    else:
        sup = p.rot("z", -76) * p.rot("y", -6) * p.rot("x", 40) * p.bind(w)
        palm = mix(palm, sup, prep)
        p.replace(w, palm)
        want = p.rel(p.xyz(-199.8, 279.65 + 0.31 * push, 115.4)) - (
            p.fk(n + "Index3_end")[0] - p.fk(w)[0]
        )
        wrist = p.blend(wrist, want, press)
        wrist += p.xyz(
            -10 * window(227, 236, 239, 253) - 12 * window(263, 278, 292, 304),
            -3 * pulse(243, 5) - 1.9 * pulse(252, 2.8),
            -1.7 * pulse(269, 6),
        )
    top = n + "UpperArm"
    low = n + "LowerArm"
    retreat = {
        k: R.from_quat(np.asarray(score["bones"][n + k])[:, 3:])
        for k in ("UpperArm", "LowerArm", "Hand")
    }

    # Keep pole and pronation filtering independent of the unused
    # seated performance beyond the last rendered frame.
    def hold(x):
        x[stop:] = x[stop - 1]
        return x

    def solve():
        p.replace(w, palm)
        pole = p.xyz(sg * (0.71 + 0.13 * prep), -0.52, -0.87)
        pole = p.blend(pole, p.xyz(0.65, -1.6, -1.5), prep if sg == 1 else zero)
        pole = p.mechanics.elbow_plane(
            pole,
            hold(p.fk(top)[0].copy()),
            hold(wrist.copy()),
            hold(p.fk(n + "Middle1")[0] - p.fk(w)[0]),
            0.52 * acquire * (1 - prep),
        )
        p.ik(top, low, w, wrist, pole)

        def padded_fk(b):
            pos, rot = p.fk(b)
            return hold(pos.copy()), R.from_quat(hold(rot.as_quat()))

        p.mechanics.pronate(
            padded_fk, p.bind, p.replace, n, R.from_quat(hold(palm.as_quat()))
        )

    solve()
    frames = np.arange(78, stop)

    def samples():
        pts, gr, _ = skin(s, frames)
        points = np.einsum(
            "fij,fvj->fvi", after[frames].inv().as_matrix(), pts - cen[frames, None, :]
        )
        return pts, gr, points

    # Project palm pads back to the edge at the carton crossing using the
    # actual skinned surface. Alternate between side pressure and underside.
    for iteration in range(3):
        pts, gr, points = samples()
        pts0 = points[:, ~np.isin(gr, ["LowerArm", "UpperArm"])]
        dx = 16.45 - sg * pts0[:, :, 0]
        sides = np.min(
            np.array([16.42 - abs(pts0[:, :, 1]), 2.54 - abs(pts0[:, :, 2])]), axis=0
        )
        shiftout = np.max(np.where(sides > 0.035, dx, -10), axis=1)
        if sg == 1:
            under = ~np.isin(gr, ["UpperArm", "LowerArm"])
            bottom = points[:, under]
            dz = np.where(
                (abs(bottom[:, :, 0]) < 16.36) & (abs(bottom[:, :, 1]) < 16.36),
                bottom[:, :, 2] + 2.57,
                -20,
            ).max(1)
            wrist[frames, 2] -= gaussian_filter1d(
                dz.clip(-0.4, 4) * window(209, 215, 318, 326)[frames], 0.85
            )
            wrist[:, 2] += (
                center[:, 2]
                - 6.87
                - 0.14 * window(243, 263, 274, 295)
                - 0.3 * pulse(229, 4)
                - 0.16 * pulse(302, 3)
                - 0.47 * pulse(266, 3.2)
                + 0.235 * pulse(248, 4.3)
                + 0.235 * pulse(286, 4)
                - wrist[:, 2]
            ) * window(222, 229, 301, 309)
            weight = 1 - window(201, 208, 328, 336)
        else:
            weight = 1 - window(233, 238, 294, 302)
            dd = pts[:, gr == "Index3", 1].max(1) - 279.97 - 0.31 * push[frames]
            wrist[frames] -= (
                p.heading[frames]
                .inv()
                .apply(np.c_[dd * 0, dd * window(252, 256, 260, 265)[frames], dd * 0])
            )
        correction = (
            (
                shiftout.clip(-0.8, 4)
                + 0.56 * pulse(85, 2.2)[frames]
                + (
                    0.32 * pulse(132, 1.75)[frames]
                    if sg == 1
                    else 0.15 * pulse(128, 1.2)[frames]
                )
            )
            * weight[frames]
            * ease(78, 85)[frames]
        )
        wrist[frames, 0] += sg * gaussian_filter1d(correction, 1.0)
        solve()
    for k, prev in retreat.items():
        local(n + k, mix(prev, p.local(n + k)[1], ease(69, 83)))
    pts, gr, points = samples()
    d = (np.abs(points) - [16.45, 16.42, 2.54]).max(2)
    if sg == 1:
        for i in (216, 245, 298, 319):
            m = points[i - 78]
            print(
                i,
                "L arm",
                p.fk(low)[0][i],
                wrist[i],
                center[i],
                "local",
                m[d[i - 78].argmin()],
                "highest",
                m[
                    (abs(m[:, 0]) < 16.5) & (abs(m[:, 1]) < 16.5) & (gr == "LowerArm"),
                    2,
                ].max(initial=-30),
            )
    print(
        s, "worst inset mm", round(-10 * d.min(), 2), "frame", frames[d.min(1).argmin()]
    )
    np.save(save / (s + "clear.npy"), d.min(1))
    for label in np.unique(gr):
        errs = d[:, gr == label].min(1)
        if min(errs) < -0.27:
            print(label, frames[errs < -0.27], np.round(min(errs), 2))
    print(
        "flex",
        s,
        [
            (i, round(bend(s)[i]))
            for i in [
                85,
                95,
                112,
                120,
                128,
                132,
                138,
                146,
                175,
                218,
                244,
                257,
                285,
                317,
                344,
            ]
        ],
    )
    if s == "R":
        print(
            "pad contact",
            pts[179, gr == "Index3"][np.argmax(pts[179, gr == "Index3", 1])],
        )
    elbow = p.fk(low)[0]
    shoulder = p.fk(top)[0]
    print(s, "keyframes")
    for i in range(246, 267, 2):
        print(
            i,
            np.round(elbow[i], 1),
            np.round(wrist[i], 1),
            np.round(np.linalg.norm(shoulder[i] - wrist[i]), 1),
            np.round(pts[i - 78, gr == "Index3", 1].max(), 2),
        )
    return pts


if __name__ == "__main__":
    left = hand("L")
    right = hand("R")
    print(
        "nearest arm points cm",
        min(cKDTree(a).query(b)[0].min() for a, b in zip(left, right)),
    )
    for v in list(p.tracks.values()) + list(p.obj.values()):
        if len(v) > stop:
            v[stop] = v[stop - 1]
    props += ["Ryder", "Release", "Locked", "Passing"]
    for j in range(16):
        name = "Shutter %02d" % j
        props.append(name)
        opening = 1 - path(
            (260, 0),
            (266, 0.047),
            (292, 0.75),
            (300, 0.923),
            (307, 0.973),
            (311, 1),
            (313, 0.998),
            (315, 1),
        )
        opening[f >= 311] = [0, 0.002, 0.004, 0.001, 0] + [0] * (N - 316)
        for i, v in enumerate(opening.clip(0, 1)):
            x, y, z, r = p.mech.shutter(j, v)
            p.obj[name][i] = [100 * x, 100 * y, 100 * z, np.rad2deg(r), 0, 0]
    # Keep recorded speech, allowing the face to settle during the extra walk.
    curves = {}
    for k, row in score["curves"].items():
        vals = np.asarray(row)
        if k != "EYE_Close":
            vals = vals + (vals[219] - vals) * ease(221, 245)
        curves[k] = vals[: stop + 1].round(6).tolist()
    out = dict(
        stop=stop,
        bones={k: v[: stop + 1].round(8).tolist() for k, v in p.tracks.items()},
        curves=curves,
        objects={n: p.obj[n][: stop + 1].round(6).tolist() for n in props},
    )
    with gzip.open(save / "Carry.json.gz", "wt") as z:
        json.dump(out, z, allow_nan=False)
