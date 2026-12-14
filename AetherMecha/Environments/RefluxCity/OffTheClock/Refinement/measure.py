import perform as p, numpy as np, sys


def rehearsal(part):
    p.N = p.parts[part] + 1
    p.part = part
    p.t = np.arange(p.N) / 24
    p.approach()
    p.bake(False)


def mark(name):
    return p.world(p.fk("J_Bip_" + name)[0])


if __name__ == "__main__":
    rehearsal(sys.argv[1])
    for b in ["L", "R"]:
        pos = mark(b + "_Foot")
        anchors, _, s = p.foot_plant(b)
        want = p.world(p.xyz(*anchors.T, 12.25 + 8 * s))
        use = (p.stand > 0.99) & (s < 0.0001)
        if p.part == "Supper":
            sg = 1 if b == "L" else -1
            want[240:] = p.xyz(-186 + sg * 14, -135 + sg * 2, 13.45)[240:]
            use &= (p.t > 5.9) & (np.arange(len(p.t)) != 239)
        delta = np.linalg.norm(np.diff(pos, axis=0), axis=1)
        print(
            b,
            "error cm",
            np.percentile(np.linalg.norm(pos[use] - want[use], axis=1), [50, 90, 100]),
            "drift cm/frame",
            np.percentile(delta[use[:-1] & use[1:]], [50, 90, 100]),
        )
    for x in map(float, sys.argv[2:]):
        print(
            x,
            *[
                mark(k)[round(x * 24)].round(1)
                for k in (
                    "R_Index3_end",
                    "R_Hand",
                    "R_LowerArm",
                    "C_Hips",
                    "L_Foot",
                    "R_Foot",
                )
            ],
        )
