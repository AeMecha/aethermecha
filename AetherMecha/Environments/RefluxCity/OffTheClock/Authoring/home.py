"""Review map only. Poses are frozen at specific source times. Cameras are four separate still gates."""

from pathlib import Path
import sys, json, math

root = Path(__file__).resolve().parent
pano = root.parents[1] / "NightTransit/Panorama/Authoring"
sys.path[:0] = [str(root), str(pano / "Hush"), str(pano / "Warmth")]
from stagekit import u, b, c, V, M, load, PRE as CAST, G as RAIL
import finishes
from stock import rigging

G = c.G = "/Game/AetherMecha/Cinematics/RefluxCity/OffTheClock"
c.RAW = c.RAW.parent / "OffTheClock"
ph = "/Game/AetherMecha/Research/PressureHouse/Finishes/"
qbase = "/Game/AetherMecha/Environments/RefluxCity/JaysQuarters"
A = b.ACTORS
R = u.Rotator


def material_set():
    mats = {
        k: load(RAIL + "/MI_" + k)
        for k in "Wool Welt Twine Hull Spare Frame Bottle Lacquer Tread".split()
    }
    mats.update(
        {k: load(RAIL + "/M_" + k) for k in "Stop Milk Mint Ember Pearl Pilot".split()}
    )
    mats.update(
        {k: load(ph + "M_" + k) for k in ["Concrete", "SootBrick", "Masonry", "Repair"]}
    )
    mats["Pane"] = load(b.D + "/SurfaceBenchmark/Materials/MI_TransitLaminate")
    mats["Rubber"] = load(b.P + "/Condenser04/Finishes/MI_Gasket")
    mats["Patch"] = load(b.P + "/Condenser04/Finishes/MI_Repair")
    for n, kind, tint, span in [
        ("Cloth", "Canvas", (0.049, 0.146, 0.168), 3.55),
        ("Timber", "Timber", (0.31, 0.164, 0.082), 0.95),
        ("Casing", "Iron", (0.203, 0.223, 0.235), 1.2),
    ]:
        m = b.dup(RAIL + ("/MI_Wool" if n == "Cloth" else "/MI_Hull"), G + "/MI_" + n)
        if n == "Timber":
            if not b.E.does_asset_exist(G + "/M_Worktop"):
                mat = b.dup(b.D + "/M_SurfaceFinish", G + "/M_Worktop")
                node = M.get_material_property_input_node(mat, b.PROP.MP_BASE_COLOR)
                uv = b.expr(
                    mat,
                    u.MaterialExpressionTextureCoordinate,
                    -1090,
                    -720,
                    u_tiling=span,
                    v_tiling=span,
                )
                tex = b.expr(
                    mat,
                    u.MaterialExpressionTextureSample,
                    -575,
                    -719,
                    texture=load(b.Q + "TimberColor"),
                )
                assert M.connect_material_expressions(uv, "", tex, "UVs")
                grain = b.custom(
                    mat,
                    "return saturate(Wood.rgb*.79+Tint.rgb*.23);",
                    b.RGB,
                    248,
                    -398,
                    Wood=tex,
                    Tint=node,
                )
                assert M.connect_material_property(grain, "", b.PROP.MP_BASE_COLOR)
                M.recompile_material(mat)
                b.save(mat)
            M.set_material_instance_parent(m, load(G + "/M_Worktop"))
            M.set_material_instance_scalar_parameter_value(m, "Metal", 0.0)
            M.set_material_instance_scalar_parameter_value(m, "Minimum roughness", 0.39)
        M.set_material_instance_vector_parameter_value(m, "Albedo", b.COLOR(*tint, 1))
        M.set_material_instance_scalar_parameter_value(m, "Repeat", span)
        for label, t in [("Breakup", "Rough"), ("Relief", "Normal")]:
            M.set_material_instance_texture_parameter_value(
                m, label, load(b.Q + kind + t)
            )
        M.update_material_instance(m)
        b.save(m)
        mats[n] = m
    for n in ("Console", "Bench"):
        finishes.HERE = root
        finishes.MF = G
        tx = finishes.texture("T_" + n)
        m = b.asset(G, "M_" + n, u.Material, u.MaterialFactoryNew)
        finishes.clear(m)
        s = b.expr(m, u.MaterialExpressionTextureSample, -680, -99, texture=tx)
        node = b.custom(m, "return pow(max(0.,rgb),.94)*1.62;", b.RGB, -390, 10, rgb=s)
        assert M.connect_material_property(node, "", b.PROP.MP_EMISSIVE_COLOR)
        assert M.connect_material_property(
            b.expr(m, u.MaterialExpressionConstant, -260, 252, r=0.29),
            "",
            b.PROP.MP_ROUGHNESS,
        )
        M.recompile_material(m)
        b.save(m)
        mats[n] = m
    assert all(mats.values())
    return mats


