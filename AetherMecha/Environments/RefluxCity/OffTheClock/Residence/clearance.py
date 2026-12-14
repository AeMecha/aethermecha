"""Static staging test against triangle extents. Use blender -b Residence.blend -P clearance.py"""

from pathlib import Path
import sys, math, json
import bpy, numpy as np

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root))
from travel import shutter, count
from math import cos, sin

base = root.parent / "Authoring"
props = json.loads((base / "Reopened.json").read_text())
poses = json.loads((base / "Seats.json").read_text())
report = {}


def points(ob, arr):
    m = np.array(ob.matrix_world)
    return (arr @ m[:3, :3].T + m[:3, 3]) * [1, -1, 1]


lo = []
hi = []
ids = []
labels = []


def record(n, L, H):
    use = (H[:, 2] > 0.045) & (L[:, 2] < 1.92)
    lo.append(L[use])
    hi.append(H[use])
    ids.append(np.full(sum(use), len(labels)))
    labels.append(n)


modules = {}
for ob in bpy.context.scene.objects:
    if ob.type != "MESH":
        continue
    n = ob.name[6:]
    mesh = ob.data
    a = np.empty((len(mesh.vertices), 3), np.float32)
    mesh.vertices.foreach_get("co", a.ravel())
    xyz = points(ob, a)
    mesh.calc_loop_triangles()
    tri = np.empty((len(mesh.loop_triangles), 3), np.int32)
    mesh.loop_triangles.foreach_get("vertices", tri.ravel())
    tri = xyz[tri]
    modules[n] = xyz
    record(n, tri.min(1), tri.max(1))
for n in [
    "Reclaimed transit seat",
    "Shop stool",
    "Sink and hotplate",
    "Shift clothes",
    "Garage drawers",
]:
    b, e = np.array(props[n][:2]) * 0.01
    record(n, (b - e)[None, :], (b + e)[None, :])
record("Jay seated", np.array([[-0.12, -1.12, 0.08]]), np.array([[0.52, -0.22, 1.4]]))
L, H, I = map(np.concatenate, [lo, hi, ids])


def check(path, radius=0):
    path = np.array(path)
    lows = path.min(0) - 0.68
    highs = path.max(0) + 0.68
    idx = np.flatnonzero(
        ((H[:, : len(lows)] >= lows) & (L[:, : len(lows)] <= highs)).all(1)
    )
    l, h = L[idx, : len(lows)], H[idx, : len(lows)]
    best = 100.0
    limit = None
    for a, b in zip(path, path[1:]):
        # At most 2 cm spacing. Subtract half the sample interval as an error bound.
        steps = max(1, int(math.ceil(np.linalg.norm(a - b) * 50)))
        for p in np.linspace(a, b, steps + 1):
            d = np.maximum(0, np.maximum(l - p, p - h))
            dist2 = np.einsum("ij,ij->i", d, d)
            if not len(dist2):
                break
            j = dist2.argmin()
            if dist2[j] < best:
                best = dist2[j]
                limit = (
                    labels[I[idx[j]]],
                    list(p.round(4)),
                    l[j].round(4).tolist(),
                    h[j].round(4).tolist(),
                )
    result = {
        "usable_radius_m": round(min(0.68, math.sqrt(best)) - 0.0101, 4),
        "limit": limit,
        "required": radius,
        "path": path.round(4).tolist(),
    }
    print("CHECK", result)
    return result


