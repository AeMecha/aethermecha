"""Build object-attached finish instances and matched inspection maps for the starboard shin."""

import sys, json, hashlib
from pathlib import Path
import unreal as u

here = Path(__file__).resolve().parent
sys.path.insert(
    0,
    str(
        here.parents[1] / "Environments/RefluxCity/NightTransit/Panorama/Authoring/LookDevelopment"
    ),
)
import build_looks as b

E, M, P = b.E, b.M, b.PROP
F = "/Game/AetherMecha/Research/EX47E_Finishes"
OLD = "/Game/AetherMecha/Research/EX47E_Shin"
OUT = here.parents[1] / "Renders/Research/EX47E_Finishes"
SC = u.MaterialSamplerType
MC = u.CustomMaterialOutputType
S = b.SCALAR
V = b.RGB
V2 = MC.CMOT_FLOAT2


def load(path):
    ob = E.load_asset(path)
    assert ob, path
    return ob


def import_tile(path):
    name = path.stem
    if not E.does_asset_exist(F + "/Tiles/" + name):
        task = u.AssetImportTask()
        task.filename = str(path)
        task.destination_path = F + "/Tiles"
        task.automated = True
        task.save = True
        b.TOOLS.import_asset_tasks([task])
    tex = load(F + "/Tiles/" + name)
    normal = name.endswith("_Normal")
    tex.set_editor_property("srgb", False)
    tex.set_editor_property(
        "compression_settings",
        u.TextureCompressionSettings.TC_NORMALMAP
        if normal
        else u.TextureCompressionSettings.TC_MASKS,
    )
    tex.set_editor_property("flip_green_channel", False)
    tex.set_editor_property("mip_gen_settings", u.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE)
    tex.set_editor_property("lod_bias", 0)
    b.save(tex)
    return tex


E.make_directory(F + "/Tiles")
tiles = {p.stem: import_tile(p) for p in sorted((here / "Tiles").glob("*.png"))}


def expression(cls, x, y, **props):
    return b.expr(mat, cls, x - 640, y, **props)


def scalar(name, d, x, y):
    return expression(
        u.MaterialExpressionScalarParameter, x, y, parameter_name=name, default_value=d
    )


def vector(name, vals, x, y):
    return expression(
        u.MaterialExpressionVectorParameter,
        x,
        y,
        parameter_name=name,
        default_value=u.LinearColor(*vals, 1),
    )


def op(title, code, output, x, y, **inputs):
    node = b.custom(mat, code, output, x - 640, y, **inputs)
    node.set_editor_property("description", title)
    return node


def sample(name, tex, typ, coords, x, y):
    node = expression(
        u.MaterialExpressionTextureSampleParameter2D,
        x,
        y,
        parameter_name=name,
        texture=tex,
        sampler_type=typ,
    )
    assert M.connect_material_expressions(coords, "", node, "UVs")
    return node


def texobject(name, tex, typ, x, y):
    return expression(
        u.MaterialExpressionTextureObjectParameter,
        x,
        y,
        parameter_name=name,
        texture=tex,
        sampler_type=typ,
    )


def connect(n, prop):
    assert M.connect_material_property(n, "", prop)


def interp(cls, x, y):
    raw = expression(cls, x, y)
    n = expression(u.MaterialExpressionVertexInterpolator, x + 180, y)
    assert M.connect_material_expressions(raw, "", n, "")
    return n


def master(name):
    m = b.asset(F, name, u.Material, u.MaterialFactoryNew)
    # This engine build removes expressions from the same collection it iterates.
    count = M.get_num_material_expressions(m)
    while count:
        M.delete_all_material_expressions(m)
        remaining = M.get_num_material_expressions(m)
        assert remaining < count, (name, count, remaining)
        count = remaining
    return m