def spawn(cls, label, loc, rot=None, group="Transfer Six"):
    a = A.spawn_actor_from_class(cls, V(*loc), rot or R())
    a.set_actor_label(label)
    a.tags = ["OffClockStudy"]
    a.set_folder_path(group)
    return a


def geo(n, asset, p, yaw=0, scale=(1, 1, 1), folder="Residence"):
    a = spawn(u.StaticMeshActor, n, p, R(yaw=yaw), folder)
    a.static_mesh_component.set_mobility(u.ComponentMobility.MOVABLE)
    sm = load(asset)
    assert sm, asset
    a.static_mesh_component.set_static_mesh(sm)
    a.set_actor_scale3d(V(*scale))
    a.set_actor_enable_collision(False)
    return a


def cast(seq):
    source = json.loads((root / "Seats.json").read_text())
    for n, p, yaw, pose in [
        ("Jay", (20, -47, 1.2), -180, 712),
        ("Ryder", (257, -6, 1.2), -44, 861),
    ]:
        a = spawn(u.SkeletalMeshActor, n, p, R(yaw=yaw), "Residents")
        sk = a.skeletal_mesh_component
        sk.set_skeletal_mesh_asset(load(source[n]["asset"]))
        sk.set_forced_lod(1)
        for name, path in source[n]["mats"].items():
            sk.set_material(sk.get_material_index(name), load(path))
        anim = load(CAST + "/A_" + n + "_Acting")
        sk.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE)
        sk.set_animation(anim)
        s = (
            seq.add_possessable(a)
            .add_track(u.MovieSceneSkeletalAnimationTrack)
            .add_section()
        )
        s.set_range(-4, 8)
        params = s.params
        params.animation = anim
        params.play_rate = u.MovieSceneTimeWarpExtensions.make_time_warp(0.00001)
        params.first_loop_start_frame_offset = u.FrameNumber(pose * 1000)
        s.params = params
        if n == "Jay":
            g = spawn(u.GroomActor, "Cap fibres", (0, 0, 0), group="Residents")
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
            gc.set_groom_asset(
                load(
                    "/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/HandoffCast/GR_Jay_CapTuck"
                )
            )
            gc.set_material(0, load(CAST + "/M_CapFibers"))
    geo(
        "Reclaimed transit seat",
        RAIL + "/SM_RM_Jumpseat",
        (20, -47, -2.78),
        -90,
        (1, 1, 0.943),
    )
    geo(
        "Shop stool",
        qbase + "/Meshes/SM_Q_WorkshopStool",
        (262, 0, -1.58),
        0,
        (1, 1, 1.10),
    )
    geo("Sink and hotplate", qbase + "/Meshes/SM_Q_Galley", (-358, 31, 0), 90)
    geo("Shift clothes", qbase + "/Meshes/SM_Q_KitLocker", (-356, 229, 0), 90)
    geo("Garage drawers", qbase + "/Meshes/SM_Q_RepairBench", (508, -250, 0))


