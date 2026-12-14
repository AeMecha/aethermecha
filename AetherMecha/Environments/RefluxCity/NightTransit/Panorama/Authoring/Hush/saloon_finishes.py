from stagekit import *

P = b.PROP


def finishes():
    mats = {}
    for tag, albedo, lo, span, freq, relief, metal, tex in [
        ("Wool", (0.057, 0.030, 0.043), 0.57, 0.30, 3.8, 0.85, 0, "Canvas"),
        ("Welt", (0.021, 0.009, 0.012), 0.38, 0.22, 4, 0.4, 0, "Canvas"),
        ("Twine", (0.19, 0.108, 0.069), 0.5, 0.23, 3, 0.5, 0, "Canvas"),
        ("Tread", (0.032, 0.042, 0.047), 0.35, 0.27, 1.7, 0.51, 0, "Iron"),
        ("Hull", (0.134, 0.175, 0.167), 0.27, 0.27, 0.82, 0.24, 0.18, "Iron"),
        ("Spare", (0.246, 0.262, 0.224), 0.34, 0.29, 0.93, 0.29, 0.12, "Iron"),
        ("Frame", (0.039, 0.064, 0.069), 0.24, 0.32, 1.17, 0.38, 0.38, "Iron"),
        ("Bottle", (0.036, 0.094, 0.096), 0.20, 0.32, 0.68, 0.24, 0.19, "Iron"),
        ("Lacquer", (0.134, 0.045, 0.033), 0.25, 0.27, 0.83, 0.31, 0.23, "Iron"),
    ]:
        m = b.asset(
            G,
            "MI_" + tag,
            u.MaterialInstanceConstant,
            u.MaterialInstanceConstantFactoryNew,
        )
        M.set_material_instance_parent(m, load(b.D + "/M_SurfaceFinish"))
        M.set_material_instance_vector_parameter_value(m, "Albedo", b.COLOR(*albedo, 1))
        for k, v in zip(
            [
                "Minimum roughness",
                "Roughness spread",
                "Repeat",
                "Relief scale",
                "Metal",
            ],
            [lo, span, freq, relief, metal],
        ):
            M.set_material_instance_scalar_parameter_value(m, k, v)
        for k, t in [("Breakup", "Rough"), ("Relief", "Normal")]:
            tx = load(b.Q + tex + t)
            assert tx
            M.set_material_instance_texture_parameter_value(m, k, tx)
        M.update_material_instance(m)
        b.save(m)
        mats[tag] = m
    for tag, rgb in {
        "Stop": (4.8, 0.056, 0.024),
        "Milk": (1.55, 2.46, 2.67),
        "Pearl": (3.8, 3.54, 2.97),
        "Ember": (3.8, 1.28, 0.27),
        "Mint": (0.19, 2.23, 1.76),
        "Pilot": (9.0, 6.1, 2.8),
    }.items():
        m = b.asset(G, "M_" + tag, u.Material, u.MaterialFactoryNew)
        n = M.get_material_property_input_node(m, P.MP_EMISSIVE_COLOR)
        if not n:
            m.set_editor_property("shading_model", u.MaterialShadingModel.MSM_UNLIT)
            n = b.expr(
                m,
                u.MaterialExpressionConstant3Vector,
                -300,
                0,
                constant=b.COLOR(*rgb, 1),
            )
            assert M.connect_material_property(n, "", P.MP_EMISSIVE_COLOR)
        else:
            n.set_editor_property("constant", b.COLOR(*rgb, 1))
        M.recompile_material(m)
        b.save(m)
        mats[tag] = m
    m = b.dup(BASE + "/M_LowerLineDoublePane", G + "/M_Laminate")
    M.get_material_property_input_node(m, P.MP_SPECULAR).set_editor_property("r", 0.92)
    # Metric UVs, low film haze along the lower seal. E and W stay in world space.
    mist = "float mist=pow(saturate((abs(U.y+.446)-.45)*4.4+.17*(R.r-.45)),3.);"
    M.get_material_property_input_node(m, P.MP_ROUGHNESS).set_editor_property(
        "code", mist + "return .064+.105*R.r+.21*mist;"
    )
    M.get_material_property_input_node(m, P.MP_OPACITY).set_editor_property(
        "code", mist + "return .183+.54*F+.19*mist;"
    )
    n = M.get_material_property_input_node(m, P.MP_EMISSIVE_COLOR)
    n.set_editor_property(
        "code",
        """
// Faint rear surface return through the laminate. No time node or animated UVs.
float t=361./max(.24,abs(E.y));
float x=W.x-E.x*t, z=W.z-E.z*t;
float stepA=1.-smoothstep(.28,.392,abs(frac((x+30.)/328.)-.5));
float mask=1.-smoothstep(.075,.11,abs(frac(x/84.)-.5));
float lamp=exp(-abs(z-308.)/4.4)+.42*exp(-abs(z-292.)/2.4);
float kiosk=exp(-abs(z-245.)/85.)*exp(-abs(frac(x/531.)-.45)*14.);
float3 hue=lerp(float3(.23,.62,.76),float3(1.,.43,.126),saturate(1.-abs(x-7171.)/320.));
return (lamp*stepA*(.35+.46*mask)+.36*kiosk)*hue*(.36+F)*(.50+.72*R.r);
""",
    )
    M.recompile_material(m)
    b.save(m)
    mats["Pane"] = m
    return mats
