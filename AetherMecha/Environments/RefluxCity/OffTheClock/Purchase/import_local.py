"""Import into the local package only. Never save the shared rig."""


def ingest(b, u, G, load, HERE, raw, actor):
    import json, hashlib

    u.SystemLibrary.execute_console_command(
        None, "Interchange.FeatureFlags.Import.FBX 0"
    )
    d = json.loads((HERE.parent / "Accord/UE.json").read_text())
    old = load(d["mesh"].split(".")[0])
    palette = {k: load(v.split(".")[0]) for k, v in d["materials"].items()}
    name = "SK_Ryder_Purchase"
    stamp = raw / "skin.stamp"
    digest = hashlib.sha256((HERE / (name + ".fbx")).read_bytes()).hexdigest()
    if (
        not stamp.exists()
        or stamp.read_text() != digest
        or not u.EditorAssetLibrary.does_asset_exist(G + "/" + name)
    ):
        opts = u.FbxImportUI()
        for k, v in dict(
            automated_import_should_detect_type=False,
            mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH,
            import_as_skeletal=True,
            import_mesh=True,
            import_animations=False,
            import_materials=False,
            import_textures=False,
            create_physics_asset=False,
            skeleton=old.skeleton,
        ).items():
            opts.set_editor_property(k, v)
        data = opts.skeletal_mesh_import_data
        for k, v in dict(
            import_morph_targets=True,
            normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS,
            threshold_position=0.00001,
            morph_threshold_position=0.00001,
        ).items():
            data.set_editor_property(k, v)
        t = u.AssetImportTask()
        t.filename = str(HERE / (name + ".fbx"))
        t.destination_path = G
        t.destination_name = name
        t.replace_existing = True
        t.automated = True
        t.save = False
        t.options = opts
        b.TOOLS.import_asset_tasks([t])
    mesh = load(G + "/" + name)
    assert mesh and mesh.skeleton == old.skeleton
    got = set(map(str, mesh.get_all_morph_target_names()))
    print("SHAPES", len(got), got - set(d["morphs"]))
    assert set(d["morphs"]) <= got and len(got) == 64 + len(
        json.loads((raw / "Drape.json").read_text())
    )
    slots = list(mesh.materials)
    for slot in slots:
        k = str(slot.material_slot_name).split(".")[0]
        slot.material_interface = palette[k]
        assert slot.material_interface, k
    mesh.materials = slots
    b.save(mesh)
    stamp.write_text(digest)
    sk = actor.skeletal_mesh_component
    sk.set_skeletal_mesh_asset(mesh)
    for i, s in enumerate(slots):
        sk.set_material(i, s.material_interface)
