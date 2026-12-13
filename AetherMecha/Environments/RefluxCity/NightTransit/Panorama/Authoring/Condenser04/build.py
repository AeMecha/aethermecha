"""Build the production candidate from the archived Ethereal B surface benchmark."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from presets import HERE, b, u, OLD, F
from review_views import fix, constant, SOURCE
import finishes


def load_model(name):
    u.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX 0")
    task = u.AssetImportTask()
    task.filename = str(HERE / "Source" / (name + ".fbx"))
    task.destination_path = F
    task.automated = True
    task.save = True
    task.replace_existing = True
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
    opts.static_mesh_import_data.normal_import_method = u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    task.options = opts
    b.TOOLS.import_asset_tasks([task])
    sm = b.E.load_asset(F + "/" + name)
    assert sm.get_num_triangles(0) > 120
    return sm


def build():
    level = F + "/L_Condenser04"
    if not b.E.does_asset_exist(level):
        assert b.LEVEL.load_level(OLD + "/L_SurfaceBenchmark")
        assert u.EditorLoadingAndSavingUtils.save_map(b.EDITOR.get_editor_world(), level)
    assert b.LEVEL.load_level(level)
    assert b.EDITOR.get_editor_world().get_path_name().split(".")[0] == level
    actors = b.ACTORS.get_all_level_actors()
    for a in actors:
        if str(a.get_folder_path()) == "Condenser 04 / production retrofit":
            b.ACTORS.destroy_actor(a)
    warehouse = next(
        a for a in actors if a.get_actor_label() == "Condenser 04 / old shell and roof leases"
    )
    mats = finishes.build()
    sm = load_model("SM_C04_Retrofit")
    wheel = load_model("SM_C04_Wheel")
    for model in (sm, wheel):
        slots = list(model.static_materials)
        for slot in slots:
            slot.material_interface = mats[str(slot.material_slot_name)]
        model.static_materials = slots
        b.save(model)
    actor = b.ACTORS.spawn_actor_from_class(
        u.StaticMeshActor, warehouse.get_actor_location(), warehouse.get_actor_rotation()
    )
    actor.static_mesh_component.set_static_mesh(sm)
    actor.set_actor_label("Condenser 04 / extraction plant and north lights")
    folder = "Condenser 04 / production retrofit"
    actor.set_folder_path(folder)
    # Two low-range practical returns, enclosed by the existing structure.
    for label, offset, target, color, power, w, h, radius in (
        (
            "North-light / blower return",
            (-1450, -495, 1641),
            (-1150, -90, 1450),
            (0.44, 0.72, 0.78),
            182,
            118,
            28,
            920,
        ),
        (
            "Gallery / shift bench",
            (-460, -220, 661),
            (-560, -768, 494),
            (1, 0.55, 0.32),
            470,
            220,
            55,
            780,
        ),
    ):
        o = warehouse.get_actor_location()

        def loc(v):
            return (o.x + v[0], o.y + v[1], o.z + v[2])

        c = b.lamp(label, loc(offset), loc(target), color, power, w, h, radius, 0.11)
        c.get_owner().set_folder_path(folder)
    seq = b.dup(OLD + "/LS_SurfaceBenchmark", F + "/LS_Condenser04")
    for a in b.ACTORS.get_all_level_actors():
        if isinstance(a, u.LevelSequenceActor):
            a.set_sequence(seq)
    loc = warehouse.get_actor_location() + b.V(-1205, -172, 1448)
    rotor = b.ACTORS.spawn_actor_from_class(u.StaticMeshActor, loc)
    rotor.set_actor_label("Condenser 04 / belt driven impeller")
    rotor.set_folder_path(folder)
    rotor.static_mesh_component.set_mobility(u.ComponentMobility.MOVABLE)
    rotor.static_mesh_component.set_static_mesh(wheel)
    rotor.set_actor_enable_collision(False)

    def bind_rotor(q):
        prior = [k for k in q.get_bindings() if str(k.get_display_name()) == rotor.get_actor_label()]
        for k in prior:
            k.remove()
        binding = q.add_possessable(rotor)
        section = binding.add_track(u.MovieScene3DTransformTrack).add_section()
        section.set_range(-96, q.get_playback_end() + 2)
        channels = section.get_all_channels()
        for ch, v in zip(channels, (*loc.to_tuple(), 0.0, 0.0, 0.0, 1.0, 1.0, 1.0)):
            ch.set_default(v)
        for f in (-96, q.get_playback_end() + 2):
            channels[4].add_key(
                u.FrameNumber(f), 4.35 * f, interpolation=u.MovieSceneKeyInterpolation.LINEAR
            )

    bind_rotor(seq)
    fix(seq)
    b.save(seq)
    assert b.LEVEL.save_current_level()
    for view, pos, t in [
        ("Drive", (12275, 930, 2440), (13290, 2900, 1945)),
        ("Gallery", (13290, 920, 1430), (14350, 2600, 1030)),
        ("Elevation", (12500, -1220, 2370), (14300, 2700, 1250)),
    ]:
        q = b.dup(F + "/LS_Condenser04", F + "/LS_" + view)
        bind_rotor(q)
        fix(q)
        cam = next(k for k in q.get_bindings() if str(k.get_display_name()) == SOURCE)
        rot = u.MathLibrary.find_look_at_rotation(b.V(*pos), b.V(*t))
        for ch, v in zip(
            cam.find_tracks_by_type(u.MovieScene3DTransformTrack)[0]
            .get_sections()[0]
            .get_all_channels(),
            (*pos, rot.roll, rot.pitch, rot.yaw),
        ):
            constant(ch, v)
        child = next(k for k in q.get_bindings() if k.get_parent() == cam)
        for tr in child.find_tracks_by_type(u.MovieSceneFloatTrack):
            if str(tr.get_display_name()) == "ManualFocusDistance":
                constant(tr.get_sections()[0].get_all_channels()[0], (b.V(*pos) - b.V(*t)).length())
        b.save(q)
    print(
        "CONDENSER_BUILT",
        sm.get_num_triangles(0),
        sm.get_bounds(),
        sm.get_num_uv_channels(0) if hasattr(sm, "get_num_uv_channels") else "UVs in source",
    )


if __name__ == "__main__":
    build()
