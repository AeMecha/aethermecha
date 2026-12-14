from pathlib import Path


def rigging(b, u, G, mats, parts):
    src = Path(__file__).with_name("Source")
    ph = "/Game/AetherMecha/Research/PressureHouse/Finishes/"
    u.SystemLibrary.execute_console_command(
        None, "Interchange.FeatureFlags.Import.FBX 0"
    )
    raw = (
        Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
        / "MovieRenders/PerformanceV2"
    )
    for part in parts:
        f = src / ("SM_RM_" + part + ".fbx")
        assert f.is_file(), f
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
        assert mesh and mesh.get_num_triangles(0) > 10
        slots = list(mesh.static_materials)
        for i, slot in enumerate(slots):
            key = str(slot.material_slot_name)
            m = mats.get(key)
            if not m:
                path = ph + "MI_" + key
                if not b.E.does_asset_exist(path):
                    path = b.D + "/SurfaceBenchmark/Materials/MI_" + key
                m = u.load_asset(path)
            assert m, key
            slot.material_interface = m
        mesh.static_materials = slots
        b.save(mesh)
        flag.touch()
