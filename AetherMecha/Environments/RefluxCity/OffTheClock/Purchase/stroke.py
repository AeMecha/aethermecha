"""Single, socket-centred workshop pickup in world centimetres, at 24 fps."""

from stage import *
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d

f = np.arange(p.N)


def ease(lo, hi):
    u = ((f - lo) / (hi - lo)).clip(0, 1)
    return u * u * u * (10 + u * (6 * u - 15))


def window(a, b, c, d):
    return ease(a, b) - ease(c, d)


def pulse(x, d):
    return np.exp(-0.5 * ((f - x) / d) ** 2)


def path(*points):
    x, y = np.array(points).T
    return gaussian_filter1d(PchipInterpolator(x, y)(np.clip(f, x[0], x[-1])), 1.15)


def mix(q, r, t):
    return R.from_rotvec((r * q.inv()).as_rotvec() * t[:, None]) * q


def axis(a, b):
    return R.from_quat(p.unit(np.c_[np.cross(a, b), 1 + (a * b).sum(1)]))


def saved(k):
    return R.from_quat(np.array(original["bones"][k])[:, 3:])


def local(k, q):
    p.tracks[k][:, 3:] = q.as_quat()
    p.cache.clear()


def trim(k, ax, degrees):
    p.replace(k, p.rot(ax, degrees) * p.fk(k)[1])


# A little slack, sustained effort, then the thread yields and stops.
effort = window(312, 330, 338, 354) + 0.58 * window(378, 395, 404, 416)
unwind = window(343, 353, 365, 380) + 0.5 * window(408, 413, 416, 424)


