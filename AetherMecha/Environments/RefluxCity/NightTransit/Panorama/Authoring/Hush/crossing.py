"""The same performance, exterior unit. Do not regenerate or light the lead cab separately."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from berth import *

seq, actors = c.clone(G, "Coach", "Coach", "Crossing")
rigging(
    b,
    u,
    G,
    {
        k: load(G + "/" + m + k)
        for k, m in [
            ("Reading", "M_Return"),
            ("Sleep", "M_Return"),
            ("Lacquer", "MI_"),
            ("Wool", "MI_"),
            ("Bottle", "MI_"),
            ("Hull", "MI_"),
            ("Frame", "MI_"),
            ("Stop", "M_"),
            ("Milk", "M_"),
            ("Ember", "M_"),
        ]
    },
    ("Bogies", "Crown", "Pressings", "Shift"),
)
name = "Cutting / break room above the line"
origin = V(8865, 1014, 324)
room = actors.get(name) or b.ACTORS.spawn_actor_from_class(u.StaticMeshActor, origin)
room.set_actor_label(name)
room.set_actor_location(origin, False, False)
mesh(room, "Shift")
for i in range(3):
    a = actors["Night local / fitted metalwork " + str(i)]
    mesh(a, "Pressings")
    for part in ["Crown", "Bogies"]:
        linked(actors, a, "Hush / " + part + " " + str(i), part)
# Bridge the weathered passenger skins and Azure Gate traction unit.
for n in ["Body", "Armour", "Left", "Right", "Casings"]:
    cl = actors["Azure Gate lead / " + n].static_mesh_component
    for slot, mat in [
        ("TrainLivery", "MI_Bottle"),
        ("Graphite", "MI_Bottle"),
        ("Carbon", "MI_Frame"),
        ("LED", "M_Ember"),
    ]:
        idx = cl.get_material_index(slot)
        if idx >= 0:
            cl.set_material(idx, load(G + "/" + mat))
# The pilot behind the bubble cannot be sampled by the production SceneColor
# nodes in Path Tracer. Reuse the Abyss take's physical glazing substitution.
lead = actors["Azure Gate lead / Body"].static_mesh_component
slot = lead.get_material_index("Windshield")
glass = load(b.P + "/LookDevelopment/SurfaceBenchmark/Materials/MI_TransitLaminate")
assert slot >= 0 and glass
lead.set_material(slot, glass)
for n, p, t, col, power, w, h, r in [
    (
        "reading shade",
        (8846, 1113, 479),
        (8852, 1148, 396),
        (1.0, 0.55, 0.26),
        55,
        39,
        29,
        289,
    ),
    (
        "arch above",
        (9110, 739, 629),
        (9054, 988, 423),
        (0.24, 0.43, 0.48),
        247,
        171,
        36,
        643,
    ),
    (
        "service rail",
        (9175, 12, 586),
        (8980, -54, 195),
        (0.43, 0.74, 0.82),
        1264,
        282,
        32,
        879,
    ),
    (
        "glass return",
        (9395, -362, 339),
        (8964, 0, 221),
        (0.27, 0.56, 0.72),
        359,
        326,
        26,
        735,
    ),
    (
        "clerestory",
        (9216, -560, 617),
        (8800, -131, 262),
        (0.24, 0.62, 0.76),
        865,
        190,
        177,
        1067,
    ),
    (
        "work lamp",
        (9521, 253, 310),
        (8888, 45, 208),
        (0.96, 0.66, 0.45),
        463,
        211,
        46,
        993,
    ),
    (
        "south balcony",
        (6330, -455, 435),
        (6220, -64, 130),
        (0.18, 0.46, 0.48),
        290,
        136,
        76,
        821,
    ),
    (
        "cutting",
        (7013, -479, 446),
        (7536, -98, 175),
        (0.18, 0.52, 0.72),
        452,
        314,
        51,
        1348,
    ),
    (
        "marker",
        (8069, -393, 231),
        (7789, -15, 192),
        (0.94, 0.44, 0.207),
        94,
        104,
        43,
        700,
    ),
    (
        "portico",
        (8671, -607, 682),
        (8421, -65, 168),
        (0.27, 0.52, 0.71),
        561,
        197,
        69,
        1163,
    ),
    (
        "trench",
        (7682, -312, -112),
        (7366, 8, 96),
        (0.092, 0.37, 0.53),
        148,
        310,
        74,
        663,
    ),
]:
    label = "Cutting / " + n
    if label not in actors:
        b.lamp(label, p, t, col, power, w, h, r, 0.37)
c.save(seq)
for tag, p, t, l, a in [
    ("Close", (-584, -630, 162), (-83, -115, 192), 40, 5.6),
    ("Medium", (2478, -1835, 533), (852, 38, 173), 36, 6.3),
]:
    q = b.dup(G + "/LS_Crossing", G + "/LS_" + tag)
    study(q, actors, tag, p, t, l, a)
    for kind, w, s in [("", 1280, 3), ("Path", 2560, 36)]:
        setup("Crossing", tag + kind, 826, 827, w, s)
c.save(seq)
