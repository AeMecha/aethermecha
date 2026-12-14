"""Nightglass • isolate new levels, keep the Hush pressings and the 70-second conform."""

from pathlib import Path
import math, sys

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here.parent / "Hush"), str(here.parent / "Warmth")]
import berth
from stagekit import u, b, c, V, load, SEATS, BASE as ORIGIN, PRE as CAST, G as STOCK

G = c.G = b.P + "/Nightglass"
RAW = c.RAW = c.RAW.parent / "Nightglass"
RAW.mkdir(exist_ok=True, parents=True)
cars = ["Passenger car / lower line", "Night local / coach 1", "Night local / coach 2"]


def job(part, name, start, end, width=1920, samples=5, step=1, opening=False):
    c.settings(part, name, start, end, width, samples)
    cfg = load(G + "/MRQ_" + name)
    out = cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
    out.output_directory = u.DirectoryPath(
        "{project_dir}/Saved/MovieRenders/Nightglass/" + name
    )
    out.output_frame_step = step
    if opening:
        cfg.find_or_add_setting_by_class(
            u.MoviePipelineCameraSetting
        ).shutter_timing = u.MoviePipelineShutterTiming.FRAME_OPEN
    b.save(cfg)


def dress(seq, actors, exterior):
    # Do not reimport or change the source meshes. Each carriage gets the same fixtures.
    for i, n in enumerate(cars):
        a = actors[n]
        if exterior:
            berth.mesh(a, "Shell")
            for tag in ("Laminate", "Fascia", "Saloon"):
                berth.linked(actors, a, "Hush / " + tag + " " + str(i), tag)
            m = actors["Night local / fitted metalwork " + str(i)]
            berth.mesh(m, "Pressings")
            for tag in ("Crown", "Bogies"):
                berth.linked(actors, m, "Hush / " + tag + " " + str(i), tag)
        sc = a.static_mesh_component
        slot = sc.get_material_index("Pearl")
        assert slot >= 0
        sc.set_material(slot, load(STOCK + "/M_Milk"))
    if exterior:
        berth.mesh(actors["Companion seat / aisle side"], "Jumpseat")
        for who, label in SEATS.items():
            sk = actors[label].skeletal_mesh_component
            sk.set_editor_property("override_materials", [])
            sk.set_skeletal_mesh_asset(load(CAST + "/SK_" + who + "_KiKi"))
            anim = load(CAST + "/A_" + who + "_Acting")
            sk.set_animation(anim)
            s = (
                c.binding(seq, label)
                .find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0]
                .get_sections()[0]
            )
            params = s.params
            params.animation = anim
            s.params = params
        actors["Jay / hair under beanie"].get_component_by_class(
            u.GroomComponent
        ).set_material(0, load(CAST + "/M_CapFibers"))
    # Use the original pilot glass for the in-motion close shot under Lumen.
    for name in ("Body", "Armour", "Left", "Right", "Casings"):
        sc = actors["Azure Gate lead / " + name].static_mesh_component
        for slot, mat in [
            ("TrainLivery", "MI_Bottle"),
            ("Graphite", "MI_Bottle"),
            ("Carbon", "MI_Frame"),
            ("LED", "M_Ember"),
        ]:
            idx = sc.get_material_index(slot)
            if idx >= 0:
                sc.set_material(idx, load(STOCK + "/" + mat))
    sc = actors["Azure Gate lead / Body"].static_mesh_component
    sc.set_material(
        sc.get_material_index("Windshield"), load(c.N + "/M_NightPressureGlass")
    )


def gate(x, spans):
    return sum(a * math.exp(-(((x - p) / w) ** 2)) for p, w, a in spans)


