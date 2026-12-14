"""Stage A test. Move the door in memory, trace the opening, restore without saving."""

import sys, unreal as u, json
from pathlib import Path
import math

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root))
from travel import shutter, count

V = u.Vector
game = "/Game/AetherMecha/Cinematics/RefluxCity/OffTheClock/Residence"
worlds = u.get_editor_subsystem(u.LevelEditorSubsystem)
assert worlds.load_level(game + "/L_Residence")
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
actors = {
    a.get_actor_label(): a
    for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
}
leaves = [actors["Shutter %02d" % i] for i in range(count)]


def place(t):
    for i, leaf in enumerate(leaves):
        x, y, z, r = shutter(i, t)
        leaf.set_actor_location_and_rotation(
            V(x * 100, y * 100, z * 100), u.Rotator(roll=math.degrees(r)), False, True
        )
        up = leaf.get_actor_up_vector()
        assert math.dist(up.to_tuple(), [0, math.sin(r), math.cos(r)]) < 0.0001, up


def test(x, z):
    hit = u.SystemLibrary.sphere_trace_single(
        world,
        V(x, 450, z),
        V(x, 290, z),
        3,
        u.TraceTypeQuery.TRACE_TYPE_QUERY1,
        False,
        [],
        u.DrawDebugTrace.NONE,
        True,
    )
    if hit:
        h = hit.to_tuple()
        assert h[9] in leaves, str(h)
        return round(h[5].y, 2)
    return None


checks = {}
for i, a in enumerate(leaves):
    assert abs(a.get_actor_location().z - 100 * shutter(i, 1)[2]) < 0.01
    assert (
        u.get_editor_subsystem(u.StaticMeshEditorSubsystem).get_simple_collision_count(
            a.static_mesh_component.static_mesh
        )
        == 1
    )
try:
    for t in [0, 0.5, 1]:
        place(t)
        res = [
            (x, z, test(x, z))
            for x in [-75, -42, 0, 42, 75]
            for z in [9, 29, 49, 82, 97, 128, 161, 190, 210]
        ]
        checks[t] = res
        assert all(
            (y is None) == (z + 3 < 100 * (shutter(0, t)[2] - 0.072)) for x, z, y in res
        ), (t, res)
finally:
    place(1)
(root / "DoorChecks.json").write_text(json.dumps(checks, indent=1))
print("HOME_READY", len(leaves), "collision sections")