def solve():
    a.pose(original)
    palms = {
        s: (at(s + "_Hand"), p.heading * p.fk("J_Bip_" + s + "_Hand")[1]) for s in "LR"
    }
    load = path(
        (314, 0),
        (321, -2),
        (330, -12),
        (337, -28),
        (342, -32),
        (383, -32),
        (390, -33.8),
        (401, -46.8),
        (407, -50),
    )
    pawl = path(
        (345, 0),
        (350, 5.6),
        (359, 17.4),
        (369, 25.2),
        (377, 30),
        (410, 30),
        (414, 44),
        (418, 50),
    )
    travel = window(288, 306, 430, 446)
    z = path(
        (278, 85.4),
        (280, 85.4),
        (283, 87.4),
        (290, 99.1),
        (297, 103.6),
        (304, 101.6),
        (310, 96.25),
        (313, 95.43),
        (424, 95.43),
        (433, 104.0),
        (438, 104.25),
        (442, 99),
        (450, 87.0),
        (453, 85.4),
        (455, 85.4),
    )
    z[:281] = 85.4
    z[313:425] = 95.43
    z[453:] = 85.4
    seat = p.xyz(301 + 13 * travel, -24.5 + 0.5 * travel, z)
    for tool in ["Ratchet", "Adjuster", "Socket"]:
        if tool != "Adjuster":
            p.obj[tool][:, :3] = seat
        p.obj[tool][:, 5] = load + (-93 - 2 * travel + pawl if tool == "Ratchet" else 0)
    for seg, m in [("Spine", 0.55), ("Chest", 0.32), ("UpperChest", 0.13)]:
        trim(
            "J_Bip_C_" + seg,
            "x",
            m * (1.32 * effort - 0.57 * unwind - 0.7 * pulse(289, 7)),
        )
    trim("J_Bip_L_Shoulder", "z", 1.6 * window(443, 459, 472, 491) - 0.53 * effort)
    trim(
        "J_Bip_R_Shoulder",
        "y",
        1.5 * effort - 0.55 * unwind - 1.15 * pulse(291, 6) - 0.83 * pulse(436, 5),
    )
    for s in "LR":
        left = s == "L"
        n = "J_Bip_" + s + "_"
        sign = 1 if left else -1
        old, rot = palms[s]
        if left:
            # Clear the dial before crossing to the fluted support. Stay here until
            # the right hand has cleared the cradle, including the Jay cut.
            pivot = np.array([314.5, -38.2, 101.9])
            turn = p.rot("z", 20)
            mount = pivot + turn.apply(old[314] - pivot) + [0, 0.083, -0.063]
            target = turn * rot[314]
            enter = window(242, 274, 472, 499)
            free = window(242, 257, 258, 276) + window(469, 481, 485, 499)
            pos = p.blend(
                p.blend(
                    old,
                    p.blend(p.xyz(*old[247]), p.xyz(*old[500]), ease(340, 400)),
                    window(241, 249, 492, 501),
                ),
                mount,
                enter,
            )
            pos += p.xyz(
                -5.5 * free,
                0,
                6 * free
                + 6 * window(260, 269, 272, 278)
                + 5 * window(469, 475, 476, 484),
            )
            align = window(242, 272, 473, 499)
            rr = mix(
                mix(
                    rot,
                    mix(rot[247], rot[500], ease(340, 400)),
                    window(241, 249, 492, 501),
                ),
                target,
                align,
            )
            blend = window(223, 233, 504, 518)
            firm = window(266, 278, 469, 480)
            compliance = free * 0.31
            pole = p.xyz(0.61, -0.53, -0.84)
        else:
            turn = p.rot("z", p.obj["Ratchet"][:, 5])
            twist = 43 - 20 * window(291, 317, 421, 443) - 3.7 * effort + 1.9 * unwind
            spin = turn * p.rot("x", twist)
            target = spin * p.rot("z", -99) * p.rot("y", -6) * p.bind(n + "Hand")
            mount = (
                seat
                + turn.apply(p.xyz(-14.9, 0, 4.3))
                + spin.apply(p.xyz(-1.08, -5.95, 4.265))
            )
            approach = window(243, 270, 463, 485)
            stop = p.blend(p.xyz(*old[246]), p.xyz(*old[485]), ease(340, 400))
            pos = p.blend(
                p.blend(old, stop, window(239, 246, 478, 485)), mount, approach
            )
            lift = window(249, 265, 266, 276) + window(457, 467, 468, 483)
            pos += spin.apply(p.xyz(0, 0, 6.6 * lift)) + p.xyz(
                0, 3.4 * lift, 2.3 * lift
            )
            align = window(244, 269, 464, 483)
            rr = mix(
                mix(
                    rot,
                    mix(rot[246], rot[485], ease(340, 400)),
                    window(239, 247, 478, 485),
                ),
                target,
                align,
            )
            blend = window(233, 246, 477, 486)
            firm = window(271, 279, 454, 463)
            compliance = 0.74 * (1 - window(257, 269, 464, 480))
            pole = p.xyz(-0.71 - 0.14 * effort + 0.12 * unwind, -0.6, -0.96)
        goal = p.rel(p.blend(old, pos, blend))
        rr = p.heading.inv() * mix(rot, rr, blend)
        # Stage closure from index purchase to little finger, then thumb opposition.
        for idx, fi in enumerate(p.digits):
            delay = [0, 0.45, 0.9, 1.4, 1.1][idx]
            phase = (
                firm
                if left
                else window(
                    271 + delay, 278 + delay, 454 + (1.4 - delay), 461 + (1.4 - delay)
                )
            )
            for j in range(1, 4):
                k = n + fi + str(j)
                b = saved(k)
                angles = p.poses["ready"][idx]
                curl = angles[j - 1]
                if not left:
                    curl *= 0.65 if idx < 4 else 0.61
                p.orient(
                    k,
                    angles[4] if j == 1 else 0,
                    sign * curl,
                    sign * angles[3] if j == 1 else 0,
                )
                relax = p.local(k)[1]
                hold = b[314]
                if not left and j >= 2 and idx < 4:
                    rest = p.bind(k)
                    hold = (
                        hold
                        * rest.inv()
                        * p.rot("y", -[0, 1.2, 2.5, 2.35][idx] * (1 if j == 2 else 0.7))
                        * rest
                    )
                active = (
                    window(246, 256, 486, 498) if left else window(248, 264, 467, 482)
                )
                local(
                    k,
                    mix(
                        b,
                        mix(relax, hold, phase if left else window(255, 268, 465, 478)),
                        active,
                    ),
                )
            if not left:
                k = n + fi + "1"
                opened = [15, 16, 13, 13, -30][idx]
                q = (
                    spin
                    * p.rot(
                        "x",
                        opened * (window(253, 267, 466, 478) - phase)
                        + [2.85, 2.22, 0.54, 1.32, -1.61][idx] * phase,
                    )
                    * spin.inv()
                )
                p.replace(k, p.heading.inv() * q * p.heading * p.fk(k)[1])
        p.replace(n + "Hand", rr)
        line = p.fk(n + "Middle1")[0] - p.fk(n + "Hand")[0]
        pole = p.mechanics.elbow_plane(
            pole, p.fk(n + "UpperArm")[0], goal, line, 0.45 if left else 0.61
        )
        if left:
            pole = R.from_rotvec(
                p.unit(goal - p.fk(n + "UpperArm")[0])
                * (-0.36 * (window(223, 236, 244, 256) + window(485, 497, 506, 516)))[
                    :, None
                ]
            ).apply(pole)
        else:
            flare = (
                window(246, 260, 277, 309)
                + 0.48 * window(296, 310, 420, 436)
                + window(425, 447, 458, 478)
            )
            pole = R.from_rotvec(
                p.unit(goal - p.fk(n + "UpperArm")[0])
                * ((0.325 + 0.16 * pulse(264, 6) + 0.087 * pulse(463, 6)) * flare)[
                    :, None
                ]
            ).apply(pole)
        p.ik(n + "UpperArm", n + "LowerArm", n + "Hand", goal, pole)
        aim = p.unit(goal - p.fk(n + "LowerArm")[0])
        rr = (
            R.from_rotvec(axis(p.unit(line), aim).as_rotvec() * compliance[:, None])
            * rr
        )
        p.mechanics.pronate(p.fk, p.bind, p.replace, n, rr)
        for joint in ("UpperArm", "LowerArm", "Hand"):
            k = n + joint
            local(k, mix(saved(k), p.local(k)[1], blend))
        # Splay from the metacarpals in palm space. Clear the shared webs.
        base = p.fk(n + "Hand")[1] * p.bind(n + "Hand").inv()
        spread = window(247, 255, 266, 274)
        vals = (
            [
                9 - 5 * spread - 9 * firm,
                -6 + 7 * spread - 7 * firm,
                -5 + 2 * spread - 6 * firm,
                -5 + 2 * spread - 5 * firm,
                8 * spread,
            ]
            if left
            else [
                2.5 * spread,
                1.65,
                -1.42 - 2 * spread,
                -1 - 2.3 * spread,
                8 * window(247, 254, 257, 264),
            ]
        )
        for digit, amount in zip(p.digits, vals):
            bone = n + digit + "1"
            p.replace(
                bone,
                base
                * p.rot(
                    "x",
                    ([0, -10, -4, -2, 0][p.digits.index(digit)] * firm if left else 0),
                )
                * p.rot("z", sign * amount)
                * base.inv()
                * p.fk(bone)[1],
            )
        contact = (f >= 278) & (f <= 468) if left else (f >= 280) & (f <= 453)
        dist = np.linalg.norm(at(s + "_Hand") - mount, axis=1)
        print(s, "constraint residual cm", dist[contact].max())
    for k, v in p.tracks.items():
        leave = (f < 218) | (f >= 518)
        v[leave] = np.asarray(original["bones"][k])[leave]
    p.cache.clear()


if __name__ == "__main__":
    solve()
    survey(
        [
            246,
            252,
            257,
            263,
            270,
            276,
            282,
            290,
            297,
            314,
            336,
            370,
            402,
            415,
            435,
            453,
            458,
            465,
            468,
            474,
            483,
            492,
        ]
    )
    with gzip.open(raw / "Ryder.json.gz", "wt") as stream:
        json.dump(
            dict(
                bones={k: v.tolist() for k, v in p.tracks.items()},
                curves=original["curves"],
                objects={
                    k: p.obj[k].tolist() for k in ["Ratchet", "Socket", "Adjuster"]
                },
            ),
            stream,
        )
