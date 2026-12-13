import unreal as u
from presets import b, F, OLD, HERE

M = b.M
P = b.PROP
SC = u.MaterialSamplerType
TILES = "/Game/AetherMecha/Research/EX47E_Finishes/Tiles/T_"
MF = F + "/Finishes"


def clear(m):
    previous = M.get_num_material_expressions(m)
    while previous:
        M.delete_all_material_expressions(m)
        count = M.get_num_material_expressions(m)
        assert count < previous
        previous = count


def texture(name, data=False):
    task = u.AssetImportTask()
    task.filename = str(HERE / "Source" / (name + ".png"))
    task.destination_path = MF
    task.automated = True
    task.replace_existing = True
    task.save = True
    b.TOOLS.import_asset_tasks([task])
    tex = b.E.load_asset(MF + "/" + name)
    if data:
        tex.set_editor_property("srgb", False)
        tex.set_editor_property("compression_settings", u.TextureCompressionSettings.TC_MASKS)
    tex.set_editor_property("address_x", u.TextureAddress.TA_CLAMP)
    tex.set_editor_property("address_y", u.TextureAddress.TA_CLAMP)
    b.save(tex)
    return tex


def build():
    mask = texture("T_C04_Maintenance", True)
    sign = texture("T_C04_EnamelSign")
    m = b.asset(MF, "M_WorksFinish", u.Material, u.MaterialFactoryNew)
    clear(m)

    def par(n, v, x, y):
        return b.expr(m, u.MaterialExpressionScalarParameter, x, y, parameter_name=n, default_value=v)

    def tint(n, v, x, y):
        return b.expr(
            m,
            u.MaterialExpressionVectorParameter,
            x,
            y,
            parameter_name=n,
            default_value=b.COLOR(*v, 1),
        )

    def connect(n, prop):
        assert M.connect_material_property(n, "", prop)

    uv = b.expr(m, u.MaterialExpressionTextureCoordinate, -1850, -300)
    chart = b.expr(m, u.MaterialExpressionTextureCoordinate, -1550, 700, coordinate_index=1)
    local = b.custom(
        m,
        "return UV / max(Scale,.02);",
        u.CustomMaterialOutputType.CMOT_FLOAT2,
        -1470,
        -360,
        UV=uv,
        Scale=par("Tile width m", 0.33, -1820, -130),
    )

    def sample(n, tex, stype, coord, x, y, param=False):
        if param:
            t = b.expr(
                m,
                u.MaterialExpressionTextureSampleParameter2D,
                x,
                y,
                texture=tex,
                sampler_type=stype,
                parameter_name=n,
            )
        else:
            t = b.expr(m, u.MaterialExpressionTextureSample, x, y, texture=tex, sampler_type=stype)
        assert M.connect_material_expressions(coord, "", t, "UVs")
        return t

    surf = sample(
        "Rq grain and rolling",
        u.load_asset(TILES + "Coat_Surface"),
        SC.SAMPLERTYPE_MASKS,
        local,
        -1150,
        -390,
        True,
    )
    detail = sample(
        "Microfinish normal",
        u.load_asset(TILES + "Coat_Normal"),
        SC.SAMPLERTYPE_NORMAL,
        local,
        -1150,
        -75,
        True,
    )
    macro = sample(
        "Plate relief", u.load_asset(b.Q + "IronNormal"), SC.SAMPLERTYPE_NORMAL, uv, -1150, 250
    )
    hist = sample("Maintenance history", mask, SC.SAMPLERTYPE_MASKS, chart, -1150, 570)
    grain = tint("Finish reflectance", (0.1, 0.14, 0.15), -820, -680)
    prop = tint("Roughness metallic relief", (0.39, 0, 0.36), -810, 300)
    wear = b.custom(
        m,
        "return Wear*H.g*smoothstep(.40,.68,Gr.g);",
        b.SCALAR,
        -560,
        600,
        Wear=par("Substrate reveal", 0.45, -970, 940),
        H=hist,
        Gr=surf,
    )
    broad = sample(
        "Rolled stock", u.load_asset(b.Q + "IronRough"), SC.SAMPLERTYPE_MASKS, uv, -1110, 1050
    )
    connect(
        b.custom(
            m,
            "return lerp(Tint.rgb*(.85+.30*Gr.g)*(1.-.25*H.r-.40*H.b)*(.84+.28*Stock.r),float3(.33,.37,.38),Wear);",
            b.RGB,
            -230,
            -490,
            Tint=grain,
            Gr=surf,
            H=hist,
            Wear=wear,
            Stock=broad,
        ),
        P.MP_BASE_COLOR,
    )
    connect(
        b.custom(
            m,
            "return saturate(Props.r+.28*(Gr.r-.5)+.14*(Gr.b-.5)+.14*H.r-.15*H.b-.10*Wear+.24*(Stock.r-.5));",
            b.SCALAR,
            -230,
            -170,
            Props=prop,
            Gr=surf,
            H=hist,
            Wear=wear,
            Stock=broad,
        ),
        P.MP_ROUGHNESS,
    )
    connect(
        b.custom(m, "return lerp(Props.g,.92,Wear);", b.SCALAR, -230, 40, Props=prop, Wear=wear),
        P.MP_METALLIC,
    )
    connect(
        b.custom(
            m,
            "float3 a=normalize(float3(Base.xy*.16,Base.z))+float3(0,0,1); float3 d=normalize(float3(Fine.xy*Props.b,Fine.z))*float3(-1,-1,1); return normalize(a*dot(a,d)/max(a.z,.001)-d);",
            b.RGB,
            -230,
            300,
            Base=macro,
            Fine=detail,
            Props=prop,
        ),
        P.MP_NORMAL,
    )
    connect(par("Directional brush", 0, -230, 535), P.MP_ANISOTROPY)
    M.recompile_material(m)
    b.save(m)
    mats = {}
    for key, (tile, col, rr, metal, rel, span, abr, direction) in {
        "Enamel": ("Coat", (0.053, 0.095, 0.103), 0.40, 0, 0.53, 0.29, 0.62, 0),
        "Ochre": ("Coat", (0.251, 0.074, 0.016), 0.41, 0, 0.65, 0.52, 0.50, 0),
        "Repair": ("Coat", (0.153, 0.217, 0.203), 0.32, 0, 0.43, 0.20, 0.25, 0),
        "Flashing": ("Turned", (0.30, 0.34, 0.35), 0.37, 0.83, 0.37, 0.33, 0.08, 0.36),
        "Cast": ("Casting", (0.125, 0.145, 0.144), 0.47, 0.72, 0.88, 0.37, 0.15, 0),
        "Gasket": ("Elastomer", (0.020, 0.024, 0.023), 0.68, 0, 0.75, 0.11, 0, 0),
        "Zinc": ("Turned", (0.44, 0.48, 0.48), 0.30, 0.91, 0.44, 0.17, 0.06, 0.4),
        "Copper": ("Turned", (0.32, 0.135, 0.065), 0.43, 0.77, 0.42, 0.24, 0.07, 0.25),
    }.items():
        mi = b.asset(
            MF, "MI_" + key, u.MaterialInstanceConstant, u.MaterialInstanceConstantFactoryNew
        )
        M.set_material_instance_parent(mi, m)
        for n, v in [("Finish reflectance", col), ("Roughness metallic relief", (rr, metal, rel))]:
            M.set_material_instance_vector_parameter_value(mi, n, b.COLOR(*v, 1))
        for n, v in [
            ("Tile width m", span),
            ("Substrate reveal", abr),
            ("Directional brush", direction),
        ]:
            M.set_material_instance_scalar_parameter_value(mi, n, v)
        for n, suffix in [("Rq grain and rolling", "_Surface"), ("Microfinish normal", "_Normal")]:
            M.set_material_instance_texture_parameter_value(
                mi, n, u.load_asset(TILES + tile + suffix)
            )
        M.update_material_instance(mi)
        b.save(mi)
        mats[key] = mi
    mats["Pane"] = u.load_asset(OLD + "/Materials/MI_TransitLaminate")
    mats["Ceramic"] = u.load_asset(OLD + "/Materials/MI_Ceramic")
    for name, rgb in [
        ("ColdGlass", (0.105, 0.62, 0.67)),
        ("WarmGlass", (1.0, 0.422, 0.145)),
        ("Legend", (0.0, 0.0, 0.0)),
    ]:
        m = b.asset(MF, "M_" + name, u.Material, u.MaterialFactoryNew)
        clear(m)
        uv = b.expr(m, u.MaterialExpressionTextureCoordinate, -820, -100)
        if name == "Legend":
            t = sample("Sign", sign, SC.SAMPLERTYPE_COLOR, uv, -400, -100)
            connect(t, P.MP_BASE_COLOR)
            connect(b.custom(m, "return Ink.rgb*.14;", b.RGB, -80, -240, Ink=t), P.MP_EMISSIVE_COLOR)
            m.set_editor_property("two_sided", True)
        else:
            chart = b.expr(m, u.MaterialExpressionTextureCoordinate, -940, 150, coordinate_index=1)
            h = sample("Deposits", mask, SC.SAMPLERTYPE_MASKS, chart, -575, 170)
            gr = sample(
                "Pressed glass relief",
                u.load_asset(TILES + "Coat_Surface"),
                SC.SAMPLERTYPE_MASKS,
                uv,
                -570,
                -160,
            )
            c = tint("Glass transmission", rgb, -440, -350)
            # Actual interior interruption comes from opaque casings, angled louvers and glazing bars.
            connect(
                b.custom(
                    m,
                    "float rib=.5+.5*cos(U.x*115.);float broad=.62+.23*cos(U.x*1.34+U.y*.73)+.17*cos(U.y*2.9);return Col.rgb*(.50+.50*G.g)*(.88+.12*rib)*(1.-.39*W.r)*broad*1.50;",
                    b.RGB,
                    40,
                    -150,
                    Col=c,
                    G=gr,
                    W=h,
                    U=uv,
                ),
                P.MP_EMISSIVE_COLOR,
            )
            connect(tint("Pressed glass body", (0.035, 0.064, 0.064), -270, 200), P.MP_BASE_COLOR)
        connect(par("Roughness", 0.35 if name == "Legend" else 0.235, 50, 110), P.MP_ROUGHNESS)
        M.recompile_material(m)
        b.save(m)
        mats[name] = m
    return mats
