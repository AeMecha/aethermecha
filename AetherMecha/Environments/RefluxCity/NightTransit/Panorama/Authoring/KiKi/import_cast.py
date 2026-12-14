import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stagekit import *


def ingest(n, d):
    old = load(PRE + "/SK_" + n + "_Cast")
    palette = {str(s.material_slot_name): s.material_interface for s in old.materials}
    name = "SK_" + n + "_KiKi"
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
    missing = set(d["morphs"]) - got
    print("MORPHS", n, len(got), list(missing)[:1], list(got)[:2])
    assert not missing and len(got) == 64
    slots = list(mesh.materials)
    for slot in slots:
        k = str(slot.material_slot_name).split(".")[0]
        slot.material_interface = palette[k]
        assert slot.material_interface, k
    mesh.materials = slots
    b.save(mesh)
    return dict(
        name=n,
        asset=mesh.get_path_name(),
        skeleton=mesh.skeleton.get_path_name(),
        morphs=sorted(got),
        slots=[str(s.material_slot_name) for s in slots],
    )


u.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX 0")
out = [
    ingest(n, d)
    for n, d in json.loads(
        (HERE.parent / "Cast" / "Unreal_sources.json").read_text()
    ).items()
]
(HERE / "Imported.json").write_text(json.dumps(out, indent=1))
print("WARMTH_READY", G)
