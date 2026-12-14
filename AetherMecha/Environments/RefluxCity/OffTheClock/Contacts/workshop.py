"""Utilities for two isolated still sets and the delivery mechanism test."""

from pathlib import Path
import unreal as u, sys, math, json

root = Path(__file__).resolve().parent
source = root.parent / "Authoring"
prior = root.parent / "Residence"
pano = root.parents[1] / "NightTransit/Panorama/Authoring"
sys.path[:0] = [str(root), str(prior), str(pano / "Hush"), str(pano / "Warmth")]
from stagekit import b, c, V, M, load, G as RAIL, PRE as CAST
from salvage import rigging
from travel import shutter, count
import finishes

G0 = "/Game/AetherMecha/Cinematics/RefluxCity/OffTheClock"
G = c.G = G0 + "/Contacts"
c.RAW = c.RAW.parent / "Contacts"
c.RAW.mkdir(exist_ok=True)
A = b.ACTORS
R = u.Rotator
P = b.PROP
geo_code = (source / "home.py").read_text()
exec("def spawn(" + geo_code.split("def spawn(")[1].split("def cast(")[0])
exec("def light(" + geo_code.split("def light(")[1].split("def lighting(")[0])
cloud = "/Game/AetherMecha/Environments/RefluxCity/OpeningDream/Grooms/CloudWind/"


def make_camera(seq, name, p, t, mm, stop=7.1):
    cam = spawn(
        u.CineCameraActor,
        name,
        p,
        u.MathLibrary.find_look_at_rotation(V(*p), V(*t)),
        "Contact lenses",
    )
    cc = cam.get_cine_camera_component()
    fb = cc.filmback
    fb.sensor_width, fb.sensor_height = 36, 20.25
    cc.filmback = fb
    cc.current_focal_length = mm
    cc.current_aperture = stop
    f = cc.focus_settings
    f.focus_method = u.CameraFocusMethod.MANUAL
    f.manual_focus_distance = math.dist(p, t)
    cc.focus_settings = f
    return seq.add_possessable(cam)


def cut(seq, track, key, start, end):
    sec = track.add_section()
    sec.set_range(start, end)
    sec.set_camera_binding_id(seq.get_binding_id(key))


def setting(part, name, n, w, samp, start=0):
    c.settings(part, name, start, start + n, w, samp)
    cfg = load(G + "/MRQ_" + name)
    cfg.find_setting_by_class(
        u.MoviePipelineOutputSetting
    ).output_directory = u.DirectoryPath(
        "{project_dir}/Saved/MovieRenders/Contacts/" + name
    )
    cfg.find_or_add_setting_by_class(
        u.MoviePipelineCameraSetting
    ).shutter_timing = u.MoviePipelineShutterTiming.FRAME_OPEN
    b.save(cfg)


def held(seq, end):
    seq.set_playback_start(0)
    seq.set_playback_end(end)
    for k in seq.get_bindings():
        for tr in k.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack):
            for sec in tr.get_sections():
                sec.set_range(-4, end + 4)


def preflight():
    seq, actors = c.clone(G0 + "/Residence", "Residence", "Residence", "Preflight")
    sk = actors["Jay"].skeletal_mesh_component
    knit = sk.get_material_index("JayRef_Knit")
    assert knit != -1
    cloth = sk.skeletal_mesh_asset.materials[knit].material_interface
    rigging(b, u, G, {"JayRef_Knit": cloth}, ["OffDuty"])
    if "On the table" not in actors:
        geo(
            "On the table",
            G + "/SM_RM_OffDuty",
            (-130.2, -104.5, 41.25),
            5,
            folder="Residents",
        )
    else:
        actors["On the table"].set_actor_location(V(-130.2, -104.5, 41.25), False, True)
    sk.set_material(knit, load(cloud + "M_CloudCardMask"))
    hair = actors.get("Jay full hair") or actors["Cap fibres"]
    hair.set_actor_label("Jay full hair")
    g = hair.get_component_by_class(u.GroomComponent)
    g.set_groom_asset(load(cloud + "GR_Jay_CloudLayers"))
    g.set_material(0, load(CAST + "/M_CapFibers"))
    g.set_editor_property("bounds_scale", 1.25)
    fit = u.Transform()
    fit.scale3d = V(1.02, 1.055, 1.02)
    fit.translation = V(0, 0.9, -2.05)
    head = u.AnimPoseExtensions.get_bone_pose(
        u.AnimPoseExtensions.get_reference_pose(sk.skeletal_mesh_asset.skeleton),
        "J_Bip_C_Head",
        u.AnimPoseSpaces.WORLD,
    )
    hair.set_actor_relative_transform(
        u.MathLibrary.compose_transforms(fit, u.MathLibrary.invert_transform(head)),
        False,
        True,
    )
    held(seq, 6)
    track = seq.find_tracks_by_type(u.MovieSceneCameraCutTrack)[0]
    shots = [
        ("Jay at home", (-32, -119, 138), (20, -52, 121), 45),
        ("Crown", (75, -4, 141), (20, -52, 122), 44),
    ]
    for j, (name, p, t, mm) in enumerate(shots):
        if name in actors:
            cam = actors[name]
            cam.set_actor_location_and_rotation(
                V(*p), u.MathLibrary.find_look_at_rotation(V(*p), V(*t)), False, True
            )
            cc = cam.get_cine_camera_component()
            f = cc.focus_settings
            f.manual_focus_distance = math.dist(p, t)
            cc.focus_settings = f
            cc.current_focal_length = mm
        else:
            cut(seq, track, make_camera(seq, name, p, t, mm), j + 4, j + 5)
    c.save(seq)
    setting("Preflight", "HairPath", 6, 1280, 10)
    setting("Preflight", "HomePath", 6, 2560, 64)
    print("HOME_READY", hair.get_actor_label(), cloth.get_name())