def camera(seq):
    cuts = seq.add_track(u.MovieSceneCameraCutTrack)
    for i, (name, p, t, mm, focus, fstop) in enumerate(
        [
            ("Home", (-315, 207, 147), (-57, -65, 108), 20, 395, 8),
            ("Engineers", (-99, 59, 128), (74, -69, 106), 22.5, 224, 11),
            ("Project", (206, -272, 113), (441, -32, 112), 22.5, 396, 8),
            ("Threshold", (-84, -62, 63), (-6, 343, 133), 24, 320, 6.3),
        ]
    ):
        cam = spawn(
            u.CineCameraActor,
            name,
            p,
            u.MathLibrary.find_look_at_rotation(V(*p), V(*t)),
            "Stills",
        )
        cc = cam.get_cine_camera_component()
        fb = cc.filmback
        fb.sensor_width = 36
        fb.sensor_height = 20.25
        cc.filmback = fb
        cc.current_focal_length = mm
        cc.current_aperture = fstop
        f = cc.focus_settings
        f.focus_method = u.CameraFocusMethod.MANUAL
        f.manual_focus_distance = focus
        cc.focus_settings = f
        key = seq.add_possessable(cam)
        sec = cuts.add_section()
        sec.set_range(i, i + 1)
        sec.set_camera_binding_id(seq.get_binding_id(key))
        if not i:
            b.EDITOR.set_level_viewport_camera_info(V(*p), cam.get_actor_rotation())


def light(name, p, t, col, I, w, h, d):
    a = spawn(
        u.RectLight,
        name,
        p,
        u.MathLibrary.find_look_at_rotation(V(*p), V(*t)),
        "Practical sources",
    )
    lc = a.light_component
    lc.set_mobility(u.ComponentMobility.MOVABLE)
    lc.set_light_color(u.LinearColor(*col, 1))
    lc.set_intensity(I)
    lc.set_source_width(w)
    lc.set_source_height(h)
    lc.set_attenuation_radius(d)
    lc.set_cast_shadows(True)
    lc.set_volumetric_scattering_intensity(0.23)
    lc.set_editor_property("specular_scale", 0.58)


def lighting():
    pp = spawn(u.PostProcessVolume, "Nightglass stock", (0, 0, 0))
    pp.set_editor_property("unbound", True)
    cfg = pp.get_editor_property("settings")
    for k, v in dict(
        auto_exposure_min_brightness=0.0,
        auto_exposure_max_brightness=0.0,
        auto_exposure_bias=-1.43,
        bloom_intensity=0.0,
        vignette_intensity=0.17,
        motion_blur_amount=0.0,
        dynamic_global_illumination_method=u.DynamicGlobalIlluminationMethod.LUMEN,
        reflection_method=u.ReflectionMethod.LUMEN,
        lumen_scene_lighting_quality=1.7,
        lumen_scene_detail=1.6,
        lumen_final_gather_quality=1.8,
        lumen_reflection_quality=1.7,
    ).items():
        cfg.set_editor_property("override_" + k, True)
        cfg.set_editor_property(k, v)
    pp.set_editor_property("settings", cfg)
    fog = spawn(
        u.ExponentialHeightFog, "Transfer air", (0, 0, -160)
    ).get_component_by_class(u.ExponentialHeightFogComponent)
    fog.set_editor_property("fog_density", 0.017)
    fog.set_editor_property("fog_height_falloff", 0.15)
    fog.set_editor_property(
        "fog_inscattering_luminance", u.LinearColor(0.006, 0.023, 0.042, 1)
    )
    fog.set_volumetric_fog(True)
    fog.set_volumetric_fog_distance(2490.0)
    ice = (0.17, 0.54, 0.87)
    blue = (0.09, 0.37, 0.85)
    mint = (0.18, 0.71, 0.62)
    pewter = (0.37, 0.62, 0.72)
    light("Remote monitor", (20, -147, 117), (20, -33, 111), mint, 5.5, 75, 37, 197)
    light("Desk hood", (35, -169, 219), (14, -69, 84), ice, 26, 112, 13, 319)
    light(
        "Bench above sofa",
        (-162, -164, 283),
        (-178, -227, 66),
        pewter,
        43,
        119,
        12,
        387,
    )
    light("Galley hood", (-308, 26, 211), (-349, 41, 92), mint, 6, 15, 68, 215)
    light("Inspection harness", (313, 21, 283), (349, 60, 71), pewter, 48, 153, 14, 408)
    light("Axle stand", (560, 248, 300), (424, 155, 108), ice, 81, 167, 16, 488)
    light(
        "Inspection handlamp",
        (309, -211, 164),
        (489, -170, 108),
        (0.28, 0.54, 0.81),
        23,
        92,
        21,
        294,
    )
    light(
        "Overdoor reflector",
        (21, 196, 257),
        (21, 325, 229),
        (0.2, 0.6, 0.77),
        14,
        133,
        21,
        185,
    )
    light(
        "Berth",
        (-19, -262, 191),
        (-56, -282, 109),
        (0.16, 0.46, 0.81),
        2.0,
        35,
        13,
        158,
    )
    light(
        "Pegboard",
        (607, -217, 238),
        (501, -226, 116),
        (0.85, 0.43, 0.18),
        22,
        114,
        12,
        305,
    )
    light("Probe", (327, 23, 108), (238, -14, 115), mint, 2.1, 39, 26, 166)
    light("Service landing", (-7, 461, 304), (0, 310, 0), ice, 62, 138, 12, 400)
    light("Lintel", (0, 307, 232), (0, 314, 10), pewter, 19, 140, 11, 336)
    light("Relay chase", (-148, 564, 166), (34, 136, 124), blue, 98, 36, 155, 730)
    light("Marker", (134, 578, 137), (41, 308, 65), (1, 0.045, 0.009), 19, 18, 73, 361)
    light(
        "Out of frame bulkhead",
        (-235, 278, 207),
        (-111, 42, 145),
        blue,
        63,
        45,
        135,
        596,
    )
    light(
        "Cooling run",
        (642, -41, 161),
        (440, 119, 118),
        (0.86, 0.14, 0.027),
        36,
        61,
        99,
        411,
    )
    light(
        "Conduit return",
        (-121, -70, 212),
        (134, -128, 105),
        (0.24, 0.46, 0.68),
        16,
        58,
        106,
        361,
    )
    light(
        "Garage opening",
        (181, 165, 171),
        (422, -7, 107),
        (0.12, 0.4, 0.77),
        44,
        49,
        135,
        538,
    )
    light(
        "Wayfinding",
        (-86, 431, 214),
        (38, 633, 151),
        (0.21, 0.48, 0.6),
        28,
        61,
        15,
        337,
    )
    light(
        "Wall bounce",
        (-143, 139, 171),
        (45, 323, 125),
        (0.21, 0.52, 0.77),
        29,
        39,
        69,
        358,
    )