def inst(name, parent, scalars=None, vectors=None, textures=None):
    mi = b.asset(F, name, u.MaterialInstanceConstant, u.MaterialInstanceConstantFactoryNew)
    M.set_material_instance_parent(mi, parent)
    for k, v in (scalars or {}).items():
        M.set_material_instance_scalar_parameter_value(mi, k, v)
    for k, v in (vectors or {}).items():
        M.set_material_instance_vector_parameter_value(mi, k, u.LinearColor(*v, 1))
    for k, v in (textures or {}).items():
        M.set_material_instance_texture_parameter_value(mi, k, v)
    M.update_material_instance(mi)
    b.save(mi)
    return mi


def make_finish(enamel):
    global mat
    mat = master("M_StovedEnamel" if enamel else "M_IndustrialFinish")
    if enamel:
        mat.set_editor_property("shading_model", u.MaterialShadingModel.MSM_CLEAR_COAT)
    uv = expression(u.MaterialExpressionTextureCoordinate, -2200, 650, coordinate_index=1)
    atlas = {
        k: sample("Unique " + k, load(OLD + "/T_Shin_" + k), typ, uv, -1720, 450 + i * 215)
        for i, (k, typ) in enumerate(
            [
                ("Color", SC.SAMPLERTYPE_COLOR),
                ("ORM", SC.SAMPLERTYPE_MASKS),
                ("CurvatureWear", SC.SAMPLERTYPE_MASKS),
                ("Normal", SC.SAMPLERTYPE_NORMAL),
            ]
        )
    }
    pos = interp(u.MaterialExpressionPreSkinnedPosition, -2260, -800)
    normal = interp(u.MaterialExpressionPreSkinnedNormal, -2260, -580)
    span = scalar("Tile width cm", 16, -2030, -380)
    frequency = op(
        "Object-space tile coordinates",
        "return LocalCm/max(Span,0.01);",
        V,
        -1670,
        -800,
        LocalCm=pos,
        Span=span,
    )
    weights = op(
        "Seam blend between projections",
        "float3 w=pow(abs(normalize(N)),4.0);return w/max(dot(w,1.0.xxx),0.0001);",
        V,
        -1660,
        -550,
        N=normal,
    )
    surf = texobject("Finish channels", tiles["T_Coat_Surface"], SC.SAMPLERTYPE_MASKS, -1670, -290)
    micro = texobject("Micro normal", tiles["T_Coat_Normal"], SC.SAMPLERTYPE_NORMAL, -1670, -80)

    def projected(label, texture):
        return op(
            label,
            """float3 x=Texture2DSample(Map,MapSampler,Q.yz).rgb;
    float3 y=Texture2DSample(Map,MapSampler,Q.xz).rgb;
    float3 z=Texture2DSample(Map,MapSampler,Q.xy).rgb;
    return x*W.x+y*W.y+z*W.z;""",
            V,
            -1160,
            -800,
            Q=frequency,
            W=weights,
            Map=texture,
        )

    surface = projected("Tile roughness / reflectance / broad breakup", surf)
    slope = op(
        "Orient three sampled relief slopes in local space",
        """float2 x=UnpackNormalMap(Texture2DSample(Map,MapSampler,Q.yz)).xy;
    float2 y=UnpackNormalMap(Texture2DSample(Map,MapSampler,Q.xz)).xy;
    float2 z=UnpackNormalMap(Texture2DSample(Map,MapSampler,Q.xy)).xy;
    float3 g=W.x*float3(0,x.x,x.y)+W.y*float3(y.x,0,y.y)+W.z*float3(z.x,z.y,0);
    float3 n=normalize(N);return g-n*dot(g,n);""",
        V,
        -1160,
        -450,
        Q=frequency,
        W=weights,
        Map=micro,
        N=normal,
    )
    transform = expression(
        u.MaterialExpressionTransform,
        -850,
        -430,
        transform_source_type=u.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL,
        transform_type=u.MaterialVectorCoordTransform.TRANSFORM_TANGENT,
    )
    assert M.connect_material_expressions(slope, "", transform, "")
    # Color and material identity are preserved independently of texture hue.
    tint = vector("Finish reflectance", (0.43, 0.42, 0.36), -825, 65)
    params = vector("Roughness / metal / relief", (0.30, 0, 0.8), -825, -185)
    paint = scalar("Enamel", 0, -1160, 140)
    hybrid = scalar("Use unique finish", 1, -1150, 330)
    contrast = scalar("Finish contrast", 1, -1120, 35)
    wr = op(
        "Steel exposure at contact edges",
        "return saturate(H*Paint*min(.94,W.g*2.5+W.r*W.r*.09*smoothstep(.4,.8,T.r)));",
        S,
        -680,
        505,
        H=hybrid,
        Paint=paint,
        W=atlas["CurvatureWear"],
        T=surface,
    )
    albedo = op(
        "Factory finish / underlying steel",
        """float3 tint=Tint.rgb;
    float delta=dot(B.rgb,float3(.21,.72,.07))/max(dot(Ref.rgb,float3(.21,.72,.07)),.003);
    float value=lerp(1.,clamp(delta,.12,1.18),H);
    float3 coat=tint*value*(1.+(T.g-.5)*.10*Amplitude)*(1.-H*.16*W.b);
    return lerp(coat,float3(.39,.405,.41)*(.95+.1*T.r),Wear);""",
        V,
        -220,
        50,
        Tint=tint,
        Ref=vector("Baked reference tint", (0.43, 0.42, 0.36), -800, 300),
        B=atlas["Color"],
        T=surface,
        H=hybrid,
        W=atlas["CurvatureWear"],
        Wear=wr,
        Amplitude=contrast,
    )
    substrate = sample(
        "Exposed steel finish",
        tiles["T_Turned_Surface"],
        SC.SAMPLERTYPE_MASKS,
        op("Underlying rolled steel / 12 cm", "return Q.xz/12.;", V2, -1150, 1450, Q=pos),
        -780,
        1420,
    )
    rough = op(
        "Two frequency bands / sheltered residue",
        """float r=Base.x+Amplitude*(.20*(T.r-.5)+.10*(T.b-.5));
    r+=H*(clamp((U.g-Bias)*.45,-.075,.075)+W.b*.11);
    return clamp(lerp(r,.32+.12*(Sub.r-.5),Wear),.12,.90);""",
        S,
        -220,
        320,
        Base=params,
        T=surface,
        H=hybrid,
        U=atlas["ORM"],
        Bias=scalar("Baked roughness center", 0.37, -800, 880),
        W=atlas["CurvatureWear"],
        Wear=wr,
        Sub=substrate,
        Amplitude=contrast,
    )
    metal = op(
        "Dielectric paint to exposed steel",
        "return lerp(Base.y,.98,Wear);",
        S,
        -220,
        560,
        Base=params,
        Wear=wr,
    )
    detail = op(
        "Reoriented normal mapping",
        """float3 base=normalize(Base);
    float2 slopes=Delta.xy*Gain.z;
    float3 d=normalize(float3(slopes,1.));float3 t=base+float3(0,0,1);
    return normalize(t*dot(t,d*float3(-1,-1,1))/max(.001,t.z)-d*float3(-1,-1,1));""",
        V,
        -220,
        -340,
        Base=atlas["Normal"],
        Delta=transform,
        Gain=params,
    )
    ao = op("Contact occlusion", "return lerp(1.,U.r,H);", S, -220, 820, U=atlas["ORM"], H=hybrid)
    outputs = [
        (albedo, P.MP_BASE_COLOR),
        (rough, P.MP_ROUGHNESS),
        (metal, P.MP_METALLIC),
        (detail, P.MP_NORMAL),
        (ao, P.MP_AMBIENT_OCCLUSION),
        (scalar("Brushing anisotropy", 0, -220, 1040), P.MP_ANISOTROPY),
    ]
    # Leave the output on the right so the persisted graph is navigable.
    if enamel:
        clear = op("Dielectric binder coverage", "return .62*(1.-Wear);", S, 35, 1080, Wear=wr)
        polish = op(
            "Baked enamel top interface",
            "return clamp(.23+.10*(T.r-.5)+.045*(T.b-.5),.16,.32);",
            S,
            35,
            1290,
            T=surface,
        )
        mat.set_editor_property("use_material_attributes", True)
        bundle = expression(u.MaterialExpressionMakeMaterialAttributes, 370, 300)
        names = {
            str(k).lower().replace(" ", ""): str(k)
            for k in M.get_material_expression_input_names(bundle)
        }
        for node, key in zip(
            [n for n, pr in outputs] + [clear, polish],
            [
                "basecolor",
                "roughness",
                "metallic",
                "normal",
                "ambientocclusion",
                "anisotropy",
                "clearcoat",
                "clearcoatroughness",
            ],
        ):
            assert key in names, names
            assert M.connect_material_expressions(node, "", bundle, names[key])
        connect(bundle, P.MP_MATERIAL_ATTRIBUTES)
    else:
        for node, pr in outputs:
            connect(node, pr)
    M.recompile_material(mat)
    b.save(mat)
    return mat


