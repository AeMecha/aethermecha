"""Local dressing for the vertical return shot. All locations are world cm."""

from pathlib import Path


def stage(b, u, actors, folder, G):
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
        actor.set_actor_label("Drop / " + name)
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
        c = b.lamp("Drop / " + name, p, t, color, power, w, h, r, 0.54)
        c.get_owner().set_folder_path(folder)
        return c

    # Another length of PH09's existing deck follows the approach, meeting at X=17100.
    for n in ["Local rail 9", "Local rail 10", "Local rail 11", "Pier 10"] + [
        "Night local / bolted girder " + str(i) for i in range(17, 21)
    ]:
        actors[n].set_actor_hidden_in_game(True)
    place("Approach", "PH_LineGirders", (20500, 729, -14.95))
    light(
        "Deck rib",
        (18320, -1260, 620),
        (19000, 0, -115),
        (0.075, 0.31, 0.66),
        515,
        2460,
        110,
        2140,
    )
    light(
        "Commuter",
        (17445, -415, 570),
        (16775, -12, 220),
        (0.24, 0.54, 0.78),
        204,
        430,
        60,
        1090,
    )
    light(
        "Cables",
        (17825, -4050, -650),
        (17075, -4400, 155),
        (0.051, 0.37, 0.66),
        160,
        140,
        550,
        1520,
    )
    # SceneColor is missing behind the production screen-space bubble in Path Tracer.
    # Stage the existing curved surface with the gallery laminate on this actor alone.
    lead = actors["Azure Gate lead / Body"].static_mesh_component
    pane = u.load_asset(
        b.P + "/LookDevelopment/SurfaceBenchmark/Materials/MI_TransitLaminate"
    )
    assert pane
    slot = lead.get_material_index("Windshield")
    assert slot >= 0 and lead.get_material(slot).get_name() in (
        "M_NightPressureGlass",
        "MI_TransitLaminate",
    )
    lead.set_material(slot, pane)
    light(
        "Skylight strip",
        (17060, 310, 912),
        (16600, 0, 186),
        (0.17, 0.61, 0.96),
        1620,
        1250,
        38,
        1460,
    )
    # Face the inbound train with the existing vertical banner.
    place("Inlet display", "VesperExchange", (18110, 5450, -5680), 9, 1.0)
    actors["PH09 Transfer riser"].set_actor_hidden_in_game(True)
    place("Pumping stack", "CisternLeases", (20100, 2050, -10200), -17, 1.1)
    place("Mains", "TwinReturn", (14100, 0, -11130), -9, 1.12)
    place("Deep lift", "LiftTower", (11600, -430, -11600), 11, 1.3)
    place("Lamp ward", "TwinReturn", (21870, -1520, -9670), -46, 1)
    place("West return", "CisternLeases", (12620, -3090, -10550), 52, 0.93)
    place("Hall below", "BG_ExchangeSpan", (17000, -15400, -9000), 0, (1.55, 1, 1.13))
    place("Low line", "ReturnViaduct", (15900, -3300, -12800), -62)
    place(
        "South spine", "BG_UtilitySpine", (17100, -12200, -12500), 7, (1.75, 1.2, 1.3)
    )
    place("Pitwall", "BG_CliffWard", (17000, -37400, -19700), 0, (1.0, 1.0, 1.42))
    place("Low leases", "LeaseSteps", (17000, -3200, -23500), -7, 1.45)
    light(
        "VESPER bracket",
        (17800, 3590, 790),
        (18300, 5280, 190),
        (0.08, 0.71, 1),
        4800,
        1300,
        1480,
        2910,
    )
    light(
        "Crossfeed",
        (17790, -1200, -4750),
        (14750, 0, -4170),
        (0.08, 0.37, 1),
        4200,
        900,
        1790,
        5650,
    )
    for n in ["Infill / lift shaft", "Lower ward / (0, 10)", "PH09 Near return"]:
        actors[n].set_actor_hidden_in_game(True)
    place("Archive facade", "PressureBoard", (15840, 932, 1660), 16, 0.77)
    place("Archive", "TwinReturn", (15700, 2070, -4400), 16, 1.05)
    place("East bank", "CisternLeases", (22850, 2320, -6350), -20, 0.94)
    place("Lower reds", "PressureBoard", (20860, -1680, -4300), -49, 1.12)
    place("Substation", "TwinReturn", (23900, -2100, -18300), -30, 1.20)
    place("West hoist", "LiftTower", (10250, -4400, -16900), 23, 1.54)
    place("South hoist", "CisternLeases", (14400, -4950, -18200), 95, 0.91)
    place("Link", "BG_ExchangeSpan", (9500, -23600, -12620), -20, (1.37, 1.5, 1.08))
    place("Lower hoist", "TwinReturn", (19780, -4370, -22400), -42, 1.11)
    place("Distant signal", "TwinReturn", (14780, -1290, -28800), 80, 1.34)
    place("Lease lights", "CisternLeases", (17700, 1400, -28700), 12, 1.02)
    place("West pump", "Retorts", (14240, -2910, -21900), -7, 0.94)
    light(
        "Indicator",
        (15940, 590, 1560),
        (15950, 1490, 1720),
        (1, 0.025, 0.012),
        265,
        500,
        740,
        1600,
    )
    light(
        "Neighbour",
        (18510, 4080, 190),
        (16210, 2800, 1100),
        (0.06, 0.53, 0.97),
        9200,
        1300,
        2000,
        4420,
    )
    light(
        "Rim",
        (20210, -2340, -3610),
        (22050, -1610, -4010),
        (0.066, 0.40, 1),
        980,
        310,
        950,
        3600,
    )
    light(
        "Return",
        (16380, -3750, -1810),
        (16950, -2020, -3100),
        (0.10, 0.39, 0.84),
        1300,
        2140,
        370,
        3570,
    )
    light(
        "Deep",
        (15730, -1220, -14800),
        (17780, 1500, -19640),
        (0.06, 0.47, 1),
        7830,
        1100,
        3370,
        8710,
    )
    light(
        "Windows",
        (18440, -2850, -8990),
        (15930, -3600, -14100),
        (0.09, 0.34, 1),
        6520,
        1400,
        2250,
        7860,
    )
    light(
        "Port",
        (12500, -1200, -9790),
        (13100, -3020, -5550),
        (0.035, 0.28, 1.12),
        3800,
        1230,
        2155,
        6940,
    )
    light(
        "Cant",
        (21040, -1800, -6800),
        (19430, -1200, -3800),
        (0.036, 0.29, 0.91),
        1880,
        1030,
        2160,
        4950,
    )
    place("Border watch", "Neon_Relay", (13090, -3620, -5600), 26, 0.97)
    for n in ["Lower ward / (0, 9)", "Condenser / transfer gallery"]:
        actors[n].set_actor_hidden_in_game(True)
    light(
        "Over the cab",
        (16740, -960, 1350),
        (16080, 0, 215),
        (0.16, 0.55, 0.78),
        680,
        2340,
        110,
        2200,
    )
    light(
        "Deck return",
        (17420, 780, 130),
        (17600, -350, 240),
        (0.035, 0.45, 1),
        620,
        1800,
        320,
        2000,
    )
    light(
        "Top light",
        (11700, -1020, 2380),
        (14300, 750, 1100),
        (0.12, 0.4, 0.77),
        5400,
        1470,
        2500,
        4620,
    )
    place("Downline offices", "CisternLeases", (16400, 930, -13620), 7, 1.24)
    place("Machine shaft", "TwinReturn", (15000, -4140, -23500), -15, 1.21)
    place("West return low", "CisternLeases", (11980, -2720, -18300), -62, 1.14)
    place("C1", "TwinReturn", (18100, -1680, -15900), -11, 0.84)
    place("C2", "LiftTower", (21000, -3800, -18600), -11, 1.24)
    place("C3", "KG_TerracedHomes", (16060, -5980, -12600), 76, 1.14)
    place("Far line", "ReturnViaduct", (17200, -2550, -19400), 37, 0.87)
    place("Lower arcade", "LeaseSteps", (16600, -400, -18730), 2, 1.01)
    light(
        "Bracket glint",
        (16640, -3420, 2470),
        (17250, -4250, 1790),
        (0.16, 0.52, 0.87),
        613,
        93,
        356,
        2300,
    )
    light(
        "Line maint",
        (19800, -1740, 930),
        (20180, -2720, 1900),
        (0.14, 0.41, 0.73),
        210,
        65,
        340,
        2280,
    )
    light(
        "Seat",
        (16490, -1190, -2110),
        (15830, 0, -2450),
        (0.12, 0.37, 0.59),
        783,
        680,
        190,
        2580,
    )
    light(
        "Edge",
        (19440, -2500, -2140),
        (19200, -1120, -2160),
        (0.11, 0.52, 1),
        745,
        720,
        85,
        2310,
    )
    light(
        "Far backlight",
        (13640, -1060, -14210),
        (16120, -3310, -11300),
        (0.09, 0.27, 1),
        8900,
        1620,
        230,
        5600,
    )
    # Snapshot of the maintenance service on the measured crossfall of the curved return.
    import math

    for i, x in enumerate([4140, 3330, 2530]):
        y = -2400 + 250 * math.sin(x / 3000) + 1400 * math.sin(x / 6400)
        t = math.radians(-6)
        yaw = (
            math.degrees(
                math.atan(0.08333 * math.cos(x / 3000) + 0.21875 * math.cos(x / 6400))
            )
            - 6
        )
        pt = (
            15800 + x * math.cos(t) - y * math.sin(t),
            640 + x * math.sin(t) + y * math.cos(t),
            -2466 + x * 0.025,
        )
        a = place(
            "Service " + str(i), "Fleet_BranchCoach" if i else "Fleet_Branch", pt, yaw
        )
        a.set_actor_rotation(u.Rotator(yaw=yaw, pitch=1.39), False)
    light(
        "Signal reflection",
        (18600, -1610, -1660),
        (18870, -1090, -2250),
        (1, 0.058, 0.019),
        171,
        200,
        55,
        1310,
    )
    light(
        "Brake lamps",
        (17600, -1280, -2300),
        (17080, -1380, -2450),
        (1, 0.055, 0.05),
        32,
        160,
        48,
        940,
    )
    light(
        "Blue reflection",
        (16730, -870, 550),
        (16950, 0, 215),
        (0.13, 0.54, 0.93),
        550,
        90,
        430,
        1640,
    )
    light(
        "Hoist",
        (18430, -5000, 2670),
        (17240, -4510, 1040),
        (0.19, 0.47, 0.70),
        452,
        141,
        772,
        2790,
    )
    light(
        "Red edge",
        (17910, -5100, 1630),
        (17170, -4510, 740),
        (1, 0.085, 0.028),
        320,
        60,
        180,
        1780,
    )
    light(
        "Return level",
        (17830, -3440, -15770),
        (15140, -1840, -19020),
        (0.05, 0.43, 1),
        13300,
        1740,
        1880,
        9150,
    )
    light(
        "Low signal",
        (18800, -1350, -9540),
        (17440, -2280, -11180),
        (0.97, 0.06, 0.01),
        340,
        326,
        760,
        3280,
    )
    light(
        "Left rim",
        (18550, -1840, 3060),
        (19660, -2410, 3030),
        (0.065, 0.41, 0.69),
        430,
        50,
        440,
        2010,
    )
    light(
        "Truss return",
        (18470, -3420, 1210),
        (17250, -4330, 1030),
        (0.03, 0.28, 0.89),
        1185,
        90,
        560,
        2290,
    )
    light(
        "Upper span",
        (19030, -1120, -280),
        (18200, 0, -25),
        (0.12, 0.58, 0.86),
        1040,
        1860,
        530,
        2410,
    )
    light(
        "Depot lip",
        (19450, 2200, -440),
        (17850, 2890, -630),
        (0.08, 0.65, 0.8),
        615,
        710,
        45,
        1870,
    )
    light(
        "Vent spill",
        (14520, -1380, -5170),
        (15140, -3050, -8830),
        (0.13, 0.56, 0.94),
        5100,
        970,
        1230,
        6610,
    )
    light(
        "Deep aperture",
        (19730, -490, -11310),
        (21060, 2960, -14560),
        (0.14, 0.42, 0.93),
        2600,
        1510,
        2410,
        6010,
    )
    air(b, u, actors, G)


