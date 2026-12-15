"""Local revision inside the approved 57-frame reply. Work targets stay in world space."""

from space import *
from scipy.ndimage import gaussian_filter1d
import drape
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as R

f = np.arange(p.N)
span = slice(504, 561)
orig = read("Aside")
pose(orig)


def all_contacts():
    return {
        k: p.world(p.fk(k)[0])[span]
        for k in p.tracks
        if k.endswith(("Hand", "3", "3_end"))
    }


before = all_contacts()


def cue(*pairs, s=1.05):
    x, y = np.array(pairs).T
    return gaussian_filter1d(PchipInterpolator(x, y)(np.clip(f, x[0], x[-1])), s)


def stroke(mid, incoming, outgoing):
    return np.exp(-(((f - mid) / np.where(f < mid, incoming, outgoing)) ** 2))


def measure():
    look = direction("J_Adj_L_FaceEye") + direction("J_Adj_R_FaceEye")
    face = direction("J_Bip_C_Head")
    view = jay - eyes()
    er = np.degrees(np.arccos((p.unit(view) * p.unit(look)).sum(1).clip(-1, 1)))
    return {
        str(i): dict(
            left_shoulder_z=frame(p.world(p.fk("J_Bip_L_UpperArm")[0])[:, 2], i),
            right_shoulder_z=frame(p.world(p.fk("J_Bip_R_UpperArm")[0])[:, 2], i),
            eye_cm=frame(eyes(), i),
            jay_cm=frame(jay, i),
            target=frame(angles(view), i),
            neck=frame(angles(direction("J_Bip_C_Neck")), i),
            chest=frame(angles(direction("J_Bip_C_UpperChest")), i),
            head=frame(angles(face), i),
            gaze=frame(angles(look), i),
            error_deg=float(round(er[i], 2)),
            elbow=frame(p.world(p.fk("J_Bip_R_LowerArm")[0]), i),
        )
        for i in [
            504,
            506,
            509,
            513,
            517,
            518,
            520,
            523,
            526,
            527,
            528,
            529,
            530,
            533,
            538,
            544,
            550,
            558,
        ]
    }


report = {"before": measure()}
mask = cue((503, 0), (509, 1), (554, 1), (561, 0), s=0.66)
# Air first, collar settles into the braced side. Peak is ahead of "yeah".
sigh = cue(
    (500, 0),
    (505, -0.27),
    (510, 0.30),
    (517, 1),
    (522, 0.82),
    (540, 0.52),
    (558, 0.12),
    (561, 0),
)
turn = cue(
    (501, 0),
    (508, -0.04),
    (514, 0.06),
    (521, 0.58),
    (527, 1),
    (531, 0.96),
    (542, 0.26),
    (553, 0),
)
chin = cue(
    (503, -8),
    (513, -19),
    (515, -18.8),
    (522, -2),
    (525, -1),
    (531, -3.5),
    (537, -8),
    (546, -17),
    (551, -15),
    (558, -12),
)
head = cue(
    (503, 31),
    (510, 17),
    (513, 18),
    (518, 37),
    (523, 82),
    (527, 118.7),
    (529, 118.7),
    (533, 92),
    (539, 49),
    (547, 10),
    (554, 12),
    (561, 7),
)
# Eye line gets there before the head. Look back to the work before the nose follows.
eye = cue(
    (504, -5),
    (513, -7),
    (516, 9),
    (521, 10),
    (527, 27),
    (530, 25),
    (534, -7),
    (540, -9),
    (548, -5),
    (557, -5),
    s=0.60,
)
lift = cue(
    (504, -6),
    (512, -5),
    (516, 2.5),
    (519, 1.5),
    (525, -6),
    (530, -6),
    (534, -6),
    (542, -5),
    (555, -5),
    s=0.65,
)
base_block = p.blocking
base_orient = p.orient
base_ik = p.ik


def block(jay):
    base_block(jay)
    p.look += mask * (7 + 83 * turn - p.look)
    p.lean += mask * (9.1 + 3.2 * sigh - 2.85 * turn - p.lean)
    p.tilt += mask * (-0.5 - 1.5 * sigh + 3.4 * turn - 2 * stroke(545, 5, 6) - p.tilt)
    p.nod += mask * (chin - p.nod)