# All positions are in track centimetres. Soft falloffs describe adjacent structures.
def spill(x, kind):
    if kind == "pane":
        return 0.40 + 0.66 * spill(x, "vent") + 0.27 * spill(x, "opposite")
    if kind == "vent":
        return 0.11 + gate(
            x,
            [
                (660, 245, 0.56),
                (2040, 370, 0.67),
                (3090, 303, 0.94),
                (4430, 310, 0.35),
                (5690, 421, 0.76),
                (6540, 243, 0.35),
                (7400, 389, 0.78),
                (8050, 181, 0.32),
                (9050, 328, 0.83),
                (10400, 498, 0.73),
                (11870, 320, 0.95),
                (13960, 555, 0.32),
            ],
        )
    if kind == "display":
        return 0.024 + gate(
            x,
            [
                (2380, 327, 0.30),
                (5410, 400, 0.75),
                (6400, 305, 0.29),
                (8090, 296, 0.64),
                (8495, 215, 0.38),
                (11400, 340, 0.44),
            ],
        )
    if kind == "opposite":
        return 0.094 + gate(
            x,
            [
                (240, 224, 0.48),
                (1740, 369, 0.47),
                (2700, 195, 0.68),
                (4100, 375, 0.31),
                (4980, 472, 0.56),
                (6240, 302, 0.79),
                (6990, 339, 0.53),
                (7680, 167, 0.45),
                (8410, 352, 0.57),
                (9870, 470, 0.59),
                (12520, 576, 0.57),
            ],
        )
    return 1.0