solid = make_finish(False)
coated = make_finish(True)
# Retain the production two-layer hose. Its legacy UV0 U is distance in metres; V is one circumference.
mat = master("M_ReinforcedSleeve")
mat.set_editor_property("blend_mode", u.BlendMode.BLEND_TRANSLUCENT)
mat.set_editor_property("two_sided", True)
mat.set_editor_property(
    "translucency_lighting_mode", u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING
)
uv0 = expression(u.MaterialExpressionTextureCoordinate, -1300, 75, coordinate_index=0)
tubeuv = op(
    "Extrusion coordinates / 14 cm repeat", "return UV*float2(7.143,1.4);", V2, -1050, 80, UV=uv0
)
finish = sample(
    "Jacket roughness", tiles["T_Jacket_Surface"], SC.SAMPLERTYPE_MASKS, tubeuv, -740, -100
)
n = sample("Jacket relief", tiles["T_Jacket_Normal"], SC.SAMPLERTYPE_NORMAL, tubeuv, -740, 160)
printuv = op(
    "Axial production stamp",
    "return float2(frac(UV.x*3.2),frac(UV.y*3.0));",
    V2,
    -1020,
    450,
    UV=uv0,
)
ink = sample("Return legend", tiles["T_Return_Print"], SC.SAMPLERTYPE_MASKS, printuv, -720, 520)
pattern = op(
    "Embedded diagonal reinforcement and printed band",
    """float2 uv=UV;float x=sin(6.283185*(uv.x*64.+uv.y*12.)),y=sin(6.283185*(uv.x*64.-uv.y*12.));
float braid=.55*smoothstep(.82,1.,x)+.45*smoothstep(.82,1.,y);
float band=smoothstep(.47,.50,frac(uv.x*3.2))*(1.-smoothstep(.80,.83,frac(uv.x*3.2)));
float mark=Ink.r*smoothstep(.12,.16,frac(UV.y*3.))*(1.-smoothstep(.65,.7,frac(UV.y*3.)));
return float3(braid,mark,.07*band);""",
    V,
    -390,
    380,
    UV=uv0,
    Ink=ink,
)
fres = expression(u.MaterialExpressionFresnel, -390, 680, exponent=4.0, base_reflect_fraction=0.04)
for node, pr in [
    (
        op(
            "Translucent amber jacket and carbon yarn",
            "return lerp(float3(.21,.091,.028)*(.86+.2*Surf.g),float3(.026,.022,.017),saturate(B.x*.47+B.y*.78));",
            V,
            -50,
            -180,
            Surf=finish,
            B=pattern,
        ),
        P.MP_BASE_COLOR,
    ),
    (
        op(
            "Molded sleeve roughness",
            "return clamp(.32+.24*(Surf.r-.5)+B.x*.13+B.y*.09,.18,.62);",
            S,
            -50,
            30,
            Surf=finish,
            B=pattern,
        ),
        P.MP_ROUGHNESS,
    ),
    (
        op(
            "Coating and reinforcement coverage",
            "return saturate(.16+.31*F+B.x*.31+B.y*.52+B.z);",
            S,
            -50,
            240,
            F=fres,
            B=pattern,
        ),
        P.MP_OPACITY,
    ),
    (
        op("Extruded polymer relief", "return normalize(float3(N.xy*.52,N.z));", V, -50, 460, N=n),
        P.MP_NORMAL,
    ),
]:
    connect(node, pr)
