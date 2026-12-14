from stagekit import *
from import_stock import rigging
from saloon_finishes import finishes


def mesh(a, tag):
    m = load(G + "/SM_RM_" + tag)
    assert m, tag
    comp = a.static_mesh_component
    comp.set_editor_property("override_materials", [])
    comp.set_static_mesh(m)
    comp.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)


def linked(actors, parent, name, tag):
    a = actors.get(name)
    if not a:
        a = b.ACTORS.spawn_actor_from_class(u.StaticMeshActor, V(0, 0, 0))
        a.set_actor_label(name)
        a.static_mesh_component.set_mobility(u.ComponentMobility.MOVABLE)
        r = u.AttachmentRule.SNAP_TO_TARGET
        a.attach_to_actor(parent, "", r, r, r, False)
        actors[name] = a
    mesh(a, tag)
    return a


def coach(seq, actors):
    rigging(b, u, G, finishes(), ("Fascia", "Jumpseat", "Laminate", "Saloon", "Shell"))
    for j, n in enumerate(
        ["Passenger car / lower line", "Night local / coach 1", "Night local / coach 2"]
    ):
        a = actors[n]
        mesh(a, "Shell")
        for t in ["Laminate", "Fascia", "Saloon"]:
            linked(actors, a, "Hush / " + t + " " + str(j), t)
    mesh(actors["Companion seat / aisle side"], "Jumpseat")


def runlight(
    seq, actors, n, tint, base, position=None, aim=None, size=None, kind="house"
):
    a = actors[n]
    k = c.binding(seq, n)
    lc = a.light_component
    lc.set_light_color(b.COLOR(*tint, 1))
    lc.set_editor_property("specular_scale", 0.055 if kind == "rail" else 0.24)
    if size:
        lc.set_editor_property("source_width", size[0])
        lc.set_editor_property("source_height", size[1])
        lc.set_editor_property("attenuation_radius", size[2])
    if position:
        ch = c.transform(k).get_all_channels()
        rot = u.MathLibrary.find_look_at_rotation(V(*position), V(*aim))
        for i, val in enumerate([*position, 0, rot.pitch, rot.yaw]):
            c.constant(ch[i], val)
        for f in range(0, 1220, 2):
            x, z = c.rail(f)
            c.key(ch[0], f, x + position[0])
            c.key(ch[2], f, z + position[2])
    sub = next((a for a in seq.get_bindings() if a.get_parent() == k), None)
    if not sub:
        lc.set_intensity(base)
        return
    ch = (
        sub.find_tracks_by_type(u.MovieSceneFloatTrack)[0]
        .get_sections()[0]
        .get_all_channels()[0]
    )
    c.constant(ch, base)
    for f in range(0, 1220, 2):
        x = c.rail(f)[0] + (position[0] if position else 0)
        pool = lambda x0, w: math.exp(-(((x - x0) / w) ** 2))
        out = (
            0.20
            + 0.62 * pool(7110, 125)
            + 0.97 * pool(7410, 111)
            + 0.39 * pool(7660, 88)
            + 0.76 * pool(7955, 133)
        )
        if kind == "amber":
            out = 0.125 + 0.85 * pool(7255, 138) + 0.8 * pool(7660, 118)
        if kind == "house":
            out = 0.967 + 0.028 * math.sin(1.3 * f / 24)
        c.key(ch, f, base * out)


def house(seq, actors):
    for args in [
        (
            "Jay / warm eyelight",
            (0.92, 0.88, 0.81),
            3.1,
            (46, 47, 236),
            (-41, 46, 208),
            (91, 42, 246),
        ),
        (
            "Jay / blue carriage practical",
            (0.729, 0.79, 0.79),
            4.8,
            (13, 61, 320),
            (-45, 58, 194),
            (42, 92, 315),
        ),
        (
            "Jay / window edge",
            (0.155, 0.57, 0.70),
            10.6,
            (-86, 130, 252),
            (-39, 50, 202),
            (113, 48, 228),
            "rail",
        ),
        (
            "Ryder / aisle brass kicker",
            (0.253, 0.48, 0.49),
            3.1,
            (-102, -43, 283),
            (-44, 23, 216),
            (67, 83, 250),
        ),
        (
            "Ryder / window book light",
            (0.43, 0.74, 0.85),
            5.4,
            (5, 126, 225),
            (-38, 26, 208),
            (87, 84, 282),
            "rail",
        ),
        (
            "Jay / passing sign",
            (1.0, 0.394, 0.164),
            5.3,
            (46, 137, 251),
            (-35, 58, 199),
            (55, 65, 330),
            "amber",
        ),
        (
            "Neoma / blue carriage practical",
            (0.34, 0.53, 0.56),
            3.6,
            (-232, -51, 312),
            (-221, -21, 197),
            (40, 106, 318),
        ),
        (
            "Neoma / passing sign",
            (0.15, 0.54, 0.66),
            4.8,
            (-214, 119, 242),
            (-226, -4, 204),
            (50, 55, 260),
            "rail",
        ),
        (
            "Rear bench / blue carriage practical",
            (0.21, 0.46, 0.48),
            3.8,
            (-350, 75, 312),
            (-400, 18, 191),
            (49, 85, 356),
        ),
        (
            "Rear bench / passing sign",
            (0.21, 0.47, 0.54),
            4.3,
            (-294, 132, 239),
            (-324, 33, 190),
            (40, 81, 262),
            "rail",
        ),
        ("Far bench / blue carriage practical", (0.22, 0.38, 0.42), 3.3),
        ("Far bench / passing sign", (0.15, 0.5, 0.64), 3.1, None, None, None, "rail"),
        ("Seating / soft reflected aisle light", (0.55, 0.64, 0.68), 0.87),
    ]:
        runlight(seq, actors, *args)


def study(seq, actors, tag, pos, aim, focal, stop):
    name = "Hush / " + tag
    cam = actors.get(name) or b.ACTORS.spawn_actor_from_class(
        u.CineCameraActor, V(*pos)
    )
    cam.set_actor_label(name)
    cc = cam.get_cine_camera_component()
    fb = cc.filmback
    fb.sensor_width = 36
    fb.sensor_height = 20.25
    cc.filmback = fb
    cc.current_focal_length = focal
    cc.current_aperture = stop
    fs = cc.focus_settings
    fs.focus_method = u.CameraFocusMethod.MANUAL
    fs.manual_focus_distance = math.dist(pos, aim)
    cc.focus_settings = fs
    k = next((q for q in seq.get_bindings() if str(q.get_display_name()) == name), None)
    if not k:
        k = seq.add_possessable(cam)
        k.set_display_name(name)
        sec = k.add_track(u.MovieScene3DTransformTrack).add_section()
        sec.set_range(0, 1219)
    ch = c.transform(k).get_all_channels()
    rot = u.MathLibrary.find_look_at_rotation(V(*pos), V(*aim))
    for i, val in enumerate([*pos, 0, rot.pitch, rot.yaw, 1, 1, 1]):
        c.constant(ch[i], val)
    for f in range(696, 941):
        x, z = c.rail(f)
        c.key(ch[0], f, x + pos[0])
        c.key(ch[2], f, z + pos[2])
    for tr in seq.find_tracks_by_type(u.MovieSceneCameraCutTrack):
        for cut in tr.get_sections():
            if cut.get_start_frame() <= 826 < cut.get_end_frame():
                cut.set_camera_binding_id(seq.get_binding_id(k))
    b.save(seq)
