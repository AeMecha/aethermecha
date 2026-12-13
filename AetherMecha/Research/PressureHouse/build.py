"""Isolated levels, camera passes and materials for the pressure house. Unreal Editor Python."""

from pathlib import Path
import unreal as u, sys, json, os

D = Path(__file__).resolve().parent
base = D.parents[1] / "Environments/RefluxCity/NightTransit/Panorama/Authoring"
sys.path[:0] = [str(D), str(base / "LookDevelopment"), str(base / "Condenser04")]
import build_looks as b
import finishes

F = "/Game/AetherMecha/Research/PressureHouse"
M = b.M
E = b.E
A = b.ACTORS
L = b.LEVEL
V = b.V
C = b.COLOR
P = b.PROP
MF = F + "/Finishes"
old = b.P + "/Condenser04"
surf = b.P + "/LookDevelopment/SurfaceBenchmark/Materials/"
E.make_directory(MF)
# Retain the proven C04 layered surface shader, with a local elevation print and slate/concrete library.
finishes.MF = MF
finishes.HERE = D


def materials():
    mask = finishes.texture("T_PH_Leaks", True)
    m = b.dup(old + "/Finishes/M_WorksFinish", MF + "/M_PhysicalFinish")
    # Locate only the history sampler via the nodes of the duplicate.
    seen = set()

    def walk(n):
        if not n or n in seen:
            return
        seen.add(n)
        if isinstance(n, u.MaterialExpressionCustom):
            code = n.get_editor_property("code")
            code = (
                code.replace("(.85+.30*Gr.g)", "(.70+.60*Gr.g)")
                .replace("(1.-.25*H.r-.40*H.b)", "(1.-.44*H.r-.43*H.b)")
                .replace("(.84+.28*Stock.r)", "(.59+.70*Stock.r)")
                .replace("Base.xy*.16", "Base.xy*.39")
            )
            n.set_editor_property("code", code)
        if n.get_class().get_name() == "MaterialExpressionTextureSample":
            t = n.get_editor_property("texture")
            if "Maintenance" in t.get_name() or "T_PH_Leaks" in t.get_name():
                n.set_editor_property("texture", mask)
        for a in M.get_inputs_for_material_expression(m, n):
            walk(a)

    for prop in [P.MP_BASE_COLOR, P.MP_ROUGHNESS, P.MP_NORMAL]:
        walk(M.get_material_property_input_node(m, prop))
    M.recompile_material(m)
    b.save(m)
    assert mask in M.get_material_used_textures(m)
    mats = {}
    for key, (tile, col, rr, metal, rel, span, abr, direction) in {
        "Steel": (
            "Casting",
            (0.061, 0.079, 0.093),
            0.409,
            0.76,
            0.59,
            1.18,
            0.37,
            0.15,
        ),
        "Teal": ("Coat", (0.043, 0.088, 0.097), 0.352, 0.02, 0.63, 0.42, 0.86, 0.02),
        "Red": ("Coat", (0.263, 0.042, 0.022), 0.394, 0.01, 0.59, 0.52, 0.72, 0),
        "Ochre": ("Coat", (0.431, 0.178, 0.023), 0.40, 0.0, 0.59, 0.58, 0.65, 0),
        "Porcelain": ("Coat", (0.394, 0.39, 0.313), 0.36, 0, 0.51, 0.33, 0.54, 0),
        "Cast": ("Casting", (0.147, 0.17, 0.18), 0.44, 0.73, 0.859, 0.55, 0.24, 0.07),
        "Zinc": ("Turned", (0.394, 0.43, 0.449), 0.294, 0.907, 0.54, 0.257, 0.12, 0.39),
        "Copper": ("Turned", (0.43, 0.186, 0.091), 0.38, 0.81, 0.59, 0.484, 0.21, 0.21),
        "Black": ("Elastomer", (0.014, 0.018, 0.02), 0.61, 0, 0.57, 0.147, 0, 0),
        "Frit": ("Coat", (0.044, 0.103, 0.133), 0.21, 0.53, 0.079, 0.394, 0, 0),
    }.items():
        mi = b.asset(
            MF,
            "MI_" + key,
            u.MaterialInstanceConstant,
            u.MaterialInstanceConstantFactoryNew,
        )
        M.set_material_instance_parent(mi, m)
        for n, v in [
            ("Finish reflectance", col),
            ("Roughness metallic relief", (rr, metal, rel)),
        ]:
            M.set_material_instance_vector_parameter_value(mi, n, C(*v, 1))
        for n, v in [
            ("Tile width m", span),
            ("Substrate reveal", abr),
            ("Directional brush", direction),
        ]:
            M.set_material_instance_scalar_parameter_value(mi, n, v)
        for n, tail in [
            ("Rq grain and rolling", "_Surface"),
            ("Microfinish normal", "_Normal"),
        ]:
            M.set_material_instance_texture_parameter_value(
                mi, n, u.load_asset(finishes.TILES + tile + tail)
            )
        M.update_material_instance(mi)
        b.save(mi)
        mats[key] = mi
    for key, tint in {
        "Masonry": (0.29, 0.136, 0.065),
        "SootBrick": (0.18, 0.095, 0.057),
        "Repair": (0.39, 0.222, 0.135),
        "Concrete": (0.295, 0.29, 0.271),
        "Mortar": (0.179, 0.158, 0.134),
    }.items():
        m = b.asset(MF, "M_" + key, u.Material, u.MaterialFactoryNew)
        finishes.clear(m)
        uv = b.expr(
            m,
            u.MaterialExpressionTextureCoordinate,
            -1050,
            -120,
            u_tiling=0.328,
            v_tiling=0.328,
        )
        uv1 = b.expr(
            m, u.MaterialExpressionTextureCoordinate, -1050, 240, coordinate_index=1
        )

        def sample(t, kind, y, coord):
            s = b.expr(
                m,
                u.MaterialExpressionTextureSample,
                -750,
                y,
                texture=t,
                sampler_type=getattr(u.MaterialSamplerType, "SAMPLERTYPE_" + kind),
            )
            assert M.connect_material_expressions(coord, "", s, "UVs")
            return s

        a = sample(u.load_asset(b.Q + "ConcreteColor"), "COLOR", -520, uv)
        r = sample(u.load_asset(b.Q + "ConcreteRough"), "MASKS", -135, uv)
        n = sample(u.load_asset(b.Q + "ConcreteNormal"), "NORMAL", 530, uv)
        hist = sample(mask, "MASKS", 192, uv1)
        for node, prop in [
            (
                b.custom(
                    m,
                    "return float3(%f,%f,%f)*clamp(S.rgb*3.7,.31,1.52)*(1-.65*H.r-.27*H.b);"
                    % tint,
                    b.RGB,
                    -325,
                    -470,
                    S=a,
                    H=hist,
                ),
                P.MP_BASE_COLOR,
            ),
            (
                b.custom(
                    m,
                    "return clamp(.36+.53*S.r-.22*H.r,.29,.93);",
                    b.SCALAR,
                    -315,
                    -35,
                    S=r,
                    H=hist,
                ),
                P.MP_ROUGHNESS,
            ),
            (n, P.MP_NORMAL),
        ]:
            assert M.connect_material_property(node, "", prop)
        M.recompile_material(m)
        b.save(m)
        mats[key] = m
    for key, tint in {
        "Ice": (15.2, 185.0, 247.0),
        "Window": (266.0, 98.0, 16.8),
        "RubyLens": (147.0, 2.36, 0.39),
        "Scarlet": (460.0, 2.904, 0.642),
    }.items():
        m = b.asset(MF, "M_" + key, u.Material, u.MaterialFactoryNew)
        finishes.clear(m)
        c = b.expr(
            m, u.MaterialExpressionConstant3Vector, -330, 0, constant=C(*tint, 1)
        )
        assert M.connect_material_property(c, "", P.MP_EMISSIVE_COLOR)
        M.recompile_material(m)
        b.save(m)
        mats[key] = m
    mats["Glass"] = u.load_asset(surf + "MI_TransitLaminate")
    return mats


