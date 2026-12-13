"""Link the independent night market level, using original 09 finishes and CC0 PBR."""

import json
from pathlib import Path

LIVING = {
    "Reading": (2.5, 1.22, 0.50),
    "Sleep": (0.64, 0.236, 0.085),
    "Kitchen": (3.75, 2.72, 1.43),
    "Tube": (1.14, 2.42, 3.41),
    "Screen": (0.28, 1.18, 1.84),
    "Indigo": (0.15, 0.45, 0.79),
    "Aqua": (1.23, 6.65, 7.3),
    "Ruby": (8.42, 0.38, 0.23),
    "Shell": (6.72, 3.39, 1.18),
}
ATLAS = {
    "modular_urban_apartments_facade_objects": "Sash_objects",
    "exterior_aircon_unit_01": "Unit_01",
    "exterior_aircon_unit_02": "Unit_02",
}


def palettes(b, u, G):
    for name, tint in LIVING.items():
        m = b.asset(G, "M_" + name, u.Material, u.MaterialFactoryNew)
        n = b.M.get_material_property_input_node(m, b.PROP.MP_EMISSIVE_COLOR)
        if not n:
            m.set_editor_property("shading_model", u.MaterialShadingModel.MSM_UNLIT)
            n = b.expr(
                m,
                u.MaterialExpressionConstant3Vector,
                -300,
                0,
                constant=b.COLOR(*tint, 1),
            )
            assert b.M.connect_material_property(n, "", b.PROP.MP_EMISSIVE_COLOR)
        else:
            n.set_editor_property("constant", b.COLOR(*tint, 1))
        b.M.recompile_material(m)
        b.save(m)

    for name in ATLAS.values():
        m = b.asset(G, "M_" + name, u.Material, u.MaterialFactoryNew)
        b.M.delete_all_material_expressions(m)
        for i, src in enumerate(
            sorted((Path(__file__).parent / "Sources").glob("T_" + name + "_*.jpg"))
        ):
            path = G + "/" + src.stem
            if not b.E.does_asset_exist(path):
                t = u.AssetImportTask()
                t.filename = str(src)
                t.destination_path = G
                t.automated = t.replace_existing = t.save = True
                b.TOOLS.import_asset_tasks([t])
            tex = b.E.load_asset(path)
            assert tex, path
            color = src.stem.endswith("_diff")
            normal = src.stem.endswith("_nor_dx")
            tc = u.TextureCompressionSettings
            sm = u.MaterialSamplerType
            tex.set_editor_property(
                "compression_settings",
                tc.TC_DEFAULT if color else tc.TC_NORMALMAP if normal else tc.TC_MASKS,
            )
            tex.set_editor_property("srgb", color)
            b.save(tex)
            node = b.expr(
                m,
                u.MaterialExpressionTextureSample,
                -540,
                (i - 1) * 350,
                texture=tex,
                sampler_type=sm.SAMPLERTYPE_COLOR
                if color
                else sm.SAMPLERTYPE_NORMAL
                if normal
                else sm.SAMPLERTYPE_MASKS,
            )
            if normal or color:
                assert b.M.connect_material_property(
                    node, "", b.PROP.MP_NORMAL if normal else b.PROP.MP_BASE_COLOR
                )
            elif src.stem.endswith("_arm"):
                for channel, prop in zip(
                    "RGB",
                    (
                        b.PROP.MP_AMBIENT_OCCLUSION,
                        b.PROP.MP_ROUGHNESS,
                        b.PROP.MP_METALLIC,
                    ),
                ):
                    assert b.M.connect_material_property(node, channel, prop)
            else:
                m.set_editor_property("blend_mode", u.BlendMode.BLEND_MASKED)
                assert b.M.connect_material_property(node, "R", b.PROP.MP_OPACITY_MASK)
        b.M.recompile_material(m)
        b.save(m)


