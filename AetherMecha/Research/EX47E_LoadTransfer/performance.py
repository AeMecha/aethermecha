"""Retime the EX-47E's existing loaded step; seat its soles on the measured service slab."""

from pathlib import Path
import gzip
import json
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parents[1]
OUT = ASSETS / "Renders/Research/EX47E_LoadTransfer"
rig = json.load(
    gzip.open(
        ASSETS
        / "Environments/RefluxCity/OpeningDream/Source/EX47E_Industrial/Articulation.json.gz",
        "rt",
    )
)
park = json.loads((HERE.parent / "MechBay/MechPose.json").read_text())
hulls = {
    key: np.array(val) for key, val in json.loads((HERE / "SupportHull.json").read_text()).items()
}


def orient(row):
    return Rotation.from_euler("xyz", row[3:6] * [-1, -1, 1], degrees=True)


def mount(parent, pos, angles, scale):
    rot = orient(parent)
    world = parent[:3] + rot.apply(parent[6:] * pos)
    xyz = (rot * Rotation.from_euler("xyz", angles * [-1, -1, 1], degrees=True)).as_euler(
        "xyz", degrees=True
    )
    return np.r_[world, xyz * [-1, -1, 1], parent[6:] * scale]


def minimum_z(key, row):
    return row[2] + orient(row).apply(hulls[key] * row[6:])[:, 2].min()


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def continuous_angles(rows):
    """Choose equivalent Euler branches nearest the previous key through the hydraulic gimbal."""
    angles = rows[:, 3:6] * [-1, -1, 1]
    for i in range(1, len(rows)):
        a, b, c = angles[i]
        candidates = np.array([[a, b, c], [a + 180, 180 - b, c + 180]])
        deltas = (candidates - angles[i - 1] + 180) % 360 - 180
        angles[i] = angles[i - 1] + deltas[np.argmin(np.linalg.norm(deltas, axis=1))]
    return angles * [-1, -1, 1]


# Two keys per output frame preserve the articulated path under the shutter.
ticks = np.arange(-2, 266) / 2
timing = PchipInterpolator(
    [0, 14, 34, 60, 82, 101, 113, 131], [873, 875, 882, 895, 907, 918, 924, 940]
)
times = timing(np.clip(ticks, 0, 131))
srcframes = np.arange(870, 944)
parts = {}
for key in rig["873"]:
    rows = np.array([rig[str(f)][key] for f in srcframes], float)
    rows[:, 3:6] = continuous_angles(rows)
    parts[key] = PchipInterpolator(srcframes, rows, axis=0)(times)
    parts[key][:, :3] -= [-5480, 9230, -2902]

tracks = {}
for p in park:
    label = p["label"]
    part = label.split(" | ")[-1]
    if "searchlight pan yoke" in part:
        part = "Gimbal" + part.split()[0]
    if part in parts:
        tracks[label] = parts[part]
    elif part.endswith(("terminal", "housing", "impeller", "projector")):
        offset = np.array(p["pos"]) - np.array(park[0]["pos"])
        tracks[label] = np.array(
            [
                mount(row, offset, np.array(p["rot"]), np.array(p["scale"]))
                for row in parts["Carriage"]
            ]
        )

metrics = {}
for side in ("Port", "Starboard"):
    key = "Foot" + side
    rows = parts[key]
    if side == "Port":
        rows[:] = rows[np.argmin(abs(times - 875))]
    toe_tracks = [[], [], []]
    soles, raw_gaps, corrections = [], [], []
    for j, (row, f) in enumerate(zip(rows, times)):
        if side == "Starboard" and (f < 876 or f >= 923):
            row[:2] = parts[key][0 if f < 876 else -1, :2]
        # The toe spring droops only while the tread is clear of the slab.
        height = (
            row[2]
            - 14 * np.cos(np.radians(row[3]))
            + min(-64 * np.sin(np.radians(-row[3])), 34 * np.sin(np.radians(-row[3])))
        )
        toes = [
            mount(
                row,
                np.array([(i - 1) * 18.2, -24.8, 0.4]),
                np.array([-(5.6 - 0.9 * abs(i - 1)) * ease((height - 5) / 14), 0, 0]),
                np.ones(3),
            )
            for i in range(3)
        ]
        gap = min(
            [minimum_z(key, row)] + [minimum_z("Toe" + str(i), v) for i, v in enumerate(toes)]
        )
        # Keep a rolling toe/heel in contact while it is supporting weight.
        airborne = ease((f - 882) / 8) * ease((915 - f) / 7) if side == "Starboard" else 0
        correction = max(0, gap) * airborne - gap
        row[2] += correction
        for i, toe in enumerate(toes):
            toe[2] += correction
            toe_tracks[i].append(toe)
        raw_gaps.append(gap)
        soles.append(gap + correction)
        corrections.append(correction)
    for i, toes in enumerate(toe_tracks):
        tracks["EX-47E | " + side + " toe " + str(i + 1)] = np.array(toes)
    metrics[side] = dict(
        sole_min_cm=min(soles),
        sole_peak_cm=max(soles),
        max_ground_adjust_cm=max(map(abs, corrections)),
        landed_frame=int(np.ceil(ticks[np.where(np.array(soles) > 0.01)[0][-1]] + 0.5))
        if max(soles) > 0.01
        else 0,
        travel_xy_cm=np.linalg.norm(rows[-1, :2] - rows[0, :2]),
    )
    metrics[side]["ground_trace_cm"] = [round(a, 4) for a in np.array(soles)[2:266:2]]

data = {
    k: np.round(v, 6).tolist()
    for k, v in tracks.items()
    if not any(s in k for s in ["Beam", "Stairs", "operator visor", "disturbed bay mist"])
}
with gzip.GzipFile(filename=str(HERE / "Motion.json.gz"), mode="wb", mtime=0) as archive:
    archive.write(json.dumps(data, separators=(",", ":")).encode())
metrics["source"] = "Articulation 873–940, evaluated at half-display-frame intervals"
(OUT / "Contact.json").write_text(json.dumps(metrics, indent=2))
print(
    {
        k: {q: v for q, v in m.items() if q != "ground_trace_cm"}
        for k, m in metrics.items()
        if isinstance(m, dict)
    }
)