def stage():
    path = G + "/L_TransferSix"
    if b.E.does_asset_exist(path):
        assert b.LEVEL.load_level(path)
        for a in list(A.get_all_level_actors()):
            if "OffClockStudy" in map(str, a.tags):
                A.destroy_actor(a)
    else:
        assert b.LEVEL.new_level(path, False)
    seq = b.asset(G, "LS_TransferSix", u.LevelSequence, u.LevelSequenceFactoryNew)
    for k in list(seq.get_bindings()):
        k.remove()
    for t in list(seq.get_tracks()):
        seq.remove_track(t)
    seq.set_display_rate(u.FrameRate(24, 1))
    seq.set_playback_start(0)
    seq.set_playback_end(4)
    modules = json.loads((root / "Modules.json").read_text())
    mats = material_set()
    rigging(b, u, G, mats, [n[6:] for n in modules])
    for n, info in modules.items():
        geo(n[6:], G + "/" + n, [a * 100 for a in info["home_origin"]])
    cast(seq)
    lighting()
    camera(seq)
    c.save(seq)
    for name, w, s in [
        ("Layout", 1280, 3),
        ("ProofPath", 1440, 10),
        ("HomePath", 2560, 64),
    ]:
        c.settings("TransferSix", name, 0, 4, w, s)
        cfg = load(G + "/MRQ_" + name)
        out = cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
        out.output_directory = u.DirectoryPath(
            "{project_dir}/Saved/MovieRenders/OffTheClock/" + name
        )
        cfg.find_or_add_setting_by_class(
            u.MoviePipelineCameraSetting
        ).shutter_timing = u.MoviePipelineShutterTiming.FRAME_OPEN
        b.save(cfg)
    print("HOME_READY", len(modules))


stage()
import gc

gc.collect()
u.SystemLibrary.collect_garbage()
