"""Skin the Blender source vertices through the animated UE track transforms.
No screen-space or tip-only approximation. UE animation compression is excluded.
"""

from measure import *
from proportions import axis_scale, section
from pathlib import Path
import json


def posed(who, side, frames):
    a = np.load(Path(__file__).with_name(who + "_" + side + ".npz"))
    x = a["data"]
    verts = np.zeros((len(frames), len(x), 3))
    for j, key in enumerate(a["bones"]):
        ids = x[:, j + 3] > 1.0e-5
        if not np.any(ids):
            continue
        # Component transforms already store cm. Convert mesh to local bind,
        # then skin with accumulated digit scale in bone-local space.
        local = p.bind(key).inv().apply(x[ids, :3] - p.ref[key][2][:3])
        q = key
        while q in p.ref:
            local *= (section(q)[0],axis_scale(q),section(q)[1])
            q = p.ref[q][0]
        pos, r = p.fk(key)
        v = np.einsum("fij,pj->fpi", (p.heading[frames] * r[frames]).as_matrix(), local)
        verts[:, ids] += (p.world(pos)[frames, None, :] + v) * x[ids, j + 3][
            None, :, None
        ]
    return verts, np.array([str(a["bones"][j])[8:] for j in x[:, 3:].argmax(1)])


def summarize(dist, n):
    return {
        k: list(
            np.round(
                np.percentile(
                    np.min(dist[:, [str(s).startswith(k) for s in n]], axis=1),
                    [0, 50, 100],
                ),
                3,
            )
        )
        for k in ("Hand", "Thumb", "Index", "Middle", "Ring", "Little")
    }


def contact():
    rehearsal("Workshop")
    out = {}
    frames = np.arange(313, 425)
    for side in "LR":
        v, n = posed("Ryder", side, frames)
        if side == "L":
            d = v - [314.5, -38.2, 95]
            r = np.linalg.norm(d[:, :, :2], axis=-1)
            dist = np.maximum(r - 3.35, d[:, :, 2] - 6.86)
            out["cap"] = summarize(dist, n)
        else:
            rat = p.obj["Ratchet"][frames]
            d = np.einsum(
                "fij,fpj->fpi",
                p.rot("z", p.obj["Ratchet"][:, 5])[frames].inv().as_matrix(),
                v - rat[:, None, :3],
            ) - [-14.9, 0, 4.3]
            dist = np.maximum(
                np.linalg.norm(d[:, :, 1:], axis=-1) - 1.14, np.abs(d[:, :, 0]) - 4.75
            )
            out["grip"] = summarize(dist, n)
    p.bake(True)
    for k, side, digit, i in zip(
        "GHIL", "LLRR", ("Middle", "Index", "Middle", "Index"), [187, 192, 196, 200]
    ):
        frames = np.arange(i - 2, i + 3)
        v, n = posed("Jay", side, frames)
        d = v[:, np.char.startswith(n, digit)] - p.obj["Key" + k][frames, None, :3]
        out[k] = (
            np.min(np.maximum(d[:, :, 2] - 0.70, np.abs(d[:, :, :2]).max(-1) - 1.2), 1)
            .round(3)
            .tolist()
        )
    Path("SurfaceChecks.json").write_text(json.dumps(out, indent=1) + "\n")
    print(out)


if __name__ == "__main__":
    contact()
