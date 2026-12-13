from pathlib import Path


def rigging(b, u, G, P, folder):
    src = Path(__file__).with_name("Source")
    ph = "/Game/AetherMecha/Research/PressureHouse/Finishes/"
    u.SystemLibrary.execute_console_command(
        None, "Interchange.FeatureFlags.Import.FBX 0"
    )
    raw = (
        Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
        / "MovieRenders/Undercurrent"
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
        assert mesh and mesh.get_num_triangles(0) > 500
        slots = list(mesh.static_materials)
        for slot in slots:
            key = str(slot.material_slot_name)
            p = ph + "MI_" + key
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


def dress(b, u, G, view, actors, folder):
    if view == "Portrait":
        rigging(b, u, G, b.P + "/Passage", folder)
    V = b.V
    meshes = {}
    for orig in actors.values():
        if (
            isinstance(orig, u.StaticMeshActor)
            and orig.static_mesh_component.static_mesh
        ):
            meshes.setdefault(
                orig.static_mesh_component.static_mesh.get_name()[3:], orig
            )

    def place(name, key, pt, yaw=0, s=1):
        src = meshes[key].static_mesh_component
        actor = b.ACTORS.spawn_actor_from_class(
            u.StaticMeshActor, V(*pt), u.Rotator(yaw=yaw)
        )
        actor.set_actor_label("Sump / " + name)
        actor.set_folder_path(folder)
        c = actor.static_mesh_component
        c.set_static_mesh(src.static_mesh)
        for i, m in enumerate(src.get_materials()):
            if m:
                c.set_material(i, m)
        actor.set_actor_scale3d(V(*(s if isinstance(s, tuple) else (s,) * 3)))
        actor.set_actor_enable_collision(False)
        return actor

    def light(name, p, t, color, power, w, h, r):
        c = b.lamp("Sump / " + name, p, t, color, power, w, h, r, 0.54)
        c.get_owner().set_folder_path(folder)
        return c

    def mount(key, pt=(18800, 0, 0), yaw=0, scale=1):
        a = b.ACTORS.spawn_actor_from_class(
            u.StaticMeshActor, V(*pt), u.Rotator(yaw=yaw)
        )
        a.set_actor_label("Sump / " + key)
        a.set_folder_path(folder)
        mesh = b.E.load_asset(G + "/SM_PH_" + key)
        assert mesh, key
        a.static_mesh_component.set_static_mesh(mesh)
        a.set_actor_scale3d(V(scale, scale, scale))
        a.set_actor_enable_collision(False)

    actors["Drop / Archive"].set_actor_hidden_in_game(True)
    mount("Exchange", (15700, 2070, -4400), 16, 1.05)
    if view == "Wide":
        actors["Drop / LineTension"].set_actor_hidden_in_game(True)
        mount("WideTension")
        place("Lift throat", "LiftTower", (9870, -2530, -14050), 51, 1.12)
        place("Underpass", "CisternLeases", (11300, -6570, -14220), 9, 1.08)
        place("Off duty", "TwinReturn", (11400, -2770, -7560), -11, 0.84)
    light(
        "Cold return",
        (16760, 1070, 1360),
        (15680, 1150, 870),
        (0.12, 0.68, 1),
        763,
        370,
        590,
        1750,
    )
    light(
        "Late shift",
        (16550, 1300, 711),
        (16480, 1860, 492),
        (1, 0.46, 0.19),
        288,
        460,
        131,
        750,
    )
    light(
        "Hatch",
        (15110, 557, 690),
        (15330, 932, 1130),
        (0.12, 0.52, 1),
        562,
        144,
        71,
        1190,
    )
    mount("Spillway")
    light(
        "Bridge valve",
        (14570, 186, 1683),
        (15155, 451, 1385),
        (0.09, 0.54, 0.94),
        244,
        150,
        184,
        1220,
    )
    light(
        "Gallery",
        (15670, 430, 1506),
        (14900, 514, 1433),
        (0.94, 0.065, 0.032),
        147,
        136,
        222,
        895,
    )
    light(
        "Transfer",
        (18400, -320, -1150),
        (18080, -260, -575),
        (0.105, 0.39, 0.65),
        144,
        173,
        580,
        1250,
    )
    light(
        "Inspection",
        (17300, -2310, -7440),
        (16630, -2510, -8680),
        (0.17, 0.45, 1),
        1430,
        1610,
        210,
        2630,
    )
    light(
        "Bend",
        (14940, -3190, -8010),
        (14200, -3210, -8650),
        (0.1, 0.61, 1),
        799,
        804,
        135,
        1980,
    )
    if view == "Wide":
        mount("CableTray")
        # Extend the existing sightline past the skywalk, keeping its approach clear.
        place("Outfall", "LeaseSteps", (4990, -5560, -13600), -32, 1.21)
        place(
            "Relay risers",
            "BG_UtilitySpine",
            (1500, -3110, -18300),
            19,
            (1.14, 1.08, 1.2),
        )
        place(
            "Gallery walls", "BG_CliffWard", (4800, -25100, -17700), -9, (1, 0.8, 1.23)
        )
        light(
            "Beyond the pier",
            (7390, -3250, -3640),
            (4520, -5110, -7140),
            (0.15, 0.39, 0.85),
            13510,
            2220,
            412,
            8930,
        )
        light(
            "Cabinet rim",
            (19850, -1130, 4120),
            (19750, -1800, 4690),
            (0.126, 0.47, 0.7),
            377,
            179,
            136,
            1020,
        )
    mount("Intakes")
    light(
        "Service aperture",
        (15900, 657, 868),
        (15210, 405, 821),
        (0.29, 0.52, 0.67),
        181,
        127,
        392,
        944,
    )
    light(
        "Penstock windows",
        (18021, 2240, -1145),
        (17940, 3020, -1099),
        (0.19, 0.56, 0.97),
        561,
        277,
        497,
        1230,
    )
    # Face materials are overrides on the local imported gallery meshes only.
    for name in ["PH09 ExtractionBell", "Drop / ShaftSeats"]:
        c = actors[name].static_mesh_component
        key = c.get_material_index("Teal")
        if key >= 0:
            c.set_material(key, u.load_asset(b.P + "/Passage/MI_LineSteel"))
    if view == "Wide":
        mount("WideSaddle")
        actors["South abutment / main return saddle"].set_actor_hidden_in_game(True)
        walkway = actors["South gallery / service span"].static_mesh_component
        for i, mat in enumerate(walkway.get_materials()):
            if (
                "amber" in mat.get_name().lower()
                or str(walkway.get_material_slot_names()[i]) == "Amber"
            ):
                walkway.set_material(
                    i,
                    u.load_asset(
                        "/Game/AetherMecha/Research/PressureHouse/Finishes/MI_Zinc"
                    ),
                )
        place("Powerhouse", "CisternLeases", (8340, -5520, -10200), -7, 1.10)
        place("Lift extension", "LeaseSteps", (9250, -7010, -16210), -46, 1.06)
        light(
            "Deck incidence",
            (12300, -5530, -720),
            (12100, -4460, -1520),
            (0.116, 0.42, 0.77),
            947,
            462,
            184,
            1860,
        )
        light(
            "Back of the gantry",
            (9970, -5300, -3410),
            (8680, -5520, -1720),
            (0.14, 0.47, 0.68),
            2402,
            256,
            1460,
            3510,
        )
        light(
            "Long drop",
            (12310, -2950, -4670),
            (13470, -4960, -3420),
            (0.118, 0.35, 0.74),
            1538,
            261,
            1190,
            3970,
        )