M.recompile_material(mat)
b.save(mat)
sleeve = inst("MI_HoseJacket", mat)
# The previous optical core already animates. Restrict changes to the protective sleeve.
finishes = {
    # tile, sRGB, prior sRGB, roughness, prior roughness, metal, normal gain, tile width cm, anisotropy
    "Porcelain": ("Coat", (169, 166, 146), (168, 165, 146), 0.285, 0.37, 0, 0.95, 19, 0),
    "ServiceLid": ("Coat", (151, 155, 145), (151, 155, 145), 0.325, 0.32, 0, 0.70, 16, 0),
    "Graphite": ("Casting", (70, 77, 77), (57, 65, 68), 0.41, 0.43, 0.80, 0.31, 17, 0.08),
    "Steel": ("Turned", (137, 142, 140), (105, 113, 114), 0.42, 0.40, 0.94, 0.34, 15, 0.19),
    "Chrome": ("Turned", (193, 197, 197), (188, 196, 195), 0.205, 0.21, 0.97, 0.40, 12, 0.52),
    "Fitting": ("Turned", (162, 160, 150), (148, 147, 137), 0.255, 0.29, 0.95, 0.58, 11, 0.45),
    "JointDark": ("Casting", (51, 53, 52), (43, 45, 45), 0.48, 0.58, 0.68, 0.27, 16, 0),
    "Rubber": ("Elastomer", (35, 38, 37), (36, 39, 38), 0.63, 0.72, 0, 0.70, 7.5, 0),
    "Gasket": ("Elastomer", (29, 31, 30), (29, 32, 33), 0.55, 0.64, 0, 0.38, 6, 0),
}


