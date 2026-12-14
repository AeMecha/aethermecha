"""Non-destructive cast-only swatches for the lighting stage and the carriage."""

from stagekit import *

P = b.PROP


def build(kind):
    if b.E.does_asset_exist(G + "/M_Cast_" + kind):
        return load(G + "/M_Cast_" + kind)
    m = b.asset(G, "M_Cast_" + kind, u.Material, u.MaterialFactoryNew)
    M.delete_all_material_expressions(m)
    for k in ["two_sided", "used_with_skeletal_mesh", "used_with_morph_targets"]:
        m.set_editor_property(k, True)

    def put(port, node, pin=""):
        assert M.connect_material_property(node, pin, port)

    def param(n, v, x, y):
        return b.expr(
            m,
            u.MaterialExpressionScalarParameter,
            x,
            y,
            parameter_name=n,
            default_value=v,
        )

    def tex(n, t, y, typ="COLOR"):
        sampler = getattr(u.MaterialSamplerType, "SAMPLERTYPE_" + typ)
        return b.expr(
            m,
            u.MaterialExpressionTextureSampleParameter2D,
            -1280,
            y,
            parameter_name=n,
            texture=load(D + "/T_JayField_" + t),
            sampler_type=sampler,
        )

    def fixed(port, v, y):
        put(port, b.expr(m, u.MaterialExpressionConstant, -300, y, r=v))

    def par(n, rgb, x, y):
        return b.expr(
            m,
            u.MaterialExpressionVectorParameter,
            x,
            y,
            parameter_name=n,
            default_value=u.LinearColor(*rgb, 1),
        )

    if kind == "Cloth":
        thread = tex("Cloth", "Twill", 20)
        normal = tex("Weave", "Twill_N", 360, "NORMAL")
        rough = tex("Variance", "Twill_R", 680, "LINEAR_GRAYSCALE")
        dye = par("Dye", (0.022, 0.027, 0.036), -1270, -210)
        # Subdued back-lit textile nap. No emissive or metallic component.
        edge = b.expr(
            m,
            u.MaterialExpressionFresnel,
            -850,
            130,
            exponent=4.0,
            base_reflect_fraction=0.0,
        )
        put(
            P.MP_BASE_COLOR,
            b.custom(
                m,
                "return Dye*clamp(.56+Cloth*12.,.72,1.56)*(1.+.32*Grazing);",
                b.RGB,
                -480,
                -140,
                Dye=dye,
                Cloth=thread,
                Grazing=edge,
            ),
        )
        put(
            P.MP_NORMAL,
            b.custom(
                m,
                "return normalize(float3(Thread.xy*Strength,1));",
                b.RGB,
                -490,
                285,
                Thread=normal,
                Strength=param("Relief", 0.52, -840, 470),
            ),
        )
        put(
            P.MP_ROUGHNESS,
            b.custom(
                m,
                "return clamp(Base+(Nap.r-.74)*.79,.49,.93);",
                b.SCALAR,
                -510,
                630,
                Base=param("Finish", 0.71, -860, 845),
                Nap=rough,
            ),
        )
        fixed(P.MP_SPECULAR, 0.255, 925)
    else:
        t = tex("Surface", "Wax", 50)
        dye = par("Tint", (1.0, 1.0, 1.0), -1070, -215)
        if kind == "Skin":
            m.set_editor_property(
                "shading_model", u.MaterialShadingModel.MSM_SUBSURFACE
            )
            # Melt only the low-albedo beard boundary. Preserve contrast on red lips.
            code = """float l=dot(Albedo,float3(.26,.62,.12));
        float beard=(1.-smoothstep(.025,.135,l)) * (1.-smoothstep(.04,.14,Albedo.r-Albedo.g));
        float3 under=lerp(Albedo,Albedo*1.65+float3(.034,.017,.010),beard*Stubble);
        return Tint*under;"""
            base = b.custom(
                m,
                code,
                b.RGB,
                -650,
                -60,
                Albedo=t,
                Tint=dye,
                Stubble=param("Beard", 0.0, -1100, 395),
            )
            put(P.MP_BASE_COLOR, base)
            put(
                P.MP_ROUGHNESS,
                b.custom(
                    m,
                    "return .71-.125*smoothstep(.025,.54,A.r)+.03*(1.-A.b);",
                    b.SCALAR,
                    -410,
                    350,
                    A=t,
                ),
            )
            put(
                P.MP_SUBSURFACE_COLOR,
                b.custom(m, "return C*float3(.48,.225,.16);", b.RGB, -335, 630, C=base),
            )
            fixed(P.MP_OPACITY, 0.94, 840)
            fixed(P.MP_SPECULAR, 0.245, 935)
        if kind == "Iris":
            m.set_editor_property("blend_mode", u.BlendMode.BLEND_MASKED)
            m.set_editor_property("opacity_mask_clip_value", 0.4)
            uv = b.expr(m, u.MaterialExpressionTextureCoordinate, -1020, 495)
            put(
                P.MP_BASE_COLOR,
                b.custom(
                    m,
                    "float lid = smoothstep(.21,.68,Coord.y);return Ink*Tint*(.62+.78*lid);",
                    b.RGB,
                    -525,
                    85,
                    Ink=t,
                    Tint=dye,
                    Coord=uv,
                ),
            )
            put(P.MP_OPACITY_MASK, t, "A")
            fixed(P.MP_ROUGHNESS, 0.205, 410)
            fixed(P.MP_SPECULAR, 0.44, 510)
    M.recompile_material(m)
    b.save(m)
    return m