def orient(b, x=0, y=0, z=0):
    def shift(a, delay):
        return np.interp(f - delay, f, a)

    def mix(a, new):
        return a + mask * (new - a)

    if b.endswith(("Head", "Neck")):
        # Delay neck engagement. Separate the small return nod at the skull.
        dz = head - 0.36 * p.look
        dx = chin + p.lean
        neck = b.endswith("Neck")
        zh = shift(dz, 1.65) * 0.38
        xx = shift(dx, 1.25) * 0.33
        z = mix(z, zh if neck else dz - zh)
        x = mix(
            x,
            xx
            if neck
            else dx - xx - 1.9 * stroke(540, 1.8, 3.1) + 1.1 * stroke(550, 3.6, 4.0),
        )
    if b.endswith("FaceEye"):
        az, el = angles(
            (p.heading * p.fk("J_Bip_C_Head")[1] * p.bind("J_Bip_C_Head").inv())
            .inv()
            .apply(jay - p.world(p.fk(b)[0]))
        ).T
        fix = cue((521, 0), (526, 1), (530, 1), (534, 0), s=0.62)
        z = mix(z, eye + fix * (np.clip(az, -32, 32) - eye))
        x = mix(x, lift + fix * (el - lift))
    if b.endswith("Shoulder"):
        sg = 1 if "_L_" in b else -1
        drop = shift(sigh, 1.08 if sg == 1 else -0.55)
        y = mix(y, sg * ((4.7 if sg == 1 else 6.35) * drop - 0.85 - 1.86 * turn))
        z = mix(
            z,
            sg * (1 + 1.7 * drop)
            - turn * (4.2 if sg == 1 else 10.0)
            - (0 if sg == 1 else 5),
        )
    base_orient(b, x, y, z)
    if b == "J_Bip_R_Shoulder":
        # The rig has no independent scapula. Advance its root over the ribs
        # as Ryder reaches to keep his grip during the torso turn.
        shift = p.xyz(-1.25 - 0.65 * turn, 2.35 + 1.45 * turn + 0.35 * sigh, 0)
        p.tracks[b][:, :3] += 0.01 * p.bind(p.ref[b][0]).inv().apply(shift)
        p.cache.clear()
    if b.endswith("FaceEye"):
        # Iris and highlight sit on separate cards over a static shallow sclera.
        # Follow the socket surface with the cap centre during large rotations.
        sg = 1 if "_L_" in b else -1
        center = np.array([4.74 if sg == 1 else -4.84, 9.10, 160.84])
        pivot = np.asarray(p.ref[b][2][:3])
        pred = pivot + R.from_euler("xyz", p.xyz(x, y, z), degrees=True).apply(
            center - pivot
        )
        dx = -1.28 * np.tanh(z / 16.2)
        goal = center + p.xyz(
            dx, -0.31 * sg * dx - 0.036 * dx**2 + 0.075 * abs(dx), 0.57 * np.tanh(x / 9)
        )
        correction = p.bind(p.ref[b][0]).inv().apply(goal - pred)
        p.tracks[b][:, :3] += 0.01 * correction * mask[:, None]
        p.cache.clear()


def place(top, mid, end, goal, pole):
    if top == "J_Bip_R_UpperArm":
        guide = p.xyz(-0.95 - 0.15 * sigh, -0.14, -0.5 + 0.095 * turn)
        pole = p.blend(pole, guide, cue((493, 0), (504, 1), (560, 1), (571, 0)))
    base_ik(top, mid, end, goal, pole)


p.blocking = block
p.orient = orient
p.ik = place
reply = p.bake(False)
for k, v in reply["bones"].items():
    if k.startswith(("J_Bip_C_", "J_Adj_")) or k.endswith(
        ("Shoulder", "UpperArm", "LowerArm", "Hand")
    ):
        orig["bones"][k][span] = v[span]
c = orig["curves"]


def curve(k, v):
    c.setdefault(k, [0.0] * p.N)[span] = np.clip(v[span], 0, 1).tolist()


def get(k):
    return np.array(c[k])


smirk = 0.84 * stroke(519, 4.6, 8) + 1.02 * stroke(545, 7, 9)
blink = cue(
    (503, 0.03),
    (507, 0.14),
    (510, 1),
    (511, 1),
    (515, 0.07),
    (519, 0),
    (530, 0.024),
    (534, 0.32),
    (540, 0.066),
    (552, 0.11),
    (560, 0.05),
    s=0.53,
)
curve("EYE_Close", blink)
curve("EYE_Fun", (0.02 + 0.102 * smirk) * (1 - blink))
curve("Act_ArchL", 0.056 + 0.22 * stroke(521, 3.8, 8) + 0.105 * stroke(544, 3, 7))
curve("Act_ArchR", 0.04 + 0.148 * stroke(517, 4, 10) + 0.07 * stroke(542, 5, 9))
curve("BRW_Sorrow", 0.05 + 0.15 * sigh)
curve("BRW_Fun", 0.025 + 0.19 * smirk)
curve("Act_CheekL", 0.045 + 0.41 * smirk)
curve("Act_CheekR", 0.02 + 0.24 * smirk)
curve("Act_CornerL", 0.036 + 0.53 * smirk)
curve("Act_CornerR", 0.025 + 0.178 * smirk)
curve("MTH_Up", 0.096 * smirk)
curve("Act_Press", get("Act_Press") * (1 - 0.83 * stroke(510, 3, 5)))
curve("Act_Jaw", get("Act_Jaw") * 1.16 + 0.18 * stroke(510, 3.7, 5.7))
curve("Act_Purse", get("Act_Purse") + 0.23 * stroke(509, 2.5, 4))
for k in ["MTH_A", "MTH_E", "MTH_O", "MTH_U", "MTH_I"]:
    curve(k, get(k) * (1.22 if k != "MTH_I" else 1.065))
curve("Act_Breath", 0.7 * stroke(510, 3, 5))
curve("Act_ChinEase", 0.22 * stroke(510, 3, 6) + 0.65 * get("Act_Jaw"))
curve("Act_LowerLidL", (0.41 * smirk + 0.10 * sigh) * (1 - blink))
curve("Act_LowerLidR", (0.35 * smirk + 0.13 * sigh) * (1 - blink))
curve("Act_BrowReleaseL", 0.41 * stroke(520, 4, 7) + 0.27 * stroke(545, 4, 6))
curve("Act_BrowReleaseR", 0.25 * stroke(517, 3, 5) + 0.15 * stroke(542, 3, 6))
for name, val in zip(drape.names(), drape.track().T):
    curve(name, val)
pose(orig)
report["after"] = measure()
displacements = {
    k: float(np.max(np.linalg.norm(v - before[k], axis=1)))
    for k, v in all_contacts().items()
}
report["max_contact_delta_cm"] = max(displacements.values())
(home / "Hands.json").write_text(json.dumps(displacements, indent=2) + "\n")
(home / "Sightlines.json").write_text(json.dumps(report, indent=1) + "\n")
for j in ("504", "517", "526", "538", "550"):
    print(j, report["after"][j])
print("max reach drift", max(displacements.values()))
with gzip.open(raw / "Ryder.json.gz", "wt") as out:
    json.dump(orig, out, allow_nan=False, separators=(",", ":"))