def air(b, u, actors, G):
    volume = actors["Night stock"]
    src = b.D + "/B_Ethereal_Refined/M_DistrictAirRefined"
    dst = b.dup(src, G + "/M_ReturnDepth")
    base = b.M.get_material_property_input_node(
        u.load_asset(src), b.PROP.MP_EMISSIVE_COLOR
    ).get_editor_property("code")
    code = (
        base[: base.index("float vesper=")]
        + Path(__file__).with_name("shaft.ush").read_text()
    )
    node = b.M.get_material_property_input_node(dst, b.PROP.MP_EMISSIVE_COLOR)
    if node.get_editor_property("code") != code:
        node.set_editor_property("code", code)
        b.M.recompile_material(dst)
        b.save(dst)
    pp = volume.get_editor_property("settings")
    layers = pp.weighted_blendables
    assert len(layers.array) == 1 and layers.array[0].object in [u.load_asset(src), dst]
    layers.array = []
    pp.weighted_blendables = layers
    volume.set_editor_property("settings", pp)
    volume.add_or_update_blendable(dst, 1.0)


def rigging(b, u, G, P, folder):
    src = Path(__file__).with_name("Source")
    ph = "/Game/AetherMecha/Research/PressureHouse/Finishes/"
    u.SystemLibrary.execute_console_command(
        None, "Interchange.FeatureFlags.Import.FBX 0"
    )
    for name in ("SM_PH_ShaftSeats", "SM_PH_LineTension"):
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
        assert mesh.get_num_triangles(0) > 5000
        slots = list(mesh.static_materials)
        for slot in slots:
            key = str(slot.material_slot_name)
            m = u.load_asset(
                {
                    "Teal": P + "/MI_LineSteel",
                    "Ochre": P + "/MI_RailPaint",
                    "Window": P + "/M_Window",
                    "Ice": P + "/M_Ice",
                    "Scarlet": P + "/M_Scarlet",
                }.get(key, ph + "MI_" + key)
            )
            assert m, key
            slot.material_interface = m
        mesh.static_materials = slots
        b.save(mesh)
        a = b.ACTORS.spawn_actor_from_class(
            u.StaticMeshActor, b.V(18800, 0, 0), u.Rotator()
        )
        a.set_actor_label("Drop / " + name[6:])
        a.set_folder_path(folder)
        a.static_mesh_component.set_static_mesh(mesh)
        a.set_actor_enable_collision(False)
