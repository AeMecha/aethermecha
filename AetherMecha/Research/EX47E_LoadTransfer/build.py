"""Create the isolated loaded-step set, continuous camera take and two MRQ presets."""

from pathlib import Path
import gzip
import json
import sys
import unreal as u

HERE = Path(__file__).resolve().parent
sys.path.insert(
    0,
    str(
        HERE.parents[1] / "Environments/RefluxCity/NightTransit/Panorama/Authoring/LookDevelopment"
    ),
)
import build_looks as b

F = "/Game/AetherMecha/Research/EX47E_LoadTransfer"
D = "/Game/AetherMecha/Research/EX47E_ServiceCasting"
BAY = "/Game/AetherMecha/Research/MechBay"
V, R = u.Vector, u.Rotator
b.E.make_directory(F)
if not b.E.does_asset_exist(F + "/L_LoadTransfer"):
    assert b.LEVEL.load_level(D + "/L_Bay")
    assert u.EditorLoadingAndSavingUtils.save_map(
        b.EDITOR.get_editor_world(), F + "/L_LoadTransfer"
    )
assert b.LEVEL.load_level(F + "/L_LoadTransfer")
actors = {a.get_actor_label(): a for a in b.ACTORS.get_all_level_actors()}
cam = actors.get("Slab level / loaded step") or actors["Shin / close product camera"]
cam.set_actor_label("Slab level / loaded step")
seq = b.asset(F, "LS_LoadTransfer", u.LevelSequence, u.LevelSequenceFactoryNew)
for tr in seq.get_tracks():
    seq.remove_track(tr)
for bd in seq.get_bindings():
    bd.remove()
seq.set_display_rate(u.FrameRate(24, 1))
seq.set_playback_start(0)
seq.set_playback_end(132)
fps = seq.get_tick_resolution()
assert fps.numerator % (fps.denominator * 48) == 0
half = fps.numerator // (fps.denominator * 48)
frames = [u.FrameNumber(i * half) for i in range(-2, 266)]


def animate(actor, rows):
    root = actor.root_component
    root.set_mobility(u.ComponentMobility.MOVABLE)
    row = rows[2]
    actor.set_actor_location_and_rotation(V(*row[:3]), R(*row[3:6]), False, False)
    actor.set_actor_scale3d(V(*row[6:]))
    binding = seq.add_possessable(actor)
    sec = binding.add_track(u.MovieScene3DTransformTrack).add_section()
    sec.set_range(-48, 135)
    for channel, values in zip(sec.get_all_channels()[:9], zip(*rows)):
        channel.set_default(float(values[0]))
        if max(values) - min(values) < 0.00001:
            continue
        for idx, v in enumerate(values):
            if 0 < idx < len(values) - 1 and v == values[idx - 1] and v == values[idx + 1]:
                continue
            channel.add_key(
                frames[idx],
                float(v),
                time_unit=u.MovieSceneTimeUnit.TICK_RESOLUTION,
                interpolation=u.MovieSceneKeyInterpolation.LINEAR,
            )
    return binding


tracks = json.load(gzip.open(HERE / "Motion.json.gz", "rt"))
for label in sorted(tracks.keys() & actors.keys()):
    animate(actors[label], tracks[label])
unbound = [n for n in actors if n.startswith(("Lantern loader |", "EX-47E |")) and n not in tracks]
assert not unbound, unbound
shin = actors["Lantern loader | ShinStarboard"].static_mesh_component
assert "ServiceCasting" in shin.static_mesh.get_path_name()

# Motivate the cool rake with the existing side inspection light; keep the warm rear gantry.
for label, lm in [
    ("Floor return", 430),
    ("Overhead service softbox", 12800),
    ("Hot rear gantry", 17400),
    ("Inspection glass strip", 1250),
    ("Light through hoist grating", 8300),
]:
    actors[label].light_component.set_intensity(lm)
lamp = actors["Inspection glass strip"]
place, aim = V(192, 85, 144), V(95, -27, 62)
lamp.set_actor_location_and_rotation(
    place, u.MathLibrary.find_look_at_rotation(place, aim), False, False
)
lamp.light_component.set_light_color(u.LinearColor(0.54, 0.74, 1.0, 1))
lamp.light_component.set_editor_property("source_width", 12.0)
lamp.light_component.set_editor_property("source_height", 109.0)
cc = cam.get_cine_camera_component()
fb = cc.filmback
fb.sensor_width, fb.sensor_height = 36.0, 20.25
cc.filmback = fb
cc.current_focal_length = 32.0
cc.current_aperture = 7.1
cc.focus_settings = u.CameraFocusSettings(
    focus_method=u.CameraFocusMethod.MANUAL, manual_focus_distance=295.0
)
pp = cc.post_process_settings
for key, v in [
    ("motion_blur_amount", 0.38),
    ("motion_blur_target_fps", 24),
    ("bloom_intensity", 0.10),
    ("vignette_intensity", 0.0),
]:
    pp.set_editor_property("override_" + key, True)
    pp.set_editor_property(key, v)
cc.post_process_settings = pp
cc.post_process_blend_weight = 1.0
poses = []
for i in range(-2, 266):
    t = max(0.0, min(1.0, i / 262.0))
    s = t * t * (3 - 2 * t)
    start, end = V(265, -253, 27), V(306, -282, 31)
    p = start + (end - start) * s
    target = V(55, 6, 63) + (V(100, -66, 59) - V(55, 6, 63)) * s
    rot = u.MathLibrary.find_look_at_rotation(p, target)
    poses.append([p.x, p.y, p.z, rot.roll, rot.pitch, rot.yaw, 1.0, 1.0, 1.0])
cb = animate(cam, poses)
cut = seq.add_track(u.MovieSceneCameraCutTrack).add_section()
cut.set_range(-48, 135)
cut.set_camera_binding_id(seq.get_binding_id(cb))
b.save(seq)
assert b.LEVEL.save_current_level()
for job in ("Lumen", "Path"):
    cfg = b.dup((BAY + "/MRQ_B") if job == "Lumen" else (D + "/MRQ_Bay"), F + "/MRQ_" + job)
    out = cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
    out.output_resolution = u.IntPoint(960, 540) if job == "Lumen" else u.IntPoint(1920, 1080)
    out.file_name_format = "{frame_number}"
    out.output_directory = u.DirectoryPath(
        "{project_dir}/Saved/MovieRenders/EX47E_LoadTransfer/" + job
    )
    out.use_custom_playback_range = True
    out.custom_start_frame, out.custom_end_frame = 0, 132
    aa = cfg.find_setting_by_class(u.MoviePipelineAntiAliasingSetting)
    aa.spatial_sample_count = 1 if job == "Lumen" else 32
    aa.temporal_sample_count = 4
    aa.engine_warm_up_count = 24
    aa.render_warm_up_count = 4 if job == "Lumen" else 1
    aa.override_anti_aliasing = True
    aa.anti_aliasing_method = u.AntiAliasingMethod.AAM_NONE
    if job == "Path":
        pt = cfg.find_setting_by_class(u.MoviePipelineDeferredPass_PathTracer)
        pt.set_editor_property("reference_motion_blur", True)
    b.save(cfg)
print("LOAD_TRANSFER_READY", len(tracks), len(seq.get_bindings()))