def load_model(name):
    u.SystemLibrary.execute_console_command(
        None, "Interchange.FeatureFlags.Import.FBX 0"
    )
    task = u.AssetImportTask()
    task.filename = str(D / "Source" / (name + ".fbx"))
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
    opts.static_mesh_import_data.normal_import_method = (
        u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    )
    task.options = opts
    b.TOOLS.import_asset_tasks([task])
    sm = b.E.load_asset(F + "/" + name)
    assert sm.get_num_triangles(0) > 120
    return sm


data = json.loads((D / "Assembly.json").read_text())


def import_models():
    mats = materials()
    checks = {}
    for name, details in data.items():
        sm = load_model(name)
        slots = list(sm.static_materials)
        for s in slots:
            s.material_interface = mats[str(s.material_slot_name)]
            assert s.material_interface
        sm.static_materials = slots
        b.save(sm)
        tex = u.get_editor_subsystem(u.StaticMeshEditorSubsystem).get_num_uv_channels(
            sm, 0
        )
        assert tex == 2
        assert sm.get_num_triangles(0) == details["triangles"], name
        assert len(slots) == len(details["slots"]), name
        checks[name] = dict(
            triangles=sm.get_num_triangles(0),
            uv=tex,
            slots=len(slots),
            bounds=sm.get_bounds().origin.to_tuple(),
        )
    (D / "Imports.json").write_text(json.dumps(checks, indent=2))


