"""Exterior fixtures and debris carried through both reels in shared 24 Hz time."""

exec((__import__("pathlib").Path(__file__).resolve().parent / "start.py").read_text())
from math import sin, cos, pi
import random

text = (parent / "salvage.py").read_text()
exec(
    text[text.index("def rigging(") : text.index("flag.touch()") + 12]
    .replace('Path(__file__).with_name("Source")', "home")
    .replace("MovieRenders/Meridian", "MovieRenders/Cinder")
)


def ease(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def strip(when, length, x, y, dx, dy, h, j):
    def fn(f):
        t = min(1, max(0, (f - when) / length))
        u = ease(t)
        z = sin(pi * t) ** 2
        return [
            x + dx * u + 13 * z * sin(6 * t + j),
            y + dy * u,
            1.1 + h * z * (0.82 + 0.17 * sin(t * 9 + j)),
            z * 36 * sin(13 * t + j),
            z * 47 * cos(15 * t),
            37 * j + u * (193 + j * 11),
        ]

    return fn


for part, total, offset in [("Delivery", 444, -444), ("Supper", 984, 0)]:
    seq, actors = c.clone(G0 + "/Accord", part, part, part)
    world = b.EDITOR.get_editor_world()
    materials = {
        m.get_name(): m
        for a in actors.values()
        if isinstance(a, u.StaticMeshActor)
        for m in a.static_mesh_component.get_materials()
        if m
    }
    rigging(
        b,
        u,
        G,
        dict(
            Stock=materials["MI_Local_Pulp"],
            Ink=materials["MI_Frame"],
            Dust=materials["MI_Local_Kraft"],
        ),
        ["Stub", "Scrap", "Foil", "Silt"],
    )
    assert (
        actors["Receipt"]
        .static_mesh_component.static_mesh.get_path_name()
        .startswith(G0 + "/Accord/")
    )
    for key, rgb, power, scatter in [
        ("Service landing", (1, 0.465, 0.185), 12, 0.93),
        ("Relay chase", (0.115, 0.352, 0.49), 12, 0.32),
        ("Exterior door rail", (1, 0.635, 0.365), 9, 0.54),
        ("Charging dock", (1, 0.52, 0.29), 3, 0.6),
        ("Wayfinding", (1, 0.4, 0.17), 7, 0.5),
        ("Return grating", (1, 0.44, 0.23), 9, 1.13),
        ("East return", (0.15, 0.31, 0.48), 10, 0.7),
        ("Gallery hood", (1, 0.37, 0.118), 11, 0.8),
        ("Marker", (1, 0.19, 0.068), 10, 0.65),
    ]:
        if key not in actors:
            continue
        l = actors[key].light_component
        l.set_light_color(u.LinearColor(*rgb, 1))
        l.set_intensity(power)
        l.set_volumetric_scattering_intensity(scatter)
    for label, place, aim, rgb, power, w, h, radius in [
        (
            "Return slot",
            (-82, 531, 204),
            (34, 389, 12),
            (1, 0.36, 0.164),
            16,
            18,
            6,
            474,
        ),
        (
            "Landing spill",
            (44, 456, 86),
            (-24, 292, 2),
            (1, 0.536, 0.26),
            1.7,
            14,
            9,
            264,
        ),
    ]:
        if label not in actors:
            light(label, place, aim, rgb, power, w, h, radius)
        else:
            actors[label].light_component.set_intensity(power)
            actors[label].light_component.set_light_color(u.LinearColor(*rgb, 1))
    for label in ["Landing", "PipeGallery", "Guide", "AccessReturn"]:
        m = actors[label].static_mesh_component
        for i, s in enumerate(m.static_mesh.static_materials):
            if str(s.material_interface.get_name()) in ("MI_Teal", "M_Milk"):
                m.set_material(
                    i,
                    materials[
                        "MI_Cast"
                        if "Teal" in s.material_interface.get_name()
                        else "M_Ember"
                    ],
                )

    def breeze(label, mesh, fn, scale):
        ob = actors.get(label) or spawn(
            u.StaticMeshActor, label, (0, 0, 0), group="Intake draft"
        )
        m = ob.static_mesh_component
        m.set_mobility(u.ComponentMobility.MOVABLE)
        m.set_static_mesh(load(G + "/SM_RM_" + mesh))
        m.set_cast_shadow(mesh != "Silt")
        if mesh == "Foil":
            m.set_material(0, materials["MI_Zinc"])
        data = [fn(i + offset) + [scale] * 3 for i in range(total + 1)]
        move(track(ob), ob, label, data, {}, total, None)

    rng = random.Random(330)
    for j, (x, y) in enumerate(
        [
            (-89, 416),
            (-87, 421),
            (-93, 424),
            (58, 534),
            (61, 531),
            (60, 527),
            (107, 452),
            (-151, 440),
            (-148, 449),
            (75, 405),
            (71, 410),
        ]
    ):
        breeze(
            "In drain %02d" % j,
            ["Scrap", "Stub", "Foil"][j % 3],
            lambda f: [x, y, 0.78, 0, 0, j * 53],
            rng.uniform(0.43, 0.84),
        )
    for j, params in enumerate(
        [
            (-105, 70, 22, 490, 48, -209, 26),
            (-76, 54, -112, 485, 55, -58, 16),
            (-45, 58, 167, 515, -118, -57, 34),
            (-20, 63, -73, 451, -116, 29, 18),
            (18, 87, 121, 423, -193, -23, 24),
            (69, 51, -83, 499, 33, 5, 12),
            (132, 75, 168, 498, -116, -83, 29),
        ]
    ):
        breeze(
            "Return air %02d" % j,
            ["Stub", "Scrap", "Foil"][j % 3],
            strip(*params, j),
            [0.83, 0.56, 0.81][j % 3],
        )
    for j in range(6):

        def field(f):
            k = 2 * pi * j / 6
            time = f / 24
            return [
                132 * cos(k) + 41 * sin(0.62 * time + k),
                480
                + 83 * sin(k)
                - 98 * ease((f + 119) / 64) * (j == 2)
                + 17 * cos(time),
                106 + 48 * sin(0.83 * time + k),
                6 * sin(0.53 * time + j),
                7 * cos(0.79 * time),
                14 * time + 27 * j,
            ]

        breeze("Filter dust %02d" % j, "Silt", field, 1.07)
    if part == "Delivery":
        fog = b.dup(G0 + "/Meridian/M_ArmatureVapour", G + "/M_Crossdraft")
        field = M.get_material_property_input_node(fog, P.MP_EMISSIVE_COLOR)
        noise = (
            (pano / "stack_steam.ush")
            .read_text()
            .split("struct Steam {")[1]
            .split("float3 source=")[0]
        )
        field.set_editor_property(
            "code",
            (parent / "billow.ush").read_text().split("__NOISE__")[0]
            + "struct Steam {"
            + noise
            + (home / "draft.ush").read_text(),
        )
        M.recompile_material(fog)
        b.save(fog)
    for j, (cx, cy, cz, w, d, h) in enumerate(
        [
            (-243, 510, 115, 2.63, 1.57, 2.33),
            (232, 475, 111, 1.62, 1.4, 2.27),
            (-61, 586, 113, 1.26, 1.31, 2.15),
        ]
    ):
        label = "In suspension %d" % j
        ob = actors.get(label) or spawn(
            u.StaticMeshActor, label, (cx, cy, cz), group="Intake draft"
        )
        ob.static_mesh_component.set_static_mesh(
            actors["Wisp"].static_mesh_component.static_mesh
        )
        ob.static_mesh_component.set_material(0, fog)
        ob.set_actor_scale3d(V(w, d, h))
        ob.static_mesh_component.set_cast_shadow(False)
    c.save(seq)
    print("HOME_READY", part)
for job, part, start, end in [
    ("DeliveryAir", "Delivery", 288, 444),
    ("SupperAir", "Supper", 0, 228),
    ("DeliveryStrike", "Delivery", 35, 82),
]:
    setting(part, job, end - start, 1280, 3, start)
    cfg = load(G + "/MRQ_" + job)
    cfg.find_setting_by_class(
        u.MoviePipelineOutputSetting
    ).output_directory = u.DirectoryPath(
        "{project_dir}/Saved/MovieRenders/Cinder/" + job
    )
    b.save(cfg)