checks = {
    "rise beside stool": check([(2.49, 0.553), (2.47, 0.809)], 0.30),
    "to release switch": check(
        [
            (2.47, 0.809),
            (2.14, 1.034),
            (1.38, 1.14),
            (0.14, 1.82),
            (-1.41, 2.15),
            (-1.89, 2.341),
        ],
        0.32,
    ),
    "onto landing": check([(-1.89, 2.341), (-0.57, 2.28), (0, 2.625), (0, 4.55)], 0.32),
    "return to shared table": check(
        [(0, 4.55), (0, 1.91), (-0.88, 0.97), (-1.827, 0.15), (-1.827, -0.098)], 0.34
    ),
    "sofa approach": check(
        [(-1.827, -0.098), (-2.864, -0.033), (-2.866, -0.92)], 0.295
    ),
}
report["routes"] = checks
report["cast"] = {}
for who, pose, origin, yaw in [
    ("Jay", "712", (0.20, -0.47, 0.012), -180),
    ("Ryder", "861", (2.57, -0.06, 0.012), -44),
]:
    a = math.radians(yaw)
    Q = np.array([[cos(a), -sin(a), 0], [sin(a), cos(a), 0], [0, 0, 1]])
    q = {
        k[6:]: Q @ np.array(v) / 100 + origin
        for k, v in poses[who]["pose"][pose].items()
    }
    info = {}
    for side in "LR":
        arm = [q[side + "_" + k] for k in ("UpperArm", "LowerArm", "Hand", "Middle3")]
        reach = sum(map(math.dist, arm, arm[1:]))
        target = {
            "Jay": {"L": (0.062, -0.96, 0.783), "R": (0.499, -0.954, 0.816)},
            "Ryder": {"L": (3.059, 0.152, 0.91), "R": (2.937, 0.295, 0.863)},
        }[who][side]
        distance = math.dist(arm[0], target)
        info[side] = {
            "shoulder_to_target": round(distance, 4),
            "reach_to_last_finger_joint": round(reach, 4),
            "target": target,
            "knee_joint": q[side + "_LowerLeg"].round(4).tolist(),
            "resting_fingers": arm[-1].round(4).tolist(),
        }
        # Measure installed furniture above the knee, including tray rails.
        # Allow 7 cm in the ground plane either side of the joint.
        knee = q[side + "_LowerLeg"]
        nearby = ((H[:, :2] >= knee[:2] - 0.07) & (L[:, :2] <= knee[:2] + 0.07)).all(
            axis=1
        )
        overhead = np.where(nearby & (L[:, 2] > knee[2]), L[:, 2], np.inf)
        idx = np.argmin(overhead)
        clearance = float(overhead[idx] - knee[2])
        if clearance < 0.5:
            info[side]["over_knee_m"] = round(clearance, 4)
            info[side]["over_knee_part"] = labels[I[idx]]
            assert clearance > 0.08, (who, side, clearance, labels[I[idx]])
        assert distance < reach
    for name in ("C_Hips", "C_Head"):
        info[name] = q[name].round(4).tolist()
    info["seat_center_offset_xy"] = round(
        math.dist(
            np.array(
                props["Shop stool" if who == "Ryder" else "Reclaimed transit seat"][0][
                    :2
                ]
            )
            * 0.01,
            q["C_Hips"][:2],
        ),
        4,
    )
    report["cast"][who] = info
    print(who, info)
# Sight line between seated heads, excluding the endpoints inside the character proxies.
eyes = np.array([report["cast"][name]["C_Head"] for name in ("Jay", "Ryder")]) + [
    0,
    0,
    0.073,
]
checks["seated sightline"] = check(
    [eyes[0] * 0.77 + eyes[1] * 0.23, eyes[0] * 0.12 + eyes[1] * 0.88], 0.034
)
checks["landing zone"] = check([(0, 4.98), (0, 5.62)], 0.42)
# Interior door phone sits above the end of the approach path.
report["door_button_horizontal_reach_m"] = round(
    math.dist(checks["to release switch"]["path"][-1], (-1.998, 2.796)), 4
)
assert report["door_button_horizontal_reach_m"] < 0.53
report["supper_gap_m"] = round(
    float(modules["RailSofa"][:, 1].max() * -1 + modules["Supper"][:, 1].min()), 4
)
report["placement"] = {}
for n in [
    "Supper",
    "RailSofa",
    "Stripped",
    "SwingTray",
    "Leaf",
    "FootLeaf",
    "TransferDetails",
    "Landing",
    "Guide",
    "RelayHall",
]:
    a = modules[n]
    report["placement"][n] = [a.min(0).round(4).tolist(), a.max(0).round(4).tolist()]
print("BOUNDS", report["placement"])
# Separating planes halfway between the pressed panels at every bend angle.
gap = 1.0
for t in np.linspace(0.0, 1.0, 1001):
    path = [shutter(i, t) for i in range(count)]
    for (_, y, z, r), (_, yn, zn, rn) in zip(path, path[1:]):
        a = (r + rn) * 0.5
        g = (
            (yn - y) * sin(a)
            + (zn - z) * cos(a)
            - 0.125 * cos(a - r)
            - 2 * 0.039 * sin(a - r)
        )
        gap = min(gap, g)
report["door"] = {
    "minimum_rigid_gap_m": round(float(gap), 5),
    "samples": 1001,
    "guide_margin_m": round(0.869 - 0.0215 - 1.674 / 2, 4),
    "open_lower_edge_z_m": round(shutter(0, 1)[2] - 0.072, 4),
    "clear_above_drain_m": round(shutter(0, 1)[2] - 0.072 - 0.0255, 4),
    "clear_width_m": 1.672,
}
print("DOOR", report["door"])
(root / "Clearances.json").write_text(json.dumps(report, indent=2) + "\n")
assert gap > 0 and all(r["usable_radius_m"] >= r["required"] for r in checks.values())