def linear(c):
    return tuple(((x / 255 + 0.055) / 1.055) ** 2.4 for x in c)


versions = {}
for version in "BC":
    slots = {}
    for name, (tile, color, control, rough, r0, metal, gain, span, aniso) in finishes.items():
        slots[name] = inst(
            "MI_" + version + "_" + name,
            coated if tile == "Coat" else solid,
            {
                "Tile width cm": span,
                "Use unique finish": float(version == "C"),
                "Enamel": float(name in ("Porcelain", "ServiceLid")),
                "Baked roughness center": r0,
                "Brushing anisotropy": aniso,
                "Finish contrast": 0.34 if tile == "Casting" else 1.0,
            },
            {
                "Finish reflectance": linear(color),
                "Baked reference tint": linear(control),
                "Roughness / metal / relief": (rough, metal, gain),
            },
            {
                "Finish channels": tiles["T_" + tile + "_Surface"],
                "Micro normal": tiles["T_" + tile + "_Normal"],
            },
        )
    slots["Sleeve"] = sleeve
    versions[version] = slots


# Clone each bay directly from its control. Capture all actor transforms, mesh identities, illumination and camera settings.
def actors():
    return b.ACTORS.get_all_level_actors()


def fingerprint():
    items = []
    for a in actors():
        item = [
            a.get_actor_label(),
            a.get_class().get_name(),
            a.get_actor_transform().export_text(),
        ]
        if isinstance(a, u.StaticMeshActor):
            c = a.static_mesh_component
            item.append(str(c.static_mesh.get_path_name()) if c.static_mesh else None)
            if a.get_actor_label() != "Lantern loader | ShinStarboard":
                item.append(
                    [
                        str(c.get_material(i).get_path_name()) if c.get_material(i) else None
                        for i in range(c.get_num_materials())
                    ]
                )
        if isinstance(a, u.Light):
            item.extend(
                [
                    a.light_component.intensity,
                    a.light_component.light_color.to_tuple()
                    if hasattr(a.light_component.light_color, "to_tuple")
                    else str(a.light_component.light_color),
                ]
            )
        if isinstance(a, u.CineCameraActor):
            c = a.get_cine_camera_component()
            item.extend(
                [
                    c.current_focal_length,
                    c.current_aperture,
                    c.focus_settings.export_text(),
                    c.post_process_settings.export_text(),
                ]
            )
        items.append(item)
    return hashlib.sha256(
        json.dumps(sorted(items, key=lambda it: (it[0], it[1], it[2])), sort_keys=True).encode()
    ).hexdigest()