# Map the old bindings to fixtures or disable them. The window light sits outside
# the pressure skin. Mullions, door frames and passengers interrupt its return.
def lights(seq, actors, ext):
    blue = (0.177, 0.54, 0.85)
    deck = (0.235, 0.56, 0.78)
    rig = [
        (
            "Jay / warm eyelight",
            "pane",
            (0.12, 0.483, 0.79),
            6.5,
            (57, 124, 230),
            (-67, 24, 189),
            (130, 101, 302),
            False,
        ),
        (
            "Ryder / aisle brass kicker",
            "off",
            deck,
            0,
            (0, -60, 320),
            (0, -60, 180),
            (66, 15, 208),
            False,
        ),
        (
            "Jay / blue carriage practical",
            "fixed",
            deck,
            4.26,
            (3, 61, 325),
            (-22, 57, 141),
            (16, 99, 312),
            True,
        ),
        (
            "Jay / window edge",
            "vent",
            (0.142, 0.60, 0.94),
            21,
            (-99, 199, 257),
            (-26, 0, 181),
            (86, 52, 419),
            True,
        ),
        (
            "Ryder / window book light",
            "opposite",
            blue,
            25,
            (61, -193, 238),
            (-30, 47, 194),
            (112, 68, 508),
            True,
        ),
        (
            "Jay / passing sign",
            "display",
            (0.16, 0.645, 0.68),
            7,
            (76, 174, 230),
            (-25, 12, 177),
            (101, 42, 438),
            True,
        ),
        (
            "Neoma / blue carriage practical",
            "fixed",
            (0.22, 0.45, 0.56),
            2.32,
            (-251, -61, 325),
            (-223, -40, 183),
            (18, 93, 308),
            True,
        ),
        (
            "Neoma / passing sign",
            "vent",
            blue,
            15,
            (-206, 204, 258),
            (-237, -49, 169),
            (91, 65, 454),
            True,
        ),
        (
            "Rear bench / blue carriage practical",
            "fixed",
            (0.23, 0.43, 0.60),
            2.63,
            (-389, 59, 321),
            (-370, 55, 144),
            (18, 74, 295),
            False,
        ),
        (
            "Rear bench / passing sign",
            "opposite",
            blue,
            13,
            (-327, -179, 239),
            (-325, 49, 188),
            (58, 82, 383),
            True,
        ),
        (
            "Far bench / blue carriage practical",
            "fixed",
            deck,
            3.35,
            (137, 61, 320),
            (113, 37, 180),
            (19, 100, 389),
            True,
        ),
        (
            "Far bench / passing sign",
            "vent",
            blue,
            14,
            (250, 185, 243),
            (198, -2, 191),
            (93, 58, 360),
            True,
        ),
        (
            "Seating / soft reflected aisle light",
            "fixed",
            (0.177, 0.535, 0.85),
            4.75,
            (132, 31, 236),
            (-151, 30, 182),
            (212, 141, 448),
            False,
        ),
    ]
    for n, kind, tint, power, p, q, size, shadow in rig:
        a = actors[n]
        lc = a.light_component
        lc.set_cast_shadows(shadow)
        lc.set_light_function_material(None)
        lc.set_light_color(b.COLOR(*tint, 1))
        lc.set_intensity(power)
        lc.set_editor_property("specular_scale", 0.24 if kind == "fixed" else 0.16)
        for key, v in zip(
            ("source_width", "source_height", "attenuation_radius"), size
        ):
            lc.set_editor_property(key, v)
        lc.set_volumetric_scattering_intensity(0.022)
        k = c.binding(seq, n)
        channels = c.transform(k).get_all_channels()
        rot = u.MathLibrary.find_look_at_rotation(V(*p), V(*q))
        for ch, v in zip(channels, [*p, 0, rot.pitch, rot.yaw]):
            c.constant(ch, v)
        sub = next((k2 for k2 in seq.get_bindings() if k2.get_parent() == k), None)
        if not sub and kind not in ["fixed", "off"]:
            sub = seq.add_possessable(lc)
            sub.set_parent(k)
            track = sub.add_track(u.MovieSceneFloatTrack)
            track.set_property_name_and_path("Intensity", "Intensity")
            sec = track.add_section()
            sec.set_range(-48, 506)
        if sub:
            intensity = (
                sub.find_tracks_by_type(u.MovieSceneFloatTrack)[0]
                .get_sections()[0]
                .get_all_channels()[0]
            )
            c.constant(intensity, power)
        for frame in range(-48, 507, 2) if ext else range(0, 1221, 2):
            x, z = c.rail(frame, ext)
            c.key(channels[0], frame, x + p[0])
            c.key(channels[2], frame, z + p[2])
            if kind not in ["fixed", "off"]:
                c.key(intensity, frame, power * spill(x + p[0], kind))
    # Soft shadow of distant louvres on the near-pane bounce, in world space.
    shade = b.dup(ORIGIN + "/M_GirderShadow", G + "/M_Wayside")
    node = b.M.get_material_property_input_node(shade, b.PROP.MP_EMISSIVE_COLOR)
    node.set_editor_property(
        "code",
        """
float x=P.x+.43*P.y-.74*(P.z-205.);
float s=abs(frac(x/938.+.367)-.5)*938.;
float d=abs(frac((x+.82*P.z)/1462.+.249)-.5)*1462.;
float band=1.-smoothstep(19.,124.,s);
float rail=1.-smoothstep(8.,68.,abs(s-162.));
float arch=1.-smoothstep(39.,149.,d);
return (1.-.68*band)*(1.-.24*rail)*(1.-.61*arch);
""",
    )
    b.M.recompile_material(shade)
    b.save(shade)
    for label in [
        "Jay / warm eyelight",
        "Ryder / window book light",
        "Neoma / passing sign",
        "Far bench / passing sign",
        "Rear bench / passing sign",
        "Jay / window edge",
    ]:
        actors[label].light_component.set_light_function_material(shade)
    if not ext:
        for n, v in [
            ("Cutting / service rail", 505.6),
            ("Cutting / work lamp", 46.3),
            ("Cutting / glass return", 136.42),
            ("Cutting / clerestory", 294.1),
            ("Cutting / portico", 235.62),
        ]:
            actors[n].light_component.set_intensity(v)
    else:
        # Distant carriage bank proxies in the outside levels. The lead car
        # already has the full row of interior practicals, unlike its trailers.
        for i, power in enumerate((9, 38, 49), 1):
            bank = actors["Saloon / practical bank " + str(i)].light_component
            bank.set_light_color(b.COLOR(0.21, 0.50, 0.70, 1))
            bank.set_intensity(power)
    # Only cool returns on those two service fixtures that shine into a window.
    for name, col in [
        ("Cutting / work lamp", (0.26, 0.51, 0.61)),
        ("Cutting / marker", (0.13, 0.47, 0.49)),
    ]:
        if name in actors:
            actors[name].light_component.set_light_color(b.COLOR(*col, 1))


def siding(seq, actors):
    """Keep the Hush inset on the passenger reverse. Offstage on the two plate inserts."""
    bindings = {str(k.get_display_name()): k for k in seq.get_bindings()}
    for n, a in actors.items():
        if not (
            n.startswith(("Crossing /", "Last shift /", "Cutting /"))
            and isinstance(a, u.StaticMeshActor)
        ):
            continue
        k = bindings.get(n) or seq.add_possessable(a)
        k.set_display_name(n)
        for track in k.find_tracks_by_type(u.MovieSceneVisibilityTrack):
            k.remove_track(track)
        sec = k.add_track(u.MovieSceneVisibilityTrack).add_section()
        sec.set_range(-8, 1219)
        v = sec.get_all_channels()[0]
        v.set_default(True)
        for f, show in ((-8, True), (340, False), (506, True)):
            v.add_key(u.FrameNumber(f), show)
