"""Motion take. Let the shop linger behind Jay while the power ducts pass in front."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from berth import *

seq, actors = c.clone(G, "Crossing", "Crossing", "Return")
name = "Last shift / windows at the upper market"
place = V(6807, 627, 152)
a = actors.get(name) or b.ACTORS.spawn_actor_from_class(u.StaticMeshActor, place)
a.set_actor_label(name)
a.set_actor_location(place, False, False)
mesh(a, "Shift")
for n, p, t, col, power, w, h, r in [
    (
        "counter",
        (6788, 727, 308),
        (6798, 811, 240),
        (0.95, 0.57, 0.34),
        125,
        65,
        33,
        235,
    ),
    (
        "balcony",
        (6912, 332, 475),
        (6815, 625, 328),
        (0.32, 0.58, 0.71),
        197,
        214,
        22,
        525,
    ),
]:
    label = "Last shift / " + n
    if label not in actors:
        b.lamp(label, p, t, col, power, w, h, r, 0.14)
p = (137, -21, 230)
t = (-60, 62, 210)
study(seq, actors, "Return", p, t, 31, 5.6)
k = c.binding(seq, "Hush / Return")
ch = c.transform(k).get_all_channels()
for i in [0, 1, 2, 4, 5]:
    c.constant(ch[i], 0)
for f in range(696, 941):
    t = c.smooth((f - 787) / 107)
    x, z = c.rail(f)
    p = V(151 - 31 * t, -27 + 16 * t, 232 - 6 * t)
    target = V(-60, 66 - 10 * t, 211 + 2 * t)
    rot = u.MathLibrary.find_look_at_rotation(p, target)
    for i, val in [(0, p.x + x), (1, p.y), (2, p.z + z), (4, rot.pitch), (5, rot.yaw)]:
        c.key(ch[i], f, val)
setup("Return", "Return", 716, 922, 1600, 5)
setup("Return", "ReturnPath", 826, 827, 2560, 36)
c.save(seq)
