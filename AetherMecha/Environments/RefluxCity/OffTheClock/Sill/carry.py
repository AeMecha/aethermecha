"""Ryder at the sill, 24 Hz, world centimetres. Continuation of Cinder."""

from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "Purchase"))
from contacts import *
import stroke

save = p.scratch.parent / "Sill"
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
                (9.17, -110, 222, 84),
                (9.94, -155, 218, 52),
                (10.4, -172, 224.3, 25),
                (10.77, -175, 226.8, 6),
                (11.17, -172, 214, -28),
                (11.78, -149, 196, -103),
                (12.46, -114, 145, -154),
                (13.32, -115, 64, -181),
                (14.96, -130, 2, -195),
                (15.1, -131, -4, -195),
                (15.39, -186, -148, 0),
                (16.56, -186, -173, 0),
                """
    + src[j:]
)
src = src.replace("240", "360").replace("239", "359")
src = src.replace("seated = step(10.12, 11.32)", "seated = step(15.12,16.32)").replace(
    "11.38, 11.89", "16.38, 16.89"
)
src = src.replace(
    "    # Smooth through",
    """    if not jay and part=="Supper":
        rest=step(7.76,9.35)
        look=look*(1-rest)+rest*(-9*beat(9.63,.42)-21*beat(10.95,.41)-13*beat(11.84,.52))
        lean=lean*(1-rest)+rest*(4+5*beat(10.57,.81))
        nod=nod*(1-rest)-rest*(4+2*beat(10.45,.67))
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
tuck = ease(157, 182)
angle = 180 * (1 - ease(112, 148)) - 0.9 * pulse(150, 2)
before = p.heading * p.rot("x", -old[:, 3])
after = p.heading * p.rot("x", -angle)
center = p.rel(old[:, :3] + before.apply(p.xyz(0, 0, 2.56)))
center[:, 0] += (
    tuck * 2
    + 0.85 * pulse(130, 6)
    + 8 * window(236, 250, 269, 290)
    + 4 * ease(240, 279)
)
center[:, 1] += 6.5 * pulse(130, 9) + 1.6 * tuck - 11.9 * window(233, 249, 267, 285)
center[:, 2] += (
    9.4 * ease(124, 146)
    + 4.7 * ease(148, 176)
    + 1.15 * window(218, 234, 264, 277)
    - 1.85 * ease(219, 240)
    + 2.1 * pulse(130, 6)
    - 0.2 * pulse(151, 3)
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
    # The two hands exert opposing side pressure during the rotation.
    # Slide a palm under the base only once the box has levelled.
    prep = ease(146, 167) if s == "L" else ease(236, 252)
    press = window(238, 255, 259, 275)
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
    if s == "R":
        # Open the index web again as the switch springs back.
        p.orient(n + "Index1", 0, -15 + 14 * press, -2 + 4 * press)
    # Spread support over the thenar pad, index and middle. Suppress the
    # inherited release oscillation only while carrying through the cut.
    load = window(150, 166, 189, 211)
    if s == "L":
        support = [
            (5, 5, 3, 0, 0),
            (3, 5, 3, -1, 0),
            (7.7, 6, 3, -2, 0),
            (6, 6, 4, -3, 0),
            (1, 5, 7, -5, 2),
        ]
        for finger, coeffs in zip(p.digits, support):
            for joint in range(1, 4):
                key = n + finger + str(joint)
                oldrot = p.local(key)[1]
                p.orient(
                    key,
                    coeffs[4] if joint == 1 else 0,
                    coeffs[joint - 1],
                    coeffs[3] if joint == 1 else 0,
                )
                local(key, mix(oldrot, p.local(key)[1], load))
    active = {k: p.local(k)[1] for k in beforepose}
    latch = ease(136, 149)
    for fi, angles in zip(
        p.digits,
        [
            (15, 19, 9, 2, 0),
            (14 + 1.6 * ease(135, 143), 18, 8, 0, 0),
            (22 + 1.5 * ease(135, 143), 20, 12, -2, 0),
            (19, 21, 12, -3, 0),
            (
                24 - 14 * latch,
                35 + 25 * latch,
                22 + 8 * latch,
                -22 - 25 * latch,
                33 - 12 * latch,
            ),
        ],
    ):
        for i in range(1, 4):
            k = n + fi + str(i)
            p.orient(
                k,
                angles[4] if i == 1 else 0,
                sg * angles[i - 1],
                sg * angles[3] if i == 1 else 0,
            )
            local(
                k, mix(beforepose[k], mix(p.local(k)[1], active[k], prep), ease(77, 91))
            )
    # Roll each wrist around the carton edge. Keep the wrist close to the forearm axis.
    bank = path(
        (85, -28), (112, -24), (123, -18), (132, -4), (143, 5), (156, 2), (183, 0)
    )
    Q = p.rot("x", bank)
    palm = Q * p.rot("z", sg * 90) * p.rot("x", 90) * p.bind(w)
    rib = p.xyz(sg * 20, -12.0, -0.55)
    wrist = center + Q.apply(rib)
    acquire = ease(79, 92)
    wrist = p.blend(orig, wrist, acquire)
    palm = mix(q, palm, acquire)
    if s == "L":
        sup = (
            p.rot("x", 5.95 * load)
            * p.rot("y", 0.32 * load)
            * p.rot("z", 121)
            * p.rot("y", -5.0)
            * p.rot("x", 185.0)
            * p.bind(w)
        )
        palm = mix(palm, sup, prep)
        wrist = p.blend(
            wrist,
            center + p.xyz(10.0 + load + 1.25 * pulse(240, 5), -9.7 - 1.3 * load, -7.0),
            ease(149, 168),
        )
        wrist += p.xyz(
            2.25 * pulse(153, 3),
            0,
            -4.55 * window(147, 155, 157, 166),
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
            -9 * window(235, 244, 245, 255)
            - 5.3 * pulse(248, 3) * window(234, 240, 250, 255)
            - 0.35 * pulse(238, 1.3)
            - 1.1 * pulse(252, 1.6)
            - 11 * ease(263, 278),
            -3 * pulse(243, 5) - 1.9 * pulse(252, 2.8),
            6 * pulse(248, 3) * window(234, 240, 250, 255)
            - 1.7 * pulse(269, 6)
            - 11 * ease(270, 301),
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
        pole = p.blend(pole, p.xyz(0.28, -1.35, -2.2), prep if sg == 1 else zero)
        if sg == -1:
            pole[:, 0] -= 0.75 * window(109, 134, 234, 248)
        else:
            pole[:, 0] += (
                0.35 * window(109, 134, 149, 158)
                + 1.90 * ease(149, 166)
                + 0.28 * pulse(239, 4)
            )
        pole = p.mechanics.elbow_plane(
            pole,
            hold(p.fk(top)[0].copy()),
            hold(wrist.copy()),
            hold(p.fk(n + "Middle1")[0] - p.fk(w)[0]),
            (0.52 - 0.12 * window(112, 127, 239, 251)) * acquire * (1 - prep),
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
        pts0 = points[:, ~np.isin(gr, ["LowerArm", "UpperArm", "Shoulder"])]
        dx = 16.45 - sg * pts0[:, :, 0]
        sides = np.min(
            np.array([16.42 - abs(pts0[:, :, 1]), 2.54 - abs(pts0[:, :, 2])]), axis=0
        )
        shiftout = np.max(np.where(sides > 0.035, dx, -10), axis=1)
        if sg == 1:
            under = ~np.isin(gr, ["UpperArm", "Shoulder"])
            bottom = points[:, under]
            dz = np.where(
                (abs(bottom[:, :, 0]) < 16.53) & (abs(bottom[:, :, 1]) < 16.53),
                bottom[:, :, 2] + 2.57,
                -20,
            ).max(1)
            wrist[frames, 2] -= gaussian_filter1d(
                dz.clip(-0.4, 4) * ease(153, 158)[frames], 0.85
            )
            # Track the underside, even through the shoulder shift.
            wrist[frames, 2] -= dz.clip(-1.3, 1.8) * ease(159, 165)[frames] * 0.54
            weight = 1 - ease(149, 155)
        else:
            weight = 1 - ease(235, 237)
            dd = pts[:, gr == "Index3", 1].max(1) - 279.97 - 0.31 * push[frames]
            wrist[frames] -= (
                p.heading[frames]
                .inv()
                .apply(np.c_[dd * 0, dd * window(252, 256, 260, 265)[frames], dd * 0])
            )
        correction = (
            (
                np.maximum(
                    shiftout.clip(-2.2, 4), (-2.2 + 2.2 * ease(233, 236)[frames])
                )
                + 0.56 * pulse(85, 2.2)[frames]
                + 0.04
            )
            * weight[frames]
            * ease(78, 85)[frames]
        )
        wrist[frames, 0] += sg * gaussian_filter1d(correction, 1.0)
        solve()
    if sg == 1:
        # Roll the pads over the outside corner during the off-camera handover.
        # Solve on the actual skinned pads along a continuously rotating normal.
        corner = np.arange(146, 171)
        a = ease(149, 158)[corner] * np.pi / 2
        nx, nz = np.maximum(np.cos(a), 0.001), np.maximum(np.sin(a), 0.001)
        for _ in range(3):
            _, group, localpts = samples()
            pad = localpts[corner - 78][:, ~np.isin(group, ["UpperArm", "Shoulder"])]
            side = (16.49 - pad[..., 0]) / nx[:, None]
            base = (2.58 + pad[..., 2]) / nz[:, None]
            dr = np.where(
                (abs(pad[..., 1]) < 16.42)
                & (pad[..., 2] < 2.54)
                & (pad[..., 0] > -16.45),
                np.minimum(side, base),
                -100,
            ).max(1)
            dr = dr.clip(-1.6, 1.6) * window(146, 149, 167, 171)[corner]
            delta = np.c_[nx * dr, 0 * dr, -nz * dr]
            wrist[corner] += p.heading[corner].inv().apply(after[corner].apply(delta))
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
