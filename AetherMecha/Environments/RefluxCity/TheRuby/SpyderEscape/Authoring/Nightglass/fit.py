"""Fit the shelter's return rack to the isolated map and use the Pressure House finishes."""

from pathlib import Path
import unreal as u
import gc

G = "/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Nightglass"


def fit():
    levels = u.get_editor_subsystem(u.LevelEditorSubsystem)
    assert levels.load_level(G + "/L_Exchange")
    E = u.EditorAssetLibrary
    A = u.get_editor_subsystem(u.EditorActorSubsystem)
    u.SystemLibrary.execute_console_command(
        None, "Interchange.FeatureFlags.Import.FBX 0"
    )
    task = u.AssetImportTask()
    name = "SM_RM_LockReturn"
    task.filename = str(Path(__file__).resolve().parent / "Source" / (name + ".fbx"))
    task.destination_path = G
    task.automated = task.replace_existing = task.save = True
    opts = u.FbxImportUI()
    for k, v in dict(
        automated_import_should_detect_type=False,
        mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,
        import_mesh=True,
        import_as_skeletal=False,
        import_materials=False,
        import_textures=False,
    ).items():
        opts.set_editor_property(k, v)
    opts.static_mesh_import_data.combine_meshes = True
    opts.static_mesh_import_data.auto_generate_collision = False
    opts.static_mesh_import_data.set_editor_property("generate_lightmap_u_vs", False)
    opts.static_mesh_import_data.normal_import_method = (
        u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    )
    task.options = opts
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    mesh = E.load_asset(G + "/" + name)
    assert mesh and mesh.get_num_triangles(0) > 30000
    slots = list(mesh.static_materials)
    for s in slots:
        m = E.load_asset(
            "/Game/AetherMecha/Research/PressureHouse/Finishes/MI_"
            + str(s.material_slot_name)
        )
        assert m
        s.material_interface = m
    mesh.static_materials = slots
    assert E.save_loaded_asset(mesh, False)
    label = "Nightglass / shutter return and vent guards"
    actor = next(
        (a for a in A.get_all_level_actors() if a.get_actor_label() == label), None
    )
    if not actor:
        actor = A.spawn_actor_from_object(mesh, u.Vector(0, 0, 0))
    actor.set_actor_label(label)
    pos, ext = actor.get_actor_bounds(False)
    print("GUARDS", pos, ext)
    assert abs(abs(pos.y) - 3300) < 140 and abs(pos.x) < 1 and abs(ext.z - 213) < 20
    if pos.y < 0:
        actor.set_actor_rotation(u.Rotator(yaw=180), False)
    assert levels.save_current_level()


fit()
gc.collect()
u.SystemLibrary.collect_garbage()
print("NINE_READY fittings")
