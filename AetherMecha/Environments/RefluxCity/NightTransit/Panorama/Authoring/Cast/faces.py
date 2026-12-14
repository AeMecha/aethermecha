"""Rest-space profile and expression-cage edits in metres, shared by every shape."""

import numpy as np, bpy
from mathutils import Vector


def ease(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def unit(p):
    return p / np.maximum(1e-9, np.linalg.norm(p, axis=-1, keepdims=True))


def read(o, seq):
    m = np.array(o.matrix_world)
    x = np.empty(len(seq) * 3, "f")
    seq.foreach_get("co", x)
    return x.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]


def write(o, seq, vs):
    m = np.array(o.matrix_world.inverted())
    seq.foreach_set(
        "co", np.ascontiguousarray(vs @ m[:3, :3].T + m[:3, 3], dtype="f").ravel()
    )


def form(v, ry):
    x, y, z = v.T
    r = np.abs(x)
    side = np.sign(x)
    h = (1 - ease(0.122, 0.151, r)) * ease(1.453, 1.50, z)
    front = ease(0.023, 0.078, -y) * h
    nose = np.exp(-(((x + 0.00065) / 0.026) ** 2) - ((z - 1.579) / 0.026) ** 2) * front
    if ry:
        # Recover the native bridge and tip, leaving some of the original mature profile.
        jaw = np.exp(-(((z - 1.541) / 0.062) ** 2)) * front
        xn = x * (1 - 0.164 * nose - 0.042 * jaw)
        yn = (
            y
            + 0.0198 * nose
            + 0.0039 * jaw
            + 0.0029 * front * np.exp(-(((z - 1.563) / 0.040) ** 2) - (x / 0.038) ** 2)
        )
        # Add lower jaw width and round the underside just shy of the lips.
        xn += (
            0.0044
            * np.tanh(x / 0.013)
            * np.exp(-(((z - 1.515) / 0.021) ** 2) - (r / 0.059) ** 4)
            * front
        )
        yn -= 0.0031 * np.exp(-(((z - 1.518) / 0.020) ** 2) - (x / 0.044) ** 2) * front
        zn = (
            z
            + 0.0013 * jaw
            - 0.0017 * front * np.exp(-((x / 0.041) ** 2) - ((z - 1.519) / 0.026) ** 2)
        )
        # Ear helix inclines toward the cranium. Keep the skin at its root fixed.
        ear = (
            h
            * ease(-0.029, -0.006, y)
            * ease(0.090, 0.112, r)
            * (1 - ease(1.621, 1.647, z))
        )
        xn -= side * (0.007 + 0.50 * np.maximum(r - 0.109, 0)) * ear
        yn += ear * (0.008 + 0.22 * (z - 1.598))
        zn += ear * (0.003 + (1.597 - z) * 0.075)
        neck = (
            (1 - ease(0.045, 0.075, r))
            * ease(1.432, 1.465, z)
            * (1 - ease(1.51, 1.537, z))
            * ease(-0.086, -0.057, y)
        )
        xn *= 1 + 0.048 * neck
        yn += 0.003 * neck
    else:
        xn = (
            x
            + 0.0016
            * np.tanh(x / 0.010)
            * np.exp(-(((z - 1.51) / 0.018) ** 2) - (x / 0.04) ** 2)
            * front
        )
        yn = (
            y
            + 0.0018 * nose
            - 0.00095
            * np.exp(-(((r - 0.048) / 0.028) ** 2) - ((z - 1.575) / 0.026) ** 2)
            * front
        )
        zn = z + 0.0008 * np.exp(-(((z - 1.499) / 0.019) ** 2)) * front
    return np.stack([xn, yn, zn], 1)


def comb(v, beard):
    s = v.reshape(-1, 6, 3).copy()
    root = s[:, :2, :].mean(1)
    x, y, z = root.T
    n = unit(root - np.array([0, -0.005, 1.565 if beard else 1.636]))
    if beard:
        n = unit(n * [1.1, 1, 0.33])
        w = ease(1.551, 1.524, z) * 0.66 + 0.26 * ease(0.03, 0.065, np.abs(x))
    else:
        w = 0.18 + 0.82 * ease(1.607, 1.707, z)
    rng = np.random.default_rng(121)
    lift = w * rng.uniform(0.0006, 0.0036, len(w))
    length = w * rng.uniform(0.1, 0.72, len(w))
    drift = rng.uniform(-0.00085, 0.00085, (len(w), 3)) * w[:, None]
    for j in range(2, 6):
        t = 1 if j == 5 else 0.55
        s[:, j] += (
            n * (lift * t)[:, None]
            + drift * t * t
            + (s[:, j] - root) * length[:, None] * 0.83
        )
    return s.reshape(-1, 3)


