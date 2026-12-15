"""Direct a single intake of breath, glance and release inside the original action."""

import sys, gzip, json
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator

home = Path(__file__).resolve().parent
sys.path.insert(0, str(home.parent / "Meridian"))
import perform as p

raw = p.scratch.parent / "Aside"
raw.mkdir(exist_ok=True, parents=True)
first, stop = 504, 561
span = slice(first, stop)
p.part = "Workshop"
p.N = p.parts[p.part] + 1
p.t = np.arange(p.N) / 24
p.approach()


def motion(*pairs):
    f, a = np.array(pairs).T
    return PchipInterpolator(f, a)(np.clip(np.arange(p.N), f[0], f[-1]))


def position(bone):
    return p.world(p.fk(bone)[0])[span]


def hands():
    return {
        b: position(b)
        for b in p.tracks
        if b.endswith(("Hand", "3_end", "3")) and ("_L_" in b or "_R_" in b)
    }


baseline = p.bake(False)
anchors = hands()
original = baseline
if (p.scratch / "Workshop.json.gz").is_file():
    with gzip.open(p.scratch / "Workshop.json.gz", "rt") as stream:
        original = json.load(stream)["characters"]["Ryder"]
    assert original == baseline
with gzip.open(raw / "Baseline.json.gz", "wt") as f:
    json.dump(original, f, allow_nan=False, separators=(",", ":"))
# Resistance, exhale, weight absorbed on the braced arm. Let the eyes
# travel before the head, then break contact to find the controls again.
blend = motion((503, 0), (510, 1), (550, 1), (561, 0))
sigh = motion(
    (503, 0), (506, -0.09), (514, 0.94), (517, 1), (529, 0.7), (547, 0.32), (561, 0)
)
turn = motion(
    (504, 30),
    (511, 22),
    (514, 18),
    (525, -21),
    (529, -22),
    (533, -20),
    (546, 11),
    (558, 12),
)
pitch = motion(
    (504, -9),
    (513, -19),
    (516, -17),
    (524, -2),
    (527, -1.5),
    (535, -3),
    (548, -16),
    (558, -13),
)
eyes = motion(
    (504, 0),
    (513, 0),
    (517, -12),
    (521, -11),
    (527, -8),
    (532, -8),
    (536, 3),
    (542, 2),
    (551, -2),
    (560, -3),
)
lift = motion(
    (504, -9),
    (513, -8),
    (517, -1),
    (522, -2),
    (524, -2),
    (532, -1),
    (536, -8),
    (547, -7),
    (560, -5),
)
base_block = p.blocking
base_orient = p.orient


def block(jay):
    base_block(jay)
    p.look += blend * (18 - 8 * motion((514, 0), (528, 1), (532, 1), (547, 0)) - p.look)
    p.lean += 2.65 * sigh
    p.nod += blend * (pitch - p.nod)
    p.tilt += -1.7 * sigh


def orient(b, x=0, y=0, z=0):
    if b in ("J_Bip_C_Head", "J_Bip_C_Neck"):
        z = z + (0.55 if b.endswith("Head") else 0.45) * blend * (turn - p.look)
    elif b.endswith("FaceEye"):
        x = x + blend * (lift - x)
        z = z + blend * (eyes - z)
    elif b == "J_Bip_R_Shoulder":
        y = y - 3.6 * sigh
        z = z - 1.2 * sigh
    elif b == "J_Bip_L_Shoulder":
        y = y + 4.7 * sigh
        z = z + 1.9 * sigh
    base_orient(b, x, y, z)


p.blocking = block
p.orient = orient
reply = p.bake(False)
displacement = {
    b: float(np.linalg.norm(pos - anchors[b], axis=1).max())
    for b, pos in hands().items()
}
print("End effector delta, cm", max(displacement.values()))
c = reply["curves"]
softening = motion(
    (504, 0), (514, 0.12), (522, 0.88), (526, 1), (535, 0.7), (546, 0.28), (556, 0)
)
blink = motion(
    (504, 0),
    (508, 0.08),
    (511, 0.96),
    (512, 0.9),
    (516, 0),
    (534, 0),
    (537, 0.2),
    (542, 0),
)
c["EYE_Close"] = (0.037 + 0.94 * blink - 0.032 * softening).tolist()
for key, amount in [
    ("Act_CheekR", 0.26),
    ("Act_CornerR", 0.21),
    ("Act_CornerL", 0.036),
    ("Act_ArchR", 0.145),
    ("EYE_Fun", -0.023),
    ("BRW_Sorrow", 0.043),
]:
    c[key] = (np.array(c[key]) + softening * amount).tolist()
for group in ["bones", "curves"]:
    for key, v in reply[group].items():
        original[group][key][span] = v[span]
with gzip.open(raw / "Ryder.json.gz", "wt") as out:
    json.dump(original, out, allow_nan=False, separators=(",", ":"))
(home / "Hands.json").write_text(json.dumps(displacement, indent=2) + "\n")
assert max(displacement.values()) < 0.001
