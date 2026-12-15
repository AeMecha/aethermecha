from pathlib import Path
import numpy as np, sys, gzip, json

home = Path(__file__).resolve().parent
sys.path.insert(0, str(home.parent / "Meridian"))
import perform as p

p.N = 889
p.t = np.arange(p.N) / 24
p.part = "Workshop"
p.approach()
raw = p.scratch.parent / "Accord"


def eyes():
    return 0.5 * sum(p.world(p.fk("J_Adj_" + s + "_FaceEye")[0]) for s in "LR")


p.bake(True)
jay = eyes()
p.bake(False)


def pose(score):
    p.tracks = {k: np.array(v) for k, v in score["bones"].items()}
    p.cache.clear()


def read(root):
    return json.load(gzip.open(raw.parent / root / "Ryder.json.gz", "rt"))


def direction(bone):
    return p.heading.apply((p.fk(bone)[1] * p.bind(bone).inv()).apply([0, 1, 0]))


def angles(a):
    return np.degrees(
        np.stack(
            (
                np.arctan2(-a[:, 0], a[:, 1]),
                np.arctan2(a[:, 2], np.linalg.norm(a[:, :2], axis=1)),
            ),
            1,
        )
    )


def frame(v, f):
    return np.round(v[f], 2).tolist()


def surface(a, f):
    q = np.zeros_like(a["xyz"])
    for j in np.nonzero(a["w"].sum(0))[0]:
        b = a["names"][j]
        w = a["w"][:, j]
        idx = w > 0
        loc, rot = p.fk(b)
        rest = p.ref[b][2][:3]
        q[idx] += w[idx, None] * (
            loc[f] + (rot[f] * p.bind(b).inv()).apply(a["xyz"][idx] - rest)
        )
    return p.base[f] + p.heading[f].apply(q)


def data(s):
    return dict(np.load(raw / (s + ".npz")))


if __name__ == "__main__":
    score = read("Aside")
    pose(score)
    print(
        "Jay",
        frame(jay, 525),
        "Ryder",
        frame(eyes(), 525),
        "anchor",
        p.base[525],
        p.yaw[525],
    )
    for b in [
        "J_Bip_R_UpperArm",
        "J_Bip_R_LowerArm",
        "J_Bip_C_Head",
        "J_Adj_R_FaceEye",
        "J_Bip_C_UpperChest",
    ]:
        print(
            b,
            np.round(p.ref[b][2][:3], 2),
            np.round(
                np.array(json.load(open("Blender.json"))["bones"][b][0])
                * [100, -100, 100],
                2,
            ),
            frame(p.world(p.fk(b)[0]), 525),
            frame(angles(direction(b)), 525),
        )
    print("world bearing", frame(angles(jay - eyes()), 525))
    print(
        "curves",
        [
            (k, round(max(v[504:561]), 2))
            for k, v in score["curves"].items()
            if max(v[504:561]) > 0.01
        ],
    )
    print("keys", len(score["bones"]), len(score["curves"]))
