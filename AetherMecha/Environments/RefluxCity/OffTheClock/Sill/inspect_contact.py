"""Keep the per-pad readings separate from nearest point on the whole hand."""

from carry import *
import gzip, json

labels = ["Thumb3", "Index3", "Middle3", "Ring3", "Little3"]
frames = np.array(
    [
        120,
        127,
        130,
        134,
        136,
        138,
        141,
        145,
        *range(146, 180),
        *range(180, 184),
        184,
        187,
        234,
        235,
        236,
        237,
        257,
        271,
        289,
        315,
    ]
)
print("mm pad clearance", *labels)
for side in "RL":
    hand(side)
    samples, group, tri = skin(side, frames)
    points = np.einsum(
        "fij,fvj->fvi", after[frames].inv().as_matrix(), samples - cen[frames, None, :]
    )
    gap = (abs(points) - [16.45, 16.42, 2.54]).max(2)
    for j, i in enumerate(frames):
        print(
            "pads",
            side,
            i,
            np.round([gap[j, group == k].min() * 10 for k in labels], 1),
            "hand + forearm",
            round(gap[j].min() * 10, 2),
        )
d = json.load(gzip.open(save / "Carry.json.gz"))["objects"]["Carton"]
for x, y in [(145, 171), (187, 234), (271, 289)]:
    print(
        "Cut",
        x,
        y,
        "bottom Z cm",
        round(d[x][2], 3),
        round(d[y][2], 3),
        "difference cm",
        round(d[y][2] - d[x][2], 3),
        "gait",
        round(p.steps[x] % 2, 3),
        round(p.steps[y] % 2, 3),
    )
