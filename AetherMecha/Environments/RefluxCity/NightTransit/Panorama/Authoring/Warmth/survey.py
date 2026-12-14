from pathlib import Path
import sys, json

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here.parent / "Condenser04")]
from presets import u, b

base = b.P.rsplit("/", 1)[0]


def survey(root, level, title):
    assert b.LEVEL.load_level(root + "/L_" + level)
    seq = u.load_asset(root + "/LS_" + title)
    world = b.EDITOR.get_editor_world()
    data = dict(tracks=[], actors={}, missing=[], names={}, tracks_master=[])
    for t in seq.get_tracks():
        for s in t.get_sections():
            item = [
                t.get_class().get_name(),
                str(t.get_display_name()),
                s.get_start_frame() if s.has_start_frame() else None,
                s.get_end_frame() if s.has_end_frame() else None,
            ]
            if isinstance(t, u.MovieSceneCameraCutTrack):
                item.append(
                    str(
                        seq.find_binding_by_id(
                            s.get_camera_binding_id().get_editor_property("guid")
                        ).get_display_name()
                    )
                )
            data["tracks_master"].append(item)
    for k in seq.get_bindings():
        objs = seq.locate_bound_objects(k, world)
        name = str(k.get_display_name())
        if not objs:
            data["missing"].append(name)
        p = k.get_parent()
        for tr in k.get_tracks():
            for s in tr.get_sections():
                rec = [
                    str(p.get_display_name()) if p.is_valid() else "",
                    name,
                    str(tr.get_display_name()),
                    s.get_start_frame(),
                    s.get_end_frame(),
                ]
                if isinstance(tr, u.MovieSceneSkeletalAnimationTrack):
                    rec.extend([s.params.animation.get_name(), s.params.play_rate])
                data["tracks"].append(rec)
    for a in b.ACTORS.get_all_level_actors():
        n = a.get_actor_label()
        if isinstance(a, u.SkeletalMeshActor) and n.startswith(
            ("Jay / observation", "Ryder / aisle")
        ):
            data["names"][n] = [
                str(k)
                for k in a.skeletal_mesh_component.get_skeletal_mesh_asset().get_all_morph_target_names()
            ]
        if (
            isinstance(a, u.StaticMeshActor)
            and "NightCar" in str(a.static_mesh_component.static_mesh)
            or n.startswith(
                (
                    "Ryder /",
                    "Jay /",
                    "Passenger car",
                    "Night local / coach",
                    "Night local / fitted",
                    "Neoma",
                    "PH09 Running",
                    "06 /",
                )
            )
        ):
            c = a.get_component_by_class(u.MeshComponent)
            data["actors"][n] = [
                a.get_actor_location().to_tuple(),
                str(a.get_class().get_name()),
                {
                    str(slot): c.get_material(i).get_name() if c.get_material(i) else ""
                    for i, slot in enumerate(c.get_material_slot_names())
                }
                if c
                else None,
            ]
    (here / (level + "Inventory.json")).write_text(
        json.dumps(data, indent=1, default=lambda x: x.export_text()) + "\n"
    )


survey(base, "NightTransit", "Jay_NightTransit")
survey(b.P + "/Passage", "Passage", "Passage")
survey(b.P + "/NightMarket", "Wide", "Wide")
print("WARMTH_READY")
