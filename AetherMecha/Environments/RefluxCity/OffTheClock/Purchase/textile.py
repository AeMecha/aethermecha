"""Drive the existing Accord cloth solver from a new pose basis."""

from stage import *
import drape as d
import seamtest as st

d.names = lambda: ["Act_Purchase%02d" % i for i in range(len(d.knots) + 1)]
d.knots = [
    218,
    244,
    252,
    258,
    265,
    278,
    286,
    295,
    306,
    317,
    329,
    343,
    361,
    376,
    389,
    405,
    420,
    435,
    443,
    451,
    462,
    469,
    476,
]


def prep():
    a.pose(a.read("Purchase"))


def tests():
    prep()
    sample = st.bake(st.probes(), True)
    corrections = [d.fields(w) for w in sample]
    hits = {}
    for i in range(218, 470):
        hits[i] = st.test([d.posed(w, c, i) for w, c in zip(sample, corrections)], i)
    with open(raw / "Cloth.json", "w") as stream:
        json.dump(hits, stream)
    print("intersections", [(k, sum(x)) for k, x in hits.items() if sum(x)][:40])


def bake():
    prep()
    (raw / "drape").mkdir(exist_ok=True)
    for src in sorted(a.raw.glob("*.npz")):
        if not src.name.startswith(d.parts):
            continue
        arr = st.bake([a.data(src.stem)], True)[0]
        fields = d.fields(arr)
        if abs(fields).max() > 0.001:
            print(src.stem, len(fields), abs(fields).max())
            np.savez_compressed(raw / "drape" / (src.stem + ".fit.npz"), d=fields)
    with open(raw / "Drape.json", "w") as stream:
        json.dump(dict(zip(d.names(), d.track().T.tolist())), stream)


if __name__ == "__main__":
    tests() if "test" in sys.argv else bake()