def finish():
    masters = {k: build(k) for k in ["Cloth", "Skin", "Iris"]}
    specs = {
        "JayFlight_FlightNylon": ("Twill", (0.018, 0.024, 0.033), 0.68, 0.68),
        "JayFlight_Tangerine": ("Wax", (0.011, 0.013, 0.019), 0.676, 0.54),
        "JayFlight_Graphite": ("Binding", (0.036, 0.044, 0.058), 0.712, 0.65),
        "JayFlight_BondedSeam": ("Binding", (0.009, 0.012, 0.016), 0.82, 0.54),
        "Ryder_Shell": ("Twill", (0.033, 0.031, 0.035), 0.754, 0.74),
        "Ryder_Lapel": ("Wax", (0.021, 0.019, 0.022), 0.665, 0.63),
        "Ryder_Binding": ("Binding", (0.012, 0.013, 0.018), 0.84, 0.7),
    }
    for n, d in json.loads((HERE / "Unreal_sources.json").read_text()).items():
        mesh = load(G + "/SK_" + n + "_Cast")
        slots = list(mesh.materials)
        for slot in slots:
            k = str(slot.material_slot_name)
            src = load(d["m"]["Ryder_Skin" if k == "Ryder_Ear" else k]["path"])
            role = k.split("_")[-1]
            scalars = {}
            colors = {}
            textures = {}
            parent = None
            if role == "Ear":
                parent = masters["Skin"]
                textures = {
                    "Surface": load("/Engine/EngineResources/WhiteSquareTexture")
                }
                colors["Tint"] = (0.517, 0.256, 0.146)
            elif k in specs:
                typ, dye, r, strength = specs[k]
                parent = masters["Cloth"]
                colors["Dye"] = dye
                scalars.update(Finish=r, Relief=strength)
                textures = {
                    key: load(D + "/T_JayField_" + typ + s)
                    for key, s in [("Cloth", ""), ("Weave", "_N"), ("Variance", "_R")]
                }
            elif role in ("Skin", "Face", "Iris"):
                parent = masters["Iris" if role == "Iris" else "Skin"]
                textures = {
                    "Surface": M.get_material_instance_texture_parameter_value(
                        src, "Surface"
                    )
                }
                if role == "Iris":
                    colors["Tint"] = (
                        (1.03, 1.17, 1.33) if n == "Jay" else (1.29, 1.11, 0.92)
                    )
                else:
                    colors["Tint"] = (
                        (0.90, 0.819, 0.795) if n == "Jay" else (0.93, 0.85, 0.79)
                    )
                    scalars["Beard"] = float(n == "Ryder" and role == "Face")
            elif role == "Lens":
                scalars.update(OpticalDensity=0.176, Specular=0.184, Roughness=0.12)
                colors["Tint"] = (1.0, 0.897, 0.74)
            elif role == "Knit":
                scalars.update(NormalStrength=0.85, Roughness=0.805, Specular=0.245)
                colors["Tint"] = (1.08, 1.11, 1.16)
            elif role == "Catchlight":
                scalars.update(Roughness=0.21, Specular=0.37)
                colors["Tint"] = (1.26, 1.27, 1.32)
            elif role == "Sclera":
                colors["Tint"] = (0.815, 0.846, 0.884)
                scalars.update(Roughness=0.36, Specular=0.34)
            elif role in ("BeardFiber", "CropFiber", "Fade"):
                colors["Tint"] = (
                    (1.83, 1.51, 1.36) if role != "Fade" else (1.11, 1.03, 1.0)
                )
                scalars.update(
                    Roughness=0.52 if role != "Fade" else 0.79,
                    Specular=0.31 if role != "Fade" else 0.16,
                )
            elif role == "Frame":
                scalars.update(Roughness=0.35, Specular=0.32)
            else:
                slot.material_interface = src
                continue
            name = "MI_Cast_" + k
            if parent:
                mat = b.asset(
                    G,
                    name,
                    u.MaterialInstanceConstant,
                    u.MaterialInstanceConstantFactoryNew,
                )
                M.set_material_instance_parent(mat, parent)
            else:
                mat = b.dup(src.get_path_name(), G + "/" + name)
            for key, v in scalars.items():
                M.set_material_instance_scalar_parameter_value(mat, key, v)
            for key, v in colors.items():
                M.set_material_instance_vector_parameter_value(
                    mat, key, u.LinearColor(*v, 1)
                )
            for key, v in textures.items():
                assert v, key
                M.set_material_instance_texture_parameter_value(mat, key, v)
            M.update_material_instance(mat)
            b.save(mat)
            slot.material_interface = mat
        mesh.materials = slots
        b.save(mesh)
    hair = b.dup(D + "/M_Jay_IndoorFibers", G + "/M_CapFibers")
    ramp = M.get_material_property_input_node(hair, P.MP_ROUGHNESS)
    for node in M.get_inputs_for_material_expression(hair, ramp):
        if isinstance(node, u.MaterialExpressionConstant):
            node.r = (
                0.385
                if node.get_editor_property("material_expression_editor_y") < 280
                else 0.585
            )
    M.get_material_property_input_node(hair, P.MP_SPECULAR).r = 0.045
    M.recompile_material(hair)
    b.save(hair)
    return hair
