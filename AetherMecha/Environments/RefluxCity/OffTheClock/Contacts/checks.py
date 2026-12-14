"""Stage B acceptance measurements. Run against Delivery.blend in Blender."""

import bpy
from pathlib import Path
import sys, json, math
import numpy as np
from math import sin, cos, radians

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root))
from states import props, path, N, hub
from mathutils.bvhtree import BVHTree

parts = {}
report = {}


def surface(name, coords):
    return BVHTree.FromPolygons(
        coords, [f.vertices[:] for f in bpy.data.objects["SM_RM_" + name].data.polygons]
    )


for ob in bpy.context.scene.objects:
    if ob.type == "MESH":
        a = np.array([v.co[:] for v in ob.data.vertices]) * [1, -1, 1]
        assert np.isfinite(a).all()
        parts[ob.name[6:]] = a


def matrix(roll, pitch, yaw):
    r, p, y = map(radians, [roll, pitch, yaw])
    return (
        np.array([[cos(y), -sin(y), 0], [sin(y), cos(y), 0], [0, 0, 1]])
        @ np.array([[cos(p), 0, -sin(p)], [0, 1, 0], [sin(p), 0, cos(p)]])
        @ np.array([[1, 0, 0], [0, cos(r), sin(r)], [0, -sin(r), cos(r)]])
    )


def pose(name, p):
    return parts[name] @ matrix(*p[3:6]).T + p[:3]


door = json.loads((root / "Reopened.json").read_text())["Contacts"]["shutter_cm"]
face = max(r[-1] for r in door["0"]) / 100
skin = floor = 10
# Continuous subframe samples of the keyed roll and translation up to rest.
for i in range(8 * 32 + 1):
    a, t = divmod(i, 8)
    q = path(i / 8)
    name = "Fleet" if a <= 12 else "Bruised"
    m = parts[name]
    z = m[:, 2] * cos(radians(q[3])) + m[:, 0] * sin(radians(q[3])) + q[2]
    gap = m[:, 1].min() + q[1] - face
    if i == 12 * 8:
        assert abs(gap) < 0.00002
    if i == 24 * 8:
        assert abs(z.min()) < 0.00002
    skin = min(skin, float(gap))
    floor = min(floor, float(z.min()))
report["body_m"] = dict(min_door=skin, min_floor=floor, shutter=face)
assert min(skin, floor) > -0.00002, report
# Sweep actual fan triangles on the motor axis, checking for guard strikes.
hits = {}
for name in ["Fleet", "Bruised"]:
    case = surface(name, parts[name])
    for j, origin in enumerate(hub):
        if name == "Bruised" and j != 0:
            continue
        bad = []
        for w in range(0, 53, 2):
            if name == "Fleet":
                rot = matrix(0, 0, w)
                center = origin
            else:
                rot = matrix(0, -11.31, 0) @ matrix(0, 0, w)
                center = (*origin[:2], -0.014)
            fan = surface("Impeller", parts["Impeller"] @ rot.T + center)
            pairs = case.overlap(fan)
            if pairs:
                bad.append(len(pairs))
                if w == 0:
                    mesh = bpy.data.objects["SM_RM_" + name].data
                    ids = {i for i, k in pairs}
                    print(
                        "FAN",
                        name,
                        j,
                        sorted(
                            set(
                                mesh.materials[mesh.polygons[i].material_index].name
                                for i in ids
                            )
                        ),
                        parts[name][list(mesh.polygons[min(ids)].vertices)].mean(0),
                    )
        hits[name + str(j)] = len(bad)
report["rotor_intersections_at_27_angles"] = hits
print("SPIN", hits)
# All four pivoting rotors share the bank of the carrier at each 24 Hz key.
for i in range(108):
    s = props(N + i)
    for j in range(4):
        rot = matrix(*s["Fan " + str(j)][3:])
        a = path(i)[3] - (11.31 if j == 0 and i >= 13 else 0)
        assert np.linalg.norm(rot[:, 2] - matrix(0, a, 0)[:, 2]) < 0.00001
# Lift between the open catches. The lid is closed until clear. Measure the
# nearest point on both sides, the floor support and the vertical travel.
cart = ["Crease", "Carton", "Seven", "Slice", "Spill"]


def local(f, n):
    state = props(f)
    return pose(n, state[n]) - np.array(state["Bruised"][:3])


