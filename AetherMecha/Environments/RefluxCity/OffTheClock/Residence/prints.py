"""One continuous UV sheet per original. Pins and tape on the margin or backing."""


def picture(mat, file, size, where, u, width, tilt, mount):
    name = next((S / "Prints").glob(file + "*-pre.*"))
    w = width
    h = width * size[1] / size[0]
    p = V(where)
    normal = -u.cross(Z)
    r = u * cos(tilt) + Z * sin(tilt)
    t = Z * cos(tilt) - u * sin(tilt)
    prints[mat] = dict(
        file=name.name,
        pixels=size,
        dimensions=(w, h),
        centre=list(p),
        right=list(r),
        up=list(t),
        mount=mount,
    )
    # The backing carries all attachments. No opaque overlay on the image.
    border = 0.032 if mount == "frame" else 0.014
    plaque(
        p - normal * 0.009,
        r,
        t,
        w + border * 2,
        h + border * 2,
        0.003,
        0.014,
        "Twine" if mount == "frame" else "Ink",
    )
    if mount == "frame":
        band(
            p - normal * 0.005, r, t, w + 0.085, h + 0.085, 0.021, 0.022, 0.013, "Frame"
        )
        for s in [-1, 1]:
            c(
                p + t * (0.5 * h + 0.027) + s * r * (0.38 * w),
                p + t * (0.5 * h + 0.027) + s * r * (0.38 * w) + normal * 0.006,
                0.006,
                "Copper",
            )
    else:
        for i in (-1, 1):
            for k in (-1, 1):
                if k == -1 and i == 1:
                    continue
                o = p + 0.46 * w * r * i + (0.5 * h + 0.006) * t * k
                if mount == "tape":
                    plaque(
                        o + normal * 0.001, r, t, 0.049, 0.01, 0.001, 0.0015, "Twine"
                    )
                else:
                    c(o - normal * 0.006, o + normal * 0.009, 0.004, "Zinc", 10)
                    c(
                        o + normal * 0.005,
                        o + normal * 0.012,
                        0.0055,
                        "Ochre" if k == 1 else "Red",
                        15,
                    )
    part(mat + "Mount", 0.0006, where)

    def point(x, y):
        ripple = sin(x * 15 + y * 5) * 0.0006 + cos(y * 8 - x * 9) * 0.0007
        curl = (
            ((x**6) * (1 - y) ** 5 * 0.019 + (1 - y) ** 10 * 0.004 + ripple)
            if mount != "frame"
            else 0.0002 * sin(5 * x)
        )
        return p + (x - 0.5) * w * r + (y - 0.5) * h * t + normal * curl

    # r is screen right. Unreal uses V-down, flipped by FBX import.
    quilt(
        [[point(i / 36, j / 24) for i in range(37)] for j in range(25)],
        lambda i, j: mat,
    )
    part(mat, 0, where)
    ob = bpy.context.object
    mesh = ob.data
    for i, loop in enumerate(mesh.loops):
        v = V(fab.point(mesh.vertices[loop.vertex_index].co))
        mesh.uv_layers[0].data[i].uv = (0.5 + v.dot(r) / w, 0.5 + v.dot(t) / h)
    objloc = ob.location.copy()
    ob.location = (0, 0, 0)
    bpy.ops.export_scene.fbx(
        filepath=str(S / ("SM_RM_" + mat + ".fbx")),
        use_selection=True,
        bake_anim=False,
        axis_forward="-Y",
        axis_up="Z",
        mesh_smooth_type="FACE",
    )
    ob.location = objloc
    # Pack the original into the editable file too.
    paper = mesh.materials[0]
    paper.use_nodes = True
    tex = paper.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(name))
    tex.image.pack()
    shader = paper.node_tree.nodes.get("Principled BSDF")
    paper.node_tree.links.new(tex.outputs["Color"], shader.inputs["Base Color"])
    shader.inputs["Roughness"].default_value = 0.67


for x in (-1.79, -0.87):
    b((x, -2.75, 1.883), (0.04, 0.298, 0.042), "Frame")
    b((x, -2.62, 1.89), (0.038, 0.039, 0.371), "Frame")
# Suspended pinboard over console, separate from the berth entrance
for x in (0.049, 0.568):
    c((x, -2.048, 1.785), (x, -2.048, 2.514), 0.009, "Cast")
    c((x, -2.048, 2.514), (x, -2.756, 2.514), 0.009, "Cast")
    c((x, -2.05, 2.115), (x, -2.05, 2.152), 0.015, "Zinc", 10)
b((0.307, -2.044, 1.808), (0.714, 0.044, 0.521), "Timber")
b((-0.107, -2.728, 1.473), (0.667, 0.018, 0.498), "Frame")
for x in (-0.357, 0.129):
    wire([(x, -2.828, 1.82), (x, -2.803, 1.842), (x, -2.733, 1.709)], 0.004, "Twine")
    b((x, -2.717, 1.716), (0.028, 0.024, 0.014), "Steel")
# Small magnet board on the face of the old distribution box
b((1.208, -1.352, 1.675), (0.039, 0.492, 0.492), "Cast")
b((1.234, -1.352, 1.675), (0.037, 0.442, 0.291), "Frame")
part("PrintRails", 0.001)
picture(
    "Collapse",
    "model_collapse",
    (1278, 625),
    (-1.296, -2.581, 1.873),
    X,
    1.113,
    0.006,
    "frame",
)
picture(
    "Believe",
    "can_you_believe",
    (1065, 750),
    (0.307, -2, 1.812),
    X,
    0.627,
    -0.034,
    "pins",
)
picture(
    "Ghost", "ghost_by", (1073, 744), (-0.107, -2.701, 1.473), X, 0.601, 0.032, "tape"
)
picture("Pagan", "pagan_by", (894, 894), (1.17, -1.352, 1.675), Y, 0.441, 0.018, "pins")
