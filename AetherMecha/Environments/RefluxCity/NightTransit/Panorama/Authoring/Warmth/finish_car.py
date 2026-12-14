"""Contact wear and directional window returns on the carriage itself."""

from common import b, u, G

M = b.M
P = b.PROP
F = b.D + "/SurfaceBenchmark/Materials"


def car_materials():
    seat = b.asset(
        G,
        "MI_ChannelWeave",
        u.MaterialInstanceConstant,
        u.MaterialInstanceConstantFactoryNew,
    )
    M.set_material_instance_parent(seat, u.load_asset(b.D + "/M_SurfaceFinish"))
    M.set_material_instance_vector_parameter_value(
        seat, "Albedo", b.COLOR(0.080, 0.043, 0.036, 1)
    )
    for key, v in [
        ("Minimum roughness", 0.51),
        ("Roughness spread", 0.32),
        ("Repeat", 2.8),
        ("Relief scale", 0.64),
        ("Metal", 0.0),
    ]:
        M.set_material_instance_scalar_parameter_value(seat, key, v)
    for slot, kind in [("Breakup", "Rough"), ("Relief", "Normal")]:
        M.set_material_instance_texture_parameter_value(
            seat, slot, u.load_asset(b.Q + "Canvas" + kind)
        )
    M.update_material_instance(seat)
    b.save(seat)
    m = b.asset(G, "M_LowerLineDoublePane", u.Material, u.MaterialFactoryNew)
    M.delete_all_material_expressions(m)
    m.set_editor_property("blend_mode", u.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", True)
    m.set_editor_property(
        "translucency_lighting_mode",
        u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING,
    )
    uv = b.expr(m, u.MaterialExpressionTextureCoordinate, -1270, 0)
    sample = b.expr(
        m,
        u.MaterialExpressionTextureSample,
        -1000,
        0,
        texture=u.load_asset(b.Q + "IronRough"),
        sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS,
    )
    M.connect_material_expressions(uv, "", sample, "UVs")
    fr = b.expr(m, u.MaterialExpressionFresnel, -900, 280, exponent=2.6)
    world = b.expr(m, u.MaterialExpressionWorldPosition, -1000, 620)
    eye = b.expr(m, u.MaterialExpressionCameraVectorWS, -1000, 780)

    def pin(obj, prop):
        assert M.connect_material_property(obj, "", prop)

    pin(
        b.expr(
            m,
            u.MaterialExpressionConstant3Vector,
            -470,
            -390,
            constant=b.COLOR(0.032, 0.065, 0.081, 1),
        ),
        P.MP_BASE_COLOR,
    )
    pin(
        b.custom(
            m,
            "return .104+.10*R.r+.11*pow(abs(U.y*2.-1.),8.);",
            b.SCALAR,
            -420,
            -180,
            R=sample,
            U=uv,
        ),
        P.MP_ROUGHNESS,
    )
    pin(
        b.custom(
            m,
            "return .083+.30*F+.068*pow(abs(U.y*2.-1.),9.)*(.4+R.r);",
            b.SCALAR,
            -420,
            140,
            F=fr,
            U=uv,
            R=sample,
        ),
        P.MP_OPACITY,
    )
    pin(b.expr(m, u.MaterialExpressionConstant, -400, 320, r=0.57), P.MP_SPECULAR)
    pin(
        b.custom(
            m,
            """
// A virtual second surface return of the signs on the opposite platform.
// Project through the near pane along the eye ray onto the line across the tracks.
float t=570./max(.22,abs(E.y));
float x=W.x-t*E.x; float z=W.z-t*E.z;
float2 q=float2(x,z);
float amber=exp(-pow(abs((x-6440.)/610.),2.))+exp(-pow(abs((x-2590.)/485.),2.));
float tower=exp(-pow(abs((x-8300.)/430.),2.));
float3 hue=lerp(float3(.07,.37,.58),float3(1.,.44,.14),saturate(amber));
hue=lerp(hue,float3(.10,.76,.57),tower);
float portal=1.-smoothstep(.16,.43,abs(frac(x/425.)-.5));
float stripe=exp(-abs(z-307.)/24.)+.45*exp(-abs(z-258.)/8.);
float slit=exp(-abs(frac(x/235.)-.53)*40.)*exp(-abs(z-240.)/440.);
return hue*(.64*portal*stripe+.28*slit+.24*portal*exp(-abs(z-254.)/240.))*(.4+.65*F)*(.8+.32*R.r);
""",
            b.RGB,
            -365,
            600,
            E=eye,
            W=world,
            F=fr,
            R=sample,
        ),
        P.MP_EMISSIVE_COLOR,
    )
    M.recompile_material(m)
    b.save(m)
    metals = {
        "TrainNickel": "DarkPlate",
        "Brass": "Oxidized",
        "RailEnamel": "RailPaint",
        "CabLining": "Gasket",
        "RailRoof": "RoofCrown",
        "RailSkirt": "RunningGear",
        "Iron": "RailSteel",
        "RailOxide": "Oxidized",
        "TreadSteel": "DarkPlate",
    }
    return dict(
        {k: u.load_asset(F + "/MI_" + v) for k, v in metals.items()},
        Window=m,
        Coat=seat,
    )


def apply(actors, mat):
    for n, a in actors.items():
        if not isinstance(a, u.StaticMeshActor):
            continue
        c = a.static_mesh_component
        if (
            not c.static_mesh
            or c.static_mesh.get_name() not in ("SM_NightCar", "SM_NightCompanionSeat")
            and not n.startswith(
                ("Passenger car /", "Night local / coach", "Companion seat /")
            )
        ):
            continue
        for k, v in mat.items():
            i = c.get_material_index(k)
            if i >= 0:
                assert v, k
                c.set_material(i, v)
