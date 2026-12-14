"""Recast the four exact stills with reversible environment-only changes."""

import unreal as u
from pathlib import Path
import sys, json, math, gc

root = Path(__file__).parent
source = root.parent / "Authoring"
pano = root.parents[1] / "NightTransit/Panorama/Authoring"
sys.path[:0] = [str(root), str(pano / "Hush"), str(pano / "Warmth")]
from stagekit import b, c, V, M, load, G as RAIL
from salvage import rigging
from travel import *
import finishes

G0 = "/Game/AetherMecha/Cinematics/RefluxCity/OffTheClock"
G = c.G = G0 + "/Residence"
c.RAW = c.RAW.parent / "Residence"
A = b.ACTORS
R = u.Rotator
P = b.PROP
data = json.loads((root / "Residence.json").read_text())
geo_code = (source / "home.py").read_text()
exec("def spawn(" + geo_code.split("def spawn(")[1].split("def cast(")[0])
exec("def light(" + geo_code.split("def light(")[1].split("def lighting(")[0])
colors = {
    "TeaLight": (1, 0.428, 0.146),
    "Opal": (0.91, 0.899, 0.80),
    "Violet": (0.53, 0.28, 1),
}


def paper():
    master = b.asset(G, "M_OffsetPrint", u.Material, u.MaterialFactoryNew)
    finishes.clear(master)
    files = {}
    for label, ref in data["prints"].items():
        key = "T_" + label
        if not b.E.does_asset_exist(G + "/" + key):
            job = u.AssetImportTask()
            job.filename = str(root / "Source/Prints" / ref["file"])
            job.destination_name = key
            job.destination_path = G
            job.automated = job.save = True
            b.TOOLS.import_asset_tasks([job])
        tx = load(G + "/" + key)
        assert tx, key
        tx.set_editor_property("srgb", True)
        tx.set_editor_property(
            "compression_settings", u.TextureCompressionSettings.TC_EDITOR_ICON
        )
        tx.set_editor_property("address_x", u.TextureAddress.TA_CLAMP)
        tx.set_editor_property("address_y", u.TextureAddress.TA_CLAMP)
        b.save(tx)
        files[label] = tx
    master.set_editor_property("two_sided", True)
    image = b.expr(
        master,
        u.MaterialExpressionTextureSampleParameter2D,
        -790,
        -450,
        parameter_name="Print",
        texture=files["Collapse"],
    )
    assert M.connect_material_property(image, "RGB", P.MP_BASE_COLOR)
    uv = b.expr(
        master,
        u.MaterialExpressionTextureCoordinate,
        -1120,
        154,
        u_tiling=6.0,
        v_tiling=5.0,
    )
    for ch, sampler, prop, calc, typ, y in [
        (
            "Normal",
            "NORMAL",
            P.MP_NORMAL,
            "return normalize(float3(Weave.xy*.117,1.));",
            b.RGB,
            120,
        ),
        ("Rough", "MASKS", P.MP_ROUGHNESS, "return .53+.22*Weave.r;", b.SCALAR, 420),
    ]:
        sample = b.expr(
            master,
            u.MaterialExpressionTextureSample,
            -782,
            y,
            texture=load(b.Q + "Canvas" + ch),
            sampler_type=getattr(u.MaterialSamplerType, "SAMPLERTYPE_" + sampler),
        )
        assert M.connect_material_expressions(uv, "", sample, "UVs")
        assert M.connect_material_property(
            b.custom(master, calc, typ, -355, y, Weave=sample), "", prop
        )
    M.recompile_material(master)
    b.save(master)
    result = {}
    for n, tx in files.items():
        inst = b.asset(
            G,
            "MI_" + n,
            u.MaterialInstanceConstant,
            u.MaterialInstanceConstantFactoryNew,
        )
        M.set_material_instance_parent(inst, master)
        M.set_material_instance_texture_parameter_value(inst, "Print", tx)
        M.update_material_instance(inst)
        b.save(inst)
        result[n] = inst
    return result


def finishes_for_residence():
    mats = paper()
    for name, clr in colors.items():
        m = b.asset(G, "M_" + name, u.Material, u.MaterialFactoryNew)
        finishes.clear(m)
        e = b.expr(
            m,
            u.MaterialExpressionConstant3Vector,
            -216,
            54,
            constant=b.COLOR(*(v * 9.0 for v in clr), 1),
        )
        assert M.connect_material_property(e, "", P.MP_EMISSIVE_COLOR)
        M.recompile_material(m)
        b.save(m)
        mats[name] = m
    for key, tint in [("Ink", (0.033, 0.047, 0.065)), ("Berry", (0.142, 0.035, 0.059))]:
        inst = b.dup(G0 + "/MI_Cloth", G + "/MI_" + key)
        M.set_material_instance_vector_parameter_value(
            inst, "Albedo", b.COLOR(*tint, 1)
        )
        M.update_material_instance(inst)
        b.save(inst)
        mats[key] = inst
    for key in "Wool Welt Twine Hull Spare Frame Bottle Lacquer Tread".split():
        mats[key] = load(RAIL + "/MI_" + key)
    for key in "Stop Milk Mint Ember Pearl Pilot".split():
        mats[key] = load(RAIL + "/M_" + key)
    for key in "Timber Cloth Casing".split():
        mats[key] = load(G0 + "/MI_" + key)
    for key in "Concrete SootBrick Masonry Repair".split():
        mats[key] = load("/Game/AetherMecha/Research/PressureHouse/Finishes/M_" + key)
    mats["Pane"] = load(b.D + "/SurfaceBenchmark/Materials/MI_TransitLaminate")
    mats["Rubber"] = load(b.P + "/Condenser04/Finishes/MI_Gasket")
    mats["Patch"] = load(b.P + "/Condenser04/Finishes/MI_Repair")
    return mats


