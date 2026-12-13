"""Assert that the scoped Episode candidate inherited the actual master and animation curves."""

from pathlib import Path
import sys, json

sys.path.insert(0, str(Path(__file__).resolve().parent))
from presets import b, u, OLD, F, HERE

result = (
    next(p for p in HERE.parents if (p / "Renders/RefluxCity").is_dir())
    / "Renders/RefluxCity/NightTransit/UpperLine/Condenser04"
)


def snapshot(package, level, cut):
    assert b.LEVEL.load_level(package + "/" + level)
    world = b.EDITOR.get_editor_world()
    seq = u.load_asset(package + "/" + cut)
    actors = {a.get_name(): a for a in b.ACTORS.get_all_level_actors()}
    geom = {}
    curves = []
    master = []
    lighting = {}
    rotor = []
    for a in actors.values():
        if isinstance(a, u.Light):
            light = a.light_component
            lighting[a.get_name()] = (
                a.get_actor_transform().export_text(),
                light.get_editor_property("intensity"),
                tuple(getattr(light.get_editor_property("light_color"), c) for c in "rgba"),
                light.get_editor_property("volumetric_scattering_intensity"),
            )
        if isinstance(a, u.StaticMeshActor) and a.static_mesh_component.static_mesh:
            c = a.static_mesh_component
            geom[a.get_name()] = (
                a.get_actor_transform().export_text(),
                c.static_mesh.get_path_name(),
                [v.get_path_name() if v else None for v in c.get_materials()],
            )
    for k in seq.get_bindings():
        parent = k if not k.get_parent().is_valid() else k.get_parent()
        obj = seq.locate_bound_objects(parent, world)[0]
        if obj.get_actor_label() == "Condenser 04 / belt driven impeller":
            channel = (
                k.find_tracks_by_type(u.MovieScene3DTransformTrack)[0]
                .get_sections()[0]
                .get_all_channels()[4]
            )
            rotor.append(
                [(key.get_time().frame_number.value, key.get_value()) for key in channel.get_keys()]
            )
            continue
        for tr in k.get_tracks():
            for s in tr.get_sections():
                keys = []
                for ch in s.get_all_channels():
                    if (
                        hasattr(ch, "get_keys")
                        and hasattr(ch, "has_default")
                        and ch.get_class().get_name() != "MovieSceneScriptingObjectPathChannel"
                    ):
                        keys.append(
                            (
                                [
                                    (key.get_time().frame_number.value, str(key.get_value()))
                                    for key in ch.get_keys()
                                ],
                                str(ch.get_default()) if ch.has_default() else None,
                            )
                        )
                curves.append(
                    (
                        obj.get_name(),
                        str(k.get_display_name()),
                        tr.get_class().get_name(),
                        s.get_start_frame(),
                        s.get_end_frame(),
                        keys,
                    )
                )
    for tr in seq.get_tracks():
        for sec in tr.get_sections():
            item = [tr.get_class().get_name(), sec.get_start_frame(), sec.get_end_frame()]
            if isinstance(tr, u.MovieSceneAudioTrack):
                item.append(sec.get_sound().get_path_name())
            if isinstance(tr, u.MovieSceneMediaTrack):
                item.extend(
                    [sec.media_texture.get_path_name(), sec.media_source.get_path_name(), sec.looping]
                )
            if isinstance(tr, u.MovieSceneCameraCutTrack):
                bind = seq.find_binding_by_id(sec.get_camera_binding_id().get_editor_property("guid"))
                item.append(seq.locate_bound_objects(bind, world)[0].get_name())
            master.append(item)
    return (
        geom,
        sorted(curves, key=str),
        sorted(master, key=str),
        {
            a.get_actor_label(): a.get_class().get_name()
            for a in actors.values()
            if str(a.get_folder_path()) == "Condenser 04 / production retrofit"
        },
        lighting,
        rotor,
    )


old = snapshot(OLD, "L_SurfaceBenchmark", "LS_SurfaceBenchmark")
new = snapshot(F, "L_Condenser04", "LS_Condenser04")
assert all(new[0].get(k) == v for k, v in old[0].items())
assert old[1:3] == new[1:3]
assert len(new[0]) == len(old[0]) + 2
assert len(new[3]) == 4
assert all(new[4].get(k) == v for k, v in old[4].items())
assert len(new[4]) == len(old[4]) + 2
assert len(new[5]) == 1 and len(new[5][0]) == 2
result.mkdir(parents=True, exist_ok=True)
(result / "Sequence_audit.json").write_text(
    json.dumps(
        dict(
            inherited_static_actors=len(old[0]),
            inherited_binding_sections=len(old[1]),
            master_sections=new[2],
            matched_all_original_transforms_meshes_materials_and_curves=True,
            slice_actors=new[3],
            inherited_lights=len(old[4]),
            rotor_pitch_keys=new[5][0],
        ),
        indent=2,
    )
)
print("SLICE_AUDIT_OK", len(old[0]), len(old[1]), new[3])