if os.getenv("STAGE_ONLY") != "1":
    import_models()


def pos(p):
    return V(-p[0] * 100, p[1] * 100, p[2] * 100)


def scene(inspection, legacy=False):
    path = F + (
        "/L_Archive"
        if legacy
        else "/L_Inspection"
        if inspection
        else "/L_PressureHouse"
    )
    if E.does_asset_exist(path):
        assert L.load_level(path)
        assert b.EDITOR.get_editor_world().get_path_name().split(".")[0] == path
        for a in A.get_all_level_actors():
            if str(a.get_folder_path()) in (
                "Pressure House",
                "Look study / motivated light",
            ):
                A.destroy_actor(a)
    else:
        assert L.new_level(path)

    def spawn(cls, name, p, t=None):
        a = A.spawn_actor_from_class(
            cls,
            pos(p),
            u.MathLibrary.find_look_at_rotation(pos(p), pos(t)) if t else u.Rotator(),
        )
        a.set_actor_label(name)
        a.set_folder_path("Pressure House")
        return a

    if legacy:
        for asset, loc in [
            (
                surf.replace("/Materials/", "/Meshes/") + "SM_UpperCondenser_Benchmark",
                (0, 7.7, 0),
            ),
            (old + "/SM_C04_Retrofit", (0, 7.7, 0)),
            (old + "/SM_C04_Wheel", (12.05, 5.98, 14.48)),
        ]:
            a = spawn(u.StaticMeshActor, asset.split("/")[-1], loc)
            a.static_mesh_component.set_static_mesh(E.load_asset(asset))
    else:
        for name, details in data.items():
            a = spawn(
                u.StaticMeshActor,
                name[6:],
                (-details["pivot"][0], *details["pivot"][1:]),
            )
            a.static_mesh_component.set_static_mesh(E.load_asset(F + "/" + name))
        a = spawn(u.StaticMeshActor, "C04 / common wheel", (-5.08, 0.444, 6.92))
        a.static_mesh_component.set_static_mesh(E.load_asset(old + "/SM_C04_Wheel"))
        a.set_actor_scale3d(V(1.925, 1.925, 1.925))

    def soft(name, origin, target, tint, lum, width, height, reach):
        b.lamp(
            name,
            pos(origin).to_tuple(),
            pos(target).to_tuple(),
            tint,
            lum,
            width * 100,
            height * 100,
            reach * 100,
            0.15,
        )

    white = (1.0, 0.98, 0.952)
    if inspection:
        soft(
            "Inspection / upper left",
            (-9, -17, 20),
            (0, -2, 4),
            white,
            373000,
            19,
            9,
            61,
        )
        soft("Inspection / right", (14, -12, 5), (-2, -2, 6), white, 48800, 13, 11, 44)
        soft(
            "Inspection / track bounce",
            (0, -16, -4),
            (1, -4, 3),
            white,
            41000,
            13,
            6,
            41,
        )
        for x in (4, 12.8, 21.6):
            soft(
                "Inspection / internal", (x, 3, 8), (x, 6, 4), white, 13800, 4, 0.44, 10
            )
        views = {
            "Section": ((5.5, -34, 9), (1.4, -1.5, 4.41), 31),
            "Detail": ((-10, -14.2, 6.22), (-2.5, -0.2, 6.12), 35),
            "Track": ((12, -17.3, 4.17), (2.78, -5.85, 1.44), 37),
        }
    else:
        soft(
            "Canyon / overhead spill",
            (-9, -8, 18),
            (-2, -1, 6),
            (0.21, 0.44, 1.0),
            51800,
            10,
            4,
            39,
        )
        soft(
            "Upper line / moving reflection",
            (15, -11, 10),
            (-2, 0, 6),
            (0.17, 0.44, 0.88),
            8670,
            4,
            10,
            38,
        )
        soft(
            "District / below",
            (-5, -6, -6),
            (-3, -8, -1),
            (0.04, 0.48, 0.79),
            11940,
            11,
            2,
            23,
        )
        soft(
            "Rail face / return",
            (6, -16, 3),
            (1, -8, -0.6),
            (0.21, 0.51, 0.81),
            4200,
            8,
            3,
            28,
        )
        for x in (3.95, 12.75, 21.55):
            soft(
                "North light / hot well",
                (x, 2.12, 8.77),
                (x, 6, 7.3),
                (1, 0.358, 0.092),
                28500,
                5,
                2,
                11,
            )
            soft(
                "North light / shift floor",
                (x, 3.92, 5.21),
                (x, 1.2, 3.3),
                (1, 0.51, 0.124),
                8170,
                3.2,
                0.39,
                8,
            )
        soft(
            "Pressure / shaft light",
            (-6.7, -2.87, 10.56),
            (-4, -0.77, 6.85),
            (0.123, 0.76, 1),
            1240,
            1.4,
            0.3,
            9,
        )
        soft(
            "Pressure / rotor",
            (-5, 2.63, 7),
            (-5, 0, 7),
            (0.08, 0.81, 1.0),
            2330,
            2.5,
            2,
            6.29,
        )
        soft(
            "Intake / sign return",
            (-0.38, -2.84, 9.89),
            (-0.44, -0.2, 9),
            (0.11, 0.82, 1.0),
            172,
            0.48,
            4.55,
            7,
        )
        soft(
            "Intake / interlock",
            (-0.5, -3.1, 6.48),
            (-1.52, -0.6, 6.1),
            (1, 0.038, 0.006),
            665,
            0.29,
            0.34,
            5,
        )
        for x in [-7.9, -2.27, 3.92, 10.69, 16.18]:
            soft(
                "Maintenance light",
                (x, -3, 4.297),
                (x, -2.45, 1.62),
                (1, 0.416, 0.134),
                2130,
                0.44,
                0.39,
                6,
            )
        soft(
            "Industrial rim",
            (7, -3.74, 13.34),
            (6, 0.44, 7.48),
            (0.084, 0.72, 1.0),
            13960,
            1.84,
            0.75,
            12,
        )
        soft(
            "Isolator indicator",
            (-8.61, -3.23, 6.66),
            (-9, -1.1, 5.22),
            (1, 0.029, 0.003),
            520,
            0.43,
            0.4,
            5,
        )
        soft(
            "Bogie inspection",
            (-3.73, -8.77, 1.80),
            (-2.35, -7.55, 0.04),
            (0.087, 0.46, 0.89),
            1034,
            1.28,
            0.17,
            5.98,
        )
        soft(
            "Service stand hood",
            (-4.15, -2.45, 2.89),
            (-4.15, -1.77, 1.88),
            (0.13, 0.83, 1.0),
            217,
            0.62,
            0.117,
            2.71,
        )
        soft(
            "Conduit slot",
            (13.95, -3.46, 5.6),
            (13.85, -0.34, 3.91),
            (0.09, 0.72, 0.99),
            1214,
            3.18,
            0.18,
            8.03,
        )
        soft(
            "Track bridge vent",
            (12, -5.7, -3.2),
            (10, -6.82, -0.2),
            (0.02, 0.62, 1.0),
            8914,
            4,
            0.34,
            14.6,
        )
        soft(
            "Signal return",
            (-10.01, -10.82, 2.3),
            (-10.01, -9.89, 1.13),
            (1, 0.02, 0.002),
            69,
            0.23,
            0.43,
            2.4,
        )
        soft(
            "Pressure / brass rim",
            (-7, -3.17, 3.02),
            (-6.96, -1.17, 2.02),
            (1, 0.276, 0.057),
            418,
            0.34,
            0.22,
            4.53,
        )
        soft(
            "Sleeper light",
            (8.75, -8.16, 1.56),
            (8.75, -7.49, 0.1),
            (0.04, 0.74, 1.0),
            1250,
            0.82,
            0.22,
            5.83,
        )
        views = {"Hero": ((-11.94, -22.23, 3.97), (1.12, -1.45, 5.58), 27.39)}
    if legacy:
        views = {"Archive": views["Section"]}
    for label, (p, t, focal) in views.items():
        cam = spawn(u.CineCameraActor, label, p, t)
        lens = cam.get_cine_camera_component()
        fb = lens.filmback
        fb.sensor_width = 36
        fb.sensor_height = 20.25
        lens.filmback = fb
        lens.current_focal_length = focal
        lens.current_aperture = 11
        fs = lens.focus_settings
        fs.manual_focus_distance = (pos(p) - pos(t)).length()
        lens.focus_settings = fs
        pp = lens.post_process_settings
        for k, value in [
            ("auto_exposure_method", u.AutoExposureMethod.AEM_MANUAL),
            ("auto_exposure_apply_physical_camera_exposure", False),
            ("auto_exposure_bias", -6.9 if inspection else -7.12),
            ("bloom_intensity", 0 if inspection else 0.235),
            ("vignette_intensity", 0.04),
            ("motion_blur_amount", 0.5),
            ("path_tracing_max_bounces", 6),
            ("path_tracing_enable_denoiser", True),
        ]:
            pp.set_editor_property("override_" + k, True)
            pp.set_editor_property(k, value)
        lens.post_process_settings = pp
        lens.post_process_blend_weight = 1.0
        seq = b.asset(F, "LS_" + label, u.LevelSequence, u.LevelSequenceFactoryNew)
        for tr in seq.get_tracks():
            seq.remove_track(tr)
        for bind in seq.get_bindings():
            bind.remove()
        seq.set_display_rate(u.FrameRate(24, 1))
        seq.set_playback_start(-24)
        seq.set_playback_end(12)
        bind = seq.add_possessable(cam)
        cut = seq.add_track(u.MovieSceneCameraCutTrack).add_section()
        cut.set_range(-24, 12)
        cut.set_camera_binding_id(seq.get_binding_id(bind))
        b.save(seq)
        for test in (True, False):
            job = label + ("Test" if test else "")
            cfg = b.dup(old + "/MRQ_Path", F + "/MRQ_" + job)
            out = cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
            out.output_resolution = (
                u.IntPoint(1280, 720)
                if test
                else u.IntPoint(3200, 1800)
                if label == "Hero"
                else u.IntPoint(2560, 1440)
            )
            out.use_custom_playback_range = True
            out.custom_start_frame = 0
            out.custom_end_frame = 1
            out.file_name_format = "{frame_number}"
            out.output_directory = u.DirectoryPath(
                "{project_dir}/Saved/MovieRenders/PressureHouse/" + job
            )
            aa = cfg.find_setting_by_class(u.MoviePipelineAntiAliasingSetting)
            aa.temporal_sample_count = 4 if test else 48 if label == "Hero" else 24
            aa.spatial_sample_count = 4
            aa.override_anti_aliasing = True
            aa.anti_aliasing_method = u.AntiAliasingMethod.AAM_NONE
            cv = cfg.find_setting_by_class(u.MoviePipelineConsoleVariableSetting)
            cv.add_or_update_console_variable("r.ScreenPercentage", 100.0)
            b.save(cfg)
    assert L.save_current_level()


scene(True, True)
scene(True)
scene(False)
print("PRESSURE_HOUSE_READY")