box = np.vstack([local(5, n) for n in cart])
catches = [local(6, n) for n in ["LeftCatch", "RightCatch"]]
margin = min(
    box[:, 0].min() - catches[0][:, 0].max(), catches[1][:, 0].min() - box[:, 0].max()
)
bottom = float(box[:, 2].min() - 0.05135)
excess = float(
    min(local(6, n)[:, 2].min() for n in cart) - parts["Bruised"][:, 2].max()
)
report["box_m"] = dict(
    open_catch_gap=float(margin),
    carrier_pad_gap=bottom,
    clear_over_guide=excess,
    depth_margin=float(0.178 - np.abs(box[:, 1]).max()),
)
assert margin > 0.01 and -0.0003 < bottom < 0.0005 and excess > 0.025
# Check the package against the fixed guides across the full extraction.
case = surface("Bruised", parts["Bruised"])
for n in ["LeftCatch", "RightCatch"]:
    for i in range(15):
        latch = surface(n, local(5, n) + (local(6, n) - local(5, n)) * i / 14)
        assert not case.overlap(latch), ("CATCH", n, i)
        for key in cart:
            assert not surface(key, local(5, key)).overlap(latch), (n, i, key)
for n in cart:
    arr = local(5, n)
    for i in range(16):
        meet = case.overlap(surface(n, arr + [0, 0, i * 0.0098]))
        if meet:
            raise AssertionError(("GUIDE", n, i, len(meet)))
s = props(8)
lo = pose("Carton", s["Carton"])[:, 2].min()
assert abs(lo - 0.4125) < 0.0002
low = 2
table = surface("ServiceTable", parts["ServiceTable"])
for angle in range(105):
    lid = pose("Crease", (*s["Crease"][:3], angle, 0, 0))
    low = min(low, lid[:, 2].min())
    assert not table.overlap(surface("Crease", lid)), angle
assert low > 0.4125
report["table_m"] = dict(
    contact=float(lo),
    min_lid_height_over_table=float(low - 0.4125),
    lifted_slice_base=float(pose("Slice", props(10)["Slice"])[:, 2].min()),
)
for dev, keys, count in [
    ("Deck", ["Space", "Trackball"], 1),
    ("TestStand", ["IndexRing", "TestButton"], 2),
]:
    block = surface(dev, parts[dev])
    for key in keys:
        for step in range(11):
            initial = np.array(props(0)[key])
            state = initial + (np.array(props(count)[key]) - initial) * step / 10
            meet = block.overlap(surface(key, pose(key, state)))
            if meet:
                fix = bpy.data.objects["SM_RM_" + dev].data
                print(
                    "INTERFERENCE",
                    key,
                    step,
                    len(meet),
                    sorted(
                        set(
                            fix.materials[fix.polygons[i].material_index].name
                            for i, j in meet
                        )
                    ),
                )
                raise AssertionError(key)
for key in ["Space", "TestButton", "Trackball", "IndexRing"]:
    print(
        "DEVICE",
        key,
        pose(key, props(1 if key in ["Space", "Trackball"] else 2)[key]).max(0),
    )
poses = json.loads((root.parent / "Authoring" / "Seats.json").read_text())
report["pose_m"] = {}
for who, ref, o, y, tools in [
    ("Jay", "712", (0.20, -0.47, 0.012), -180, ["Space", "Trackball"]),
    ("Ryder", "861", (2.57, -0.06, 0.012), -44, ["IndexRing", "TestButton"]),
]:
    for side, key in zip("LR", tools):
        hand = [
            matrix(0, 0, y)
            @ np.array(poses[who]["pose"][ref]["J_Bip_" + side + "_" + joint])
            / 100
            + o
            for joint in ["UpperArm", "LowerArm", "Hand", "Middle3"]
        ]
        state = props(1 if who == "Jay" else 2)[key]
        target = (*state[:2], pose(key, state)[:, 2].max())
        if key == "IndexRing":
            target = (state[0] - 0.027, state[1], target[2])
        reach = sum(map(math.dist, hand, hand[1:]))
        dist = math.dist(hand[0], target)
        print(key, dist, reach)
        assert dist < reach
        report["pose_m"][key] = dict(hand=who + " " + side, reach=reach, required=dist)
assert not any(hits.values())
(root / "Measurements.json").write_text(json.dumps(report, indent=2))
print("MEASURED", report["body_m"], report["box_m"])