def decorate():
    seq, actors = c.clone(G0, "TransferSix", "TransferSix", "Residence")
    assert (
        b.EDITOR.get_editor_world().get_path_name().split(".")[0] == G + "/L_Residence"
    )
    actors = {
        a.get_actor_label(): a
        for a in A.get_all_level_actors()
        if isinstance(a, u.RectLight)
    }
    for key, strength in {
        "Bench above sofa": 31,
        "Wall bounce": 10,
        "Garage opening": 33,
        "Conduit return": 12,
        "Desk hood": 20,
        "Wayfinding": 16,
        "Relay chase": 48,
        "Overdoor reflector": 10,
        "Service landing": 42,
    }.items():
        actors[key].light_component.set_intensity(strength)
    actors["Wayfinding"].set_actor_location(V(-86, 608, 214), False, False)
    actors["Marker"].set_actor_location(V(133, 731, 137), False, False)
    del actors
    previous = set(data["replace"])

    for a in list(A.get_all_level_actors()):
        if "ResidenceLayer" in map(str, a.tags) or (
            isinstance(a, u.StaticMeshActor) and a.get_actor_label() in previous
        ):
            A.destroy_actor(a)
    existing = {a.get_name() for a in A.get_all_level_actors()}
    mats = finishes_for_residence()
    rigging(b, u, G, mats, [x[6:] for x in data["modules"]])
    for sm, info in data["modules"].items():
        label = sm[6:]
        if label in ("Leaf", "FootLeaf"):
            continue
        geo(
            {"Threshold": "Portal surround", "Wayfinding": "Signs"}.get(label, label),
            G + "/" + sm,
            tuple(x * 100 for x in info["home_origin"]),
        )
    s = u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
    for i in range(count):
        name = "Leaf" if i else "FootLeaf"
        mesh = load(G + "/SM_RM_" + name)
        if not s.get_simple_collision_count(mesh):
            assert s.add_simple_collisions(mesh, u.ScriptCollisionShapeType.BOX) >= 0
            b.save(mesh)
        x, y, z, r = shutter(i, 1)
        leaf = geo(
            "Shutter %02d" % i,
            G + "/SM_RM_" + name,
            (x, y * 100, z * 100),
            folder="Entry / sectional door",
        )
        leaf.set_actor_rotation(R(roll=math.degrees(r)), False)
        leaf.set_actor_enable_collision(True)
        leaf.static_mesh_component.set_collision_profile_name("BlockAllDynamic")
    # Fixture output and the dim spill on individual mounting surfaces.
    for i, (pt, n) in enumerate(data["lights"]):
        a = spawn(
            u.PointLight,
            "Garland %02d" % i,
            tuple(x * 100 for x in pt),
            group="Personal / bulbs",
        )
        lamp = a.light_component
        lamp.set_mobility(u.ComponentMobility.MOVABLE)
        lamp.set_light_color(u.LinearColor(*colors[n], 1))
        lamp.set_source_radius(0.86)
        lamp.set_intensity(0.078)
        lamp.set_attenuation_radius(30)
        lamp.set_volumetric_scattering_intensity(0.0)
        lamp.set_cast_shadows(True)
    light(
        "Return from the domestic rail",
        (-82, -197, 239),
        (-99, -260, 164),
        (0.64, 0.69, 0.95),
        6,
        74,
        6,
        198,
    )
    light(
        "Curtain cord",
        (-38, -221, 191),
        (-14, -271, 149),
        (0.51, 0.72, 0.83),
        3.8,
        25,
        3,
        99,
    )
    light(
        "Pinboard", (-8, -146, 192), (39, -239, 160), (0.53, 0.72, 0.96), 3, 66, 4, 161
    )
    light(
        "Door phone",
        (-176, 249, 213),
        (-183, 296, 134),
        (0.28, 0.64, 0.76),
        6,
        31,
        4,
        157,
    )
    light(
        "Bench task return",
        (270, -73, 203),
        (307, 20, 79),
        (0.32, 0.54, 0.78),
        9,
        41,
        9,
        165,
    )
    light(
        "Inspection spill",
        (290, -240, 136),
        (345, -205, 75),
        (0.36, 0.55, 0.72),
        6,
        40,
        8,
        136,
    )
    for a in A.get_all_level_actors():
        if a.get_name() not in existing:
            a.tags = ["OffClockStudy", "ResidenceLayer"]
    world = b.EDITOR.get_editor_world()
    for k in seq.get_bindings():
        obj = seq.locate_bound_objects(k, world)
        assert len(obj) == 1 and isinstance(
            obj[0], (u.SkeletalMeshActor, u.CineCameraActor)
        ), k.get_display_name()
    c.save(seq)
    for name, w, samp in [
        ("Layout", 1280, 3),
        ("ProofPath", 1440, 10),
        ("HomePath", 2560, 64),
    ]:
        c.settings("Residence", name, 0, 4, w, samp)
        cfg = load(G + "/MRQ_" + name)
        cfg.find_setting_by_class(
            u.MoviePipelineOutputSetting
        ).output_directory = u.DirectoryPath(
            "{project_dir}/Saved/MovieRenders/Residence/" + name
        )
        cfg.find_or_add_setting_by_class(
            u.MoviePipelineCameraSetting
        ).shutter_timing = u.MoviePipelineShutterTiming.FRAME_OPEN
        b.save(cfg)
    print("HOME_READY", len(data["modules"]), len(data["lights"]))


decorate()
gc.collect()
u.SystemLibrary.collect_garbage()
