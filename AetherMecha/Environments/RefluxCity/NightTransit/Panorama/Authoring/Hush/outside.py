"""The visible return of the Night Market and the first condenser risers only."""

from stagekit import *


def returns(actors):
    def place(name, path, p, size=1):
        label = "Crossing / " + name
        a = actors.get(label) or b.ACTORS.spawn_actor_from_class(
            u.StaticMeshActor, V(*p)
        )
        a.set_actor_label(label)
        a.set_folder_path("Night transit / return")
        a.set_actor_location(V(*p), False, False)
        a.set_actor_scale3d(
            V(*((size,) * 3 if isinstance(size, (int, float)) else size))
        )
        comp = a.static_mesh_component
        shape = load(path)
        assert shape, path
        comp.set_static_mesh(shape)
        a.set_actor_enable_collision(False)
        return comp

    market = b.P + "/NightMarket/SM_PH_"
    # Retain the authored scatter, occluding shutters and individually fitted HVAC units.
    layout = json.loads((HERE.parent / "NightMarket/Source/layout.json").read_text())
    for i, (key, x, y, z, yaw) in enumerate(layout):
        if key == "WestRooms" or (
            -42 < x < -13 and 25 < y < 33 and z < 11 and yaw == 0
        ):
            mesh = place(
                key + str(i),
                market + key,
                (2670 - x * 100, -2000 + 100 * y, 232 + 100 * z),
            )
            if key == "WestRooms":
                for slot, scale in [
                    ("Reading", 0.185),
                    ("Kitchen", 0.154),
                    ("Sleep", 0.31),
                    ("Tube", 0.17),
                    ("Screen", 0.28),
                    ("Shell", 0.20),
                ]:
                    idx = mesh.get_material_index(slot)
                    if idx < 0:
                        continue
                    src = b.P + "/NightMarket/M_" + slot
                    m = b.dup(src, G + "/M_Return" + slot)
                    color = M.get_material_property_input_node(
                        load(src), b.PROP.MP_EMISSIVE_COLOR
                    ).get_editor_property("constant")
                    M.get_material_property_input_node(
                        m, b.PROP.MP_EMISSIVE_COLOR
                    ).set_editor_property(
                        "constant",
                        b.COLOR(color.r * scale, color.g * scale, color.b * scale, 1),
                    )
                    M.recompile_material(m)
                    b.save(m)
                    mesh.set_material(idx, m)
        if key == "WestRooms":
            break
    for tag in ["Gallery", "Risers", "Trunking", "ArchPiers", "ArchInfill"]:
        comp = place(
            tag,
            "/Game/AetherMecha/Research/PressureHouse/SM_PH_" + tag,
            (10140, 972, -496),
        )
        for slot, mat in [("Ice", "Milk"), ("Window", "Ember"), ("Scarlet", "Stop")]:
            idx = comp.get_material_index(slot)
            if idx >= 0:
                comp.set_material(idx, load(G + "/M_" + mat))
    for i, p in enumerate(
        [(6990, 409, 238), (8198, 587, 291), (9285, 558, 471), (5880, 584, 175)]
    ):
        m = place("Bleed " + str(i), "/Engine/BasicShapes/Cube", p, (3.9, 2.4, 6.1))
        m.set_material(0, load(b.P + "/Passage/M_JointBleed"))
        m.set_cast_shadow(False)
    for n, p, t, col, power, w, h, r in [
        (
            "gallery steps",
            (6290, 584, 296),
            (6324, 964, 194),
            (0.12, 0.42, 0.54),
            159,
            223,
            109,
            856,
        ),
        (
            "service well",
            (8078, 350, 142),
            (8031, 816, 380),
            (0.11, 0.51, 0.67),
            378,
            256,
            83,
            1251,
        ),
        (
            "inspection lamp",
            (8764, 693, 540),
            (9043, 911, 320),
            (1, 0.48, 0.21),
            182,
            119,
            51,
            808,
        ),
    ]:
        label = "Crossing / " + n
        if label not in actors:
            b.lamp(label, p, t, col, power, w, h, r, 0.22)
