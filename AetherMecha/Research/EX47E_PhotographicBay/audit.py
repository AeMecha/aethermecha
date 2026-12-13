"""Compare the rig, bound actor identities, and every transform sample in the two saved levels."""

import hashlib
import json
from pathlib import Path
import unreal as u

root = Path(__file__).resolve().parent
out = root.parents[1] / "Renders/Research" / root.name
prefix = "/Game/AetherMecha/Research/"
ed = u.get_editor_subsystem(u.UnrealEditorSubsystem)
level = u.get_editor_subsystem(u.LevelEditorSubsystem)


def audit(folder, levelname, sequence):
    assert level.load_level(prefix + folder + "/" + levelname)
    world = ed.get_editor_world()
    seq = u.load_asset(prefix + folder + "/" + sequence)
    rig = {}
    curves = {}
    stats = {"keys": 0, "channels": 0}
    for bd in seq.get_bindings():
        actors = seq.locate_bound_objects(bd, world)
        assert len(actors) == 1
        a = actors[0]
        label = a.get_actor_label()
        if isinstance(a, u.StaticMeshActor):
            c = a.static_mesh_component
            rig[label] = [
                c.static_mesh.get_path_name(),
                [
                    c.get_material(i).get_path_name() if c.get_material(i) else None
                    for i in range(c.get_num_materials())
                ],
            ]
        elif isinstance(a, u.CineCameraActor):
            cc = a.get_cine_camera_component()
            pp = cc.post_process_settings
            camera = {
                "lens_mm": cc.current_focal_length,
                "fstop": cc.current_aperture,
                "focus_cm": cc.focus_settings.manual_focus_distance,
                "shutter_amount": pp.motion_blur_amount,
                "exposure_bias": pp.auto_exposure_bias,
                "physical_camera_exposure": pp.auto_exposure_apply_physical_camera_exposure,
            }
        else:
            raise RuntimeError(label)
        state = []
        for track in bd.get_tracks():
            for section in track.get_sections():
                for ch in section.get_all_channels():
                    keys = []
                    for key in ch.get_keys():
                        time = key.get_time(time_unit=u.MovieSceneTimeUnit.TICK_RESOLUTION)
                        keys.append(
                            [
                                time.frame_number.value,
                                time.sub_frame,
                                float(key.get_value()),
                                str(key.get_interpolation_mode()),
                            ]
                        )
                    state.append(
                        [str(ch.get_editor_property("channel_name")), ch.get_default(), keys]
                    )
                    stats["keys"] += len(keys)
                    stats["channels"] += 1
        curves[label] = state
    return rig, curves, stats, camera


a, x, counts, orig = audit("EX47E_LoadTransfer", "L_LoadTransfer", "LS_LoadTransfer")
b, y, d, new = audit("EX47E_PhotographicBay", "L_ServiceLight", "LS_ServiceLight")
assert a == b and x == y and counts == d


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


report = dict(
    identical_meshes_and_material_overrides=len(a),
    identical_animated_bindings=len(x),
    equal_transform_channels=counts["channels"],
    equal_transform_keys=counts["keys"],
    mesh_material_digest=digest(a),
    animation_digest=digest(x),
    old_camera=orig,
    new_camera=new,
)
(out / "StageAudit.json").write_text(json.dumps(report, indent=2))
print("STAGE_AUDITED", report)