def rigging(b, u, G, P, folder):
    src = Path(__file__).with_name("Source")
    ph = "/Game/AetherMecha/Research/PressureHouse/Finishes/"
    u.SystemLibrary.execute_console_command(
        None, "Interchange.FeatureFlags.Import.FBX 0"
    )
    raw = (
        Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
        / "MovieRenders/NightMarket"
    )
    for f in sorted(src.glob("SM_PH_*.fbx")):
        name = f.stem
        flag = raw / (name + ".stamp")
        if (
            b.E.does_asset_exist(G + "/" + name)
            and flag.exists()
            and f.stat().st_mtime_ns < flag.stat().st_mtime_ns
        ):
            continue
        task = u.AssetImportTask()
        task.filename = str(src / (name + ".fbx"))
        task.destination_path = G
        task.automated = task.replace_existing = task.save = True
        opts = u.FbxImportUI()
        for key, value in {
            "automated_import_should_detect_type": False,
            "mesh_type_to_import": u.FBXImportType.FBXIT_STATIC_MESH,
            "import_mesh": True,
            "import_as_skeletal": False,
            "import_materials": False,
            "import_textures": False,
        }.items():
            opts.set_editor_property(key, value)
        opts.static_mesh_import_data.combine_meshes = True
        opts.static_mesh_import_data.auto_generate_collision = False
        opts.static_mesh_import_data.set_editor_property(
            "generate_lightmap_u_vs", False
        )
        opts.static_mesh_import_data.normal_import_method = (
            u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
        )
        task.options = opts
        b.TOOLS.import_asset_tasks([task])
        mesh = b.E.load_asset(G + "/" + name)
        assert mesh and mesh.get_num_triangles(0) > 30
        slots = list(mesh.static_materials)
        for slot in slots:
            key = str(slot.material_slot_name)
            if key == "modular_urban_apartments_facade_glass":
                key = "Glass"
            p = ph + "MI_" + key
            if key in ATLAS or key in LIVING:
                p = G + "/M_" + ATLAS.get(key, key)
            if key in ("Window", "Scarlet", "Ice"):
                p = P + "/M_" + key
            if key in (
                "Glass",
                "RailSteel",
                "Flashing",
                "TankPlate",
                "AgedPaint",
                "DarkRoof",
                "ReplacedPlate",
                "DarkPlate",
                "Concrete",
                "Oxidized",
            ):
                p = (
                    b.P
                    + "/LookDevelopment/SurfaceBenchmark/Materials/MI_"
                    + ("TransitLaminate" if key == "Glass" else key)
                )
            m = u.load_asset(p)
            assert m, p
            slot.material_interface = m
        mesh.static_materials = slots
        b.save(mesh)
        flag.touch()


def stage(b, u, actors, here, G, folder, raw):
    actors["Sump / WideTension"].set_actor_hidden_in_game(True)
    palettes(b, u, G)
    rigging(b, u, G, b.P + "/Passage", folder)
    layout = here / "Source" / "layout.json"
    if not layout.exists():
        return
    objects = json.loads(layout.read_text())
    meshes = {}
    for name in sorted({row[0] for row in objects}):
        m = b.E.load_asset(G + "/SM_PH_" + name)
        assert m, name
        meshes[name] = m
    for i, (name, x, y, z, heading) in enumerate(objects):
        a = b.ACTORS.spawn_actor_from_class(
            u.StaticMeshActor,
            b.V(18800 - x * 100, y * 100, z * 100),
            u.Rotator(yaw=heading),
        )
        a.set_actor_label(f"Market / {name} {i:04d}")
        a.set_folder_path(folder)
        a.static_mesh_component.set_static_mesh(meshes[name])
        a.set_actor_enable_collision(False)
    print(
        "MARKET_INSTANCES",
        len(objects),
        sum(meshes[row[0]].get_num_triangles(0) for row in objects),
    )

    # Short-range bounces from the existing signs and retail canopies.
    def bounce(name, p, t, c, flux, w, h, r):
        def unreal(q):
            return (18800 - q[0] * 100, q[1] * 100, q[2] * 100)

        panel = b.lamp("Market / " + name, unreal(p), unreal(t), c, flux, w, h, r, 0.32)
        panel.get_owner().set_folder_path(folder)

    bounce(
        "Baths canopy",
        (102, -22, 2.8),
        (107, -21, -2),
        (0.10, 0.66, 0.97),
        870,
        740,
        132,
        1590,
    )
    bounce(
        "Hotel blade",
        (102, -16, -11),
        (108, -13, -11),
        (1, 0.061, 0.042),
        532,
        139,
        812,
        1090,
    )
    bounce(
        "Night kitchen",
        (11, -7.6, -9.3),
        (9, -5, -12.8),
        (1, 0.55, 0.28),
        360,
        646,
        103,
        950,
    )
    bounce(
        "Inn canopy",
        (-34, 24, -3.54),
        (-32, 29, -7.9),
        (0.12, 0.69, 0.91),
        649,
        876,
        170,
        1470,
    )
    bounce(
        "Counter lights",
        (81, -47, -23),
        (88, -52, -30),
        (0.20, 0.54, 0.96),
        1217,
        640,
        122,
        1730,
    )
    bounce(
        "Landing",
        (-9, -9, -15.3),
        (-4, -6, -18.9),
        (0.19, 0.69, 1),
        397,
        612,
        135,
        1230,
    )
    bounce(
        "Clinic sign",
        (56, -9.4, -6.3),
        (55, -4.1, -12.5),
        (0.09, 0.61, 0.9),
        726,
        324,
        162,
        1260,
    )
    bounce(
        "Court reflectors",
        (-17, 13, -13),
        (-13, 20, -18),
        (0.16, 0.43, 0.70),
        739,
        463,
        238,
        1270,
    )
    bounce(
        "Lower shift",
        (-38, -11, -18),
        (-41, -5, -23),
        (0.14, 0.51, 0.87),
        892,
        417,
        213,
        1350,
    )