def sequence(name, cam, preset):
    seq = b.asset(F, "LS_" + name, u.LevelSequence, u.LevelSequenceFactoryNew)
    for t in seq.get_tracks():
        seq.remove_track(t)
    for i in seq.get_bindings():
        i.remove()
    seq.set_display_rate(u.FrameRate(24, 1))
    seq.set_playback_start(-48)
    seq.set_playback_end(5)
    binding = seq.add_possessable(cam)
    cut = seq.add_track(u.MovieSceneCameraCutTrack).add_section()
    cut.set_range(-48, 5)
    cut.set_camera_binding_id(seq.get_binding_id(binding))
    b.save(seq)
    cfg = b.dup(OLD + "/MRQ_Refined" + preset, F + "/MRQ_" + name)
    cfg.find_setting_by_class(u.MoviePipelineOutputSetting).output_directory = u.DirectoryPath(
        "{project_dir}/Saved/MovieRenders/EX47E_Finishes/" + name
    )
    b.save(cfg)


checks = {}
for view, base, preset in [
    ("Bay", "L_Refined", "Detail"),
    ("Neutral", "L_RefinedFinish", "Finish"),
    ("Grazing", "L_RefinedFinish", "Finish"),
]:
    expected = None
    for ver in "ABC":
        name = ver + "_" + view
        if not E.does_asset_exist(F + "/L_" + name):
            assert b.LEVEL.load_level(OLD + "/" + base)
            assert u.EditorLoadingAndSavingUtils.save_map(
                b.EDITOR.get_editor_world(), F + "/L_" + name
            )
        assert b.LEVEL.load_level(F + "/L_" + name)
        leg = next(
            a.static_mesh_component
            for a in actors()
            if a.get_actor_label() == "Lantern loader | ShinStarboard"
        )
        if ver != "A":
            for i, k in enumerate(leg.get_material_slot_names()):
                if str(k) in versions[ver]:
                    leg.set_material(i, versions[ver][str(k)])
        cam = next(a for a in actors() if a.get_actor_label() == "Shin / close product camera")
        if view == "Grazing":
            # This is an additional observation point on the existing white-light rig. No lamp is touched.
            loc = u.Vector(-45, -184, 99)
            target = u.Vector(70, -44, 86)
            ca = next(
                (a for a in actors() if a.get_actor_label() == "Raking reflection inspection"), None
            ) or b.ACTORS.spawn_actor_from_class(u.CineCameraActor, loc)
            ca.set_actor_label("Raking reflection inspection")
            ca.set_actor_rotation(u.MathLibrary.find_look_at_rotation(loc, target), False)
            old = cam.get_cine_camera_component()
            c = ca.get_cine_camera_component()
            c.filmback = old.filmback
            c.post_process_settings = old.post_process_settings
            c.post_process_blend_weight = old.post_process_blend_weight
            c.current_focal_length = 70.0
            c.current_aperture = old.current_aperture
            fs = old.focus_settings
            fs.manual_focus_distance = (target - loc).length()
            c.focus_settings = fs
            cam = ca
        actual = fingerprint()
        if expected is None:
            expected = actual
        assert expected == actual, (name, expected, actual)
        checks[name] = actual
        sequence(name, cam, preset)
        assert b.LEVEL.save_current_level()
(OUT / "Matched_scenes.json").write_text(json.dumps(checks, indent=2))
print("FINISH_STUDY_READY", len(checks))
