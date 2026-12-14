"""A single repeatable grey-room inspection setup. Separate world from the train."""

import sys, math
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stagekit import *

R = u.Rotator
actors = b.ACTORS


def make():
    if b.E.does_asset_exist(G + "/L_Study"):
        b.LEVEL.load_level(G + "/L_Study")
        return load(G + "/LS_Study")
    assert b.LEVEL.new_level(G + "/L_Study", False)
    seq = b.asset(G, "LS_Study", u.LevelSequence, u.LevelSequenceFactoryNew)
    seq.set_display_rate(u.FrameRate(24, 1))
    seq.set_playback_start(0)
    seq.set_playback_end(6)
    cuts = seq.add_track(u.MovieSceneCameraCutTrack)
    pp = actors.spawn_actor_from_class(u.PostProcessVolume, V())
    pp.set_editor_property("unbound", True)
    cfg = pp.get_editor_property("settings")
    for k, v in dict(
        auto_exposure_min_brightness=0.0,
        auto_exposure_max_brightness=0.0,
        auto_exposure_bias=-1.36,
        bloom_intensity=0.0,
        vignette_intensity=0.0,
        motion_blur_amount=0.0,
    ).items():
        cfg.set_editor_property("override_" + k, True)
        cfg.set_editor_property(k, v)
    pp.set_editor_property("settings", cfg)
    for i, n in enumerate(SEATS):
        center = V(0, i * 800, 0)
        a = actors.spawn_actor_from_class(u.SkeletalMeshActor, center, R(yaw=-90))
        a.set_actor_label(n)
        tgt = center + V(2, 0, 156)
        for p, w, h, power in [
            ((88, -97, 92), 90, 105, 8.0),
            ((75, 108, 12), 95, 110, 3.6),
            ((-75, 27, 100), 65, 38, 8.5),
        ]:
            loc = tgt + V(*p)
            light = actors.spawn_actor_from_class(
                u.RectLight, loc, u.MathLibrary.find_look_at_rotation(loc, tgt)
            )
            comp = light.light_component
            comp.set_mobility(u.ComponentMobility.MOVABLE)
            comp.set_intensity(power)
            comp.set_attenuation_radius(270)
            comp.set_source_width(w)
            comp.set_source_height(h)
        for j, angle in enumerate([0, 42, 90]):
            t = math.radians(angle)
            loc = tgt + V(122 * math.cos(t), 122 * math.sin(t), 4)
            cam = actors.spawn_actor_from_class(
                u.CineCameraActor, loc, u.MathLibrary.find_look_at_rotation(loc, tgt)
            )
            cam.set_actor_label(n + str(angle))
            cc = cam.get_cine_camera_component()
            film = cc.filmback
            film.sensor_width = 36
            film.sensor_height = 36
            cc.filmback = film
            cc.current_focal_length = 79
            cc.current_aperture = 11
            focus = cc.focus_settings
            focus.focus_method = u.CameraFocusMethod.DISABLE
            cc.focus_settings = focus
            key = seq.add_possessable(cam)
            f = 3 * i + j
            sec = cuts.add_section()
            sec.set_range(f, f + 1)
            sec.set_camera_binding_id(seq.get_binding_id(key))
    return seq


def models(after):
    seq = make()
    data = json.loads((HERE / "Unreal_sources.json").read_text())
    undressed = {a.get_actor_label(): a for a in actors.get_all_level_actors()}
    for n in SEATS:
        actor = undressed[n]
        sk = actor.skeletal_mesh_component
        sk.set_skeletal_mesh_asset(
            load(G + "/SK_" + n + "_Cast" if after else data[n]["mesh"])
        )
        sk.set_editor_property("override_materials", [])
        sk.set_forced_lod(1)
        if not after:
            for k, v in data[n]["m"].items():
                if v["path"] != v["orig"]:
                    sk.set_material(sk.get_material_index(k), load(v["path"]))
        if n == "Jay":
            g = undressed.get("Jay fibers") or actors.spawn_actor_from_class(
                u.GroomActor, V()
            )
            g.set_actor_label("Jay fibers")
            gc = g.get_component_by_class(u.GroomComponent)
            gc.set_mobility(u.ComponentMobility.MOVABLE)
            fit = u.Transform()
            fit.scale3d = V(0.89, 0.885, 0.935)
            fit.translation = V(0, 0.1, 9.88)
            head = u.AnimPoseExtensions.get_bone_pose(
                u.AnimPoseExtensions.get_reference_pose(
                    sk.skeletal_mesh_asset.skeleton
                ),
                "J_Bip_C_Head",
                u.AnimPoseSpaces.WORLD,
            )
            snap = u.AttachmentRule.SNAP_TO_TARGET
            g.attach_to_component(sk, "J_Bip_C_Head", snap, snap, snap, False)
            g.set_actor_relative_transform(
                u.MathLibrary.compose_transforms(
                    fit, u.MathLibrary.invert_transform(head)
                ),
                False,
                True,
            )
            gc.set_groom_asset(load(D + "/GR_Jay_CapTuck"))
            gc.set_material(
                0, load(G + "/M_CapFibers" if after else D + "/M_Jay_IndoorFibers")
            )
    c.save(seq)