def revise_face(o, ry):
    d = o.data
    keys = list(d.shape_keys.key_blocks)
    d.calc_loop_triangles()
    skin = [t for t in d.loop_triangles if t.material_index == 5]
    tri = np.array([list(t.vertices) for t in skin])
    # Keep UV splits, eyelids, mouth aperture and neckline boundaries pinned.
    edges = np.concatenate([tri[:, [a, b]] for a, b in [(0, 1), (1, 2), (2, 0)]])
    edges, idx, count = np.unique(
        np.sort(edges, axis=1), axis=0, return_inverse=True, return_counts=True
    )
    a, b = edges.T
    base = len(d.vertices)
    ab, bc, ca = idx.reshape(3, -1) + base
    mask = np.unique(edges[count == 1])
    rest = read(o, keys[0].data)
    v = form(rest, ry)
    x, y, z = v.T
    lock = np.zeros(base, bool)
    lock[mask] = True
    f = np.where(abs(x) > 0.085, 0.47, 0.25) * ease(1.64, 1.62, z)
    f += 0.28 * np.exp(-(((z - 1.57) / 0.019) ** 2) - (x / 0.021) ** 2)
    f *= 1 - 0.96 * np.exp(
        -(((z - (1.544 if ry else 1.535)) / 0.013) ** 2) - (x / 0.036) ** 4
    )
    f[lock] = 0

    def relax(p):
        acc = np.zeros_like(p)
        np.add.at(acc, a, p[b] - p[a])
        np.add.at(acc, b, p[a] - p[b])
        return (
            p
            + acc
            * (f / np.maximum(np.bincount(edges.ravel(), minlength=base), 1))[:, None]
        )

    def split(p):
        q = relax(p)
        mid = (q[a] + q[b]) * 0.5
        # Reproject inserted skin vertices toward the local curved patch.
        mid += 0.28 * ((p[a] - q[a]) + (p[b] - q[b]))
        return np.concatenate([q, mid])

    def deform(src):
        v = form(src, ry)
        if ry:
            v[2056:] = comb(v[2056:], True)
        return split(v)

    new = deform(rest)
    fs = []
    mi = []
    uvs = []
    uv = d.uv_layers.active
    k = 0
    for t in d.loop_triangles:
        i, j, l = t.vertices
        U, V, W = [np.asarray(uv.data[m].uv) for m in t.loops]
        if t.material_index != 5:
            fs.append((i, j, l))
            mi.append(t.material_index)
            uvs.extend([U, V, W])
        else:
            ij, jl, li = ab[k], bc[k], ca[k]
            k += 1
            fs.extend([(i, ij, li), (ij, j, jl), (li, jl, l), (ij, jl, li)])
            mi.extend([5] * 4)
            A, B, C = (U + V) / 2, (V + W) / 2, (W + U) / 2
            uvs.extend([U, A, C, A, V, B, C, B, W, A, B, C])
    md = bpy.data.meshes.new("Portrait cage")
    md.from_pydata(
        (new @ np.array(o.matrix_world.inverted())[:3, :3].T).tolist(), [], fs
    )
    for m in d.materials:
        md.materials.append(m)
    md.polygons.foreach_set("material_index", np.asarray(mi, "i"))
    md.polygons.foreach_set("use_smooth", np.ones(len(mi), bool))
    layer = md.uv_layers.new(name="Surface")
    layer.data.foreach_set("uv", np.asarray(uvs, "f").ravel())
    groups = {g.index: (g.name, []) for g in o.vertex_groups}
    for vt in d.vertices:
        assert len(vt.groups) == 1 and vt.groups[0].weight > 0.999
        groups[vt.groups[0].group][1].append(vt.index)
    md.update()
    o.data = md
    for gn, ids in groups.values():
        if gn == "J_Bip_C_Head":
            ids += list(range(base, len(new)))
        if ids:
            (o.vertex_groups.get(gn) or o.vertex_groups.new(name=gn)).add(
                ids, 1.0, "REPLACE"
            )
    for i, old in enumerate(keys):
        nk = o.shape_key_add(name=old.name, from_mix=False)
        pts = new if i == 0 else deform(read(o, old.data))
        write(o, nk.data, pts)
        nk.slider_min = old.slider_min
        nk.slider_max = old.slider_max
        nk.value = 0
    md.update()
    # Keep silhouettes, nostrils, lip corners and orbits. Smooth only the broad cheek planes.
    normal = np.array([v.normal[:] for v in md.vertices])
    ns = normal.copy()
    for _ in range(2):
        n = ns[:base].copy() * 3
        np.add.at(n, a, ns[b])
        np.add.at(n, b, ns[a])
        ns[:base] = unit(n)
        ns[base:] = unit(ns[a] + ns[b])
    x, y, z = new.T
    weight = (
        (1 - ease(-0.09, -0.035, y))
        * ease(0.008, 0.026, abs(x))
        * (1 - ease(1.584, 1.607, z))
        * ease(1.523, 1.553, z)
        * 0.48
    )
    weight[mask] = 0
    md.normals_split_custom_set_from_vertices(
        unit(normal + (ns - normal) * weight[:, None]).tolist()
    )
    print(
        "CAGE",
        len(d.vertices),
        len(new),
        len(keys),
        "mouth span",
        new[110:494, 1].min(),
    )
