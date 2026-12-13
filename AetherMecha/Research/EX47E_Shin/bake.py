"""Bake a 4K unique atlas from local-space surface points. Run with NumPy, OpenCV, SciPy and embreex."""

import ctypes, tempfile, subprocess, json
from pathlib import Path
import cv2, numpy as np
from scipy.spatial import cKDTree
from embreex import rtcore_scene, mesh_construction
from PIL import Image, ImageDraw, ImageFont

here = Path(__file__).resolve().parent
textures = here / "Textures"
textures.mkdir(exist_ok=True)
scan = here.parents[1] / "Environments/RefluxCity/MaintenanceRoom/JaysQuarters/Surfaces"
out = here.parents[1] / "Renders/Research/EX47E_Shin"
size = 4096


def unit(x):
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12)


def engine(v, t):
    scene = rtcore_scene.EmbreeScene()
    geometry = mesh_construction.TriangleMesh(
        scene, np.ascontiguousarray(v, "f"), np.ascontiguousarray(t, "i")
    )
    return scene, geometry


data = np.load(here / "BakeMesh.npz")
v, tri, uv, norm, mid, names = [
    data[k] for k in ("vertices", "triangles", "uv", "normals", "material", "names")
]
lo, lo_geom = engine(v, tri)
die = np.load(here / "Die.npz")
hi, hi_geom = engine(die["vertices"], die["triangles"])
face = np.full((size, size), -1, "i")
bar = np.zeros((size, size, 2), "f")
with tempfile.TemporaryDirectory() as tmp:
    lib = Path(tmp) / "raster.so"
    subprocess.run(
        ["c++", "-O3", "-shared", "-fPIC", str(here / "raster.cpp"), "-o", str(lib)], check=True
    )
    method = ctypes.CDLL(str(lib)).raster
    method.restype = ctypes.c_long
    overlaps = method(size, len(tri), *[ctypes.c_void_p(a.ctypes.data) for a in (uv, face, bar)])
taken = face >= 0
ys, xs = np.nonzero(taken)
p = v[tri]
g1 = p[:, 1] - p[:, 0]
g2 = p[:, 2] - p[:, 0]
ng = unit(np.cross(g1, g2))
d1 = uv[:, 1] - uv[:, 0]
d2 = uv[:, 2] - uv[:, 0]
det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]
t = unit((g1 * d2[:, 1, None] - g2 * d1[:, 1, None]) * np.sign(det)[:, None])
# Signed bending from neighbouring facet normals on shared edges, with constant fields on broad planar faces.
edges = np.sort(tri[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), axis=1)
unique, idx, inv, cnt = np.unique(
    edges, axis=0, return_index=True, return_inverse=True, return_counts=True
)
first = idx // 3
last = np.zeros(len(unique), dtype="i")
np.maximum.at(last, inv, np.repeat(np.arange(len(tri)), 3))
delta = ng[first] - ng[last]
ca = np.linalg.norm(delta, axis=1)
convex = np.sign(np.sum((p[first].mean(1) - p[last].mean(1)) * delta, axis=1))
bend = np.zeros(len(v), "f")
for end in unique.T:
    np.maximum.at(bend, end, np.clip(ca * convex, 0, 1))
# Limit wear to physically close convex edges rather than filling entire large polygons by interpolation.
edge_ids = np.where((ca > 0.12) & (convex > 0) & (cnt == 2))[0]
segments = v[unique[edge_ids]]
samples = []
for a, b in segments:
    f = np.linspace(0, 1, max(2, int(np.ceil(np.linalg.norm(b - a) / 0.003)) + 1), dtype="f")
    samples.append(a + (b - a) * f[:, None])
edge_tree = cKDTree(np.vstack(samples))
# Entries are sRGB reflectance swatches, perceptual roughness, metallic and scan normal gain.
finishes = {
    "Porcelain": ((168, 165, 146), 0.37, 0.01, 0.15),
    "ServiceLid": ((151, 155, 145), 0.32, 0.01, 0.11),
    "Steel": ((105, 113, 114), 0.40, 0.89, 0.26),
    "Chrome": ((188, 196, 195), 0.21, 0.97, 0.085),
    "Fitting": ((148, 147, 137), 0.29, 0.94, 0.14),
    "Graphite": ((57, 65, 68), 0.43, 0.72, 0.20),
    "Rubber": ((36, 39, 38), 0.72, 0, 0.26),
    "Gasket": ((29, 32, 33), 0.64, 0, 0.18),
    "JointDark": ((43, 45, 45), 0.58, 0.56, 0.17),
    "Amber": ((244, 111, 13), 0.32, 0.05, 0.08),
    "Coolant": ((246, 104, 3), 0.26, 0, 0.06),
    "Sleeve": ((176, 92, 18), 0.24, 0.04, 0.06),
}
colors = np.array([finishes[n][0] for n in names], "f")
constants = np.array([finishes[n][1:] for n in names], "f")
images = {}
for kind in ("Color", "Rough", "Normal"):
    im = np.array(Image.open(scan / ("T_Q_Iron" + kind + ".jpg")).convert("RGB"))
    images[kind] = im


def sample(img, st):
    iy = (st[:, 1] * img.shape[0]).astype("i") % img.shape[0]
    ix = (st[:, 0] * img.shape[1]).astype("i") % img.shape[1]
    return img[iy, ix].astype("f") / 255


def rgb(v):
    return np.uint8(np.clip(v, 0, 1) * 255 + 0.5)


maps = {n: np.zeros((size, size, 3), np.uint8) for n in ("Color", "ORM", "Normal", "CurvatureWear")}
die_norm = unit(
    np.cross(
        *(
            die["vertices"][die["triangles"]][:, i] - die["vertices"][die["triangles"]][:, 0]
            for i in (1, 2)
        )
    )
)


# Two small silkscreen markings are located in local metres, independently of the UV layout.
def stencil(text):
    img = Image.new("L", (536, 96))
    draw = ImageDraw.Draw(img)
    face = ImageFont.truetype("/usr/share/fonts/truetype/ibm-plex/IBMPlexMono-Medium.ttf", 56)
    draw.text((12, 3), text, font=face, fill=255)
    draw.line((15, 80, 485, 80), fill=190, width=4)
    for i in range(13):
        draw.rectangle((15 + i * 13, 84, 19 + i * 13, 90), fill=180)
    return np.asarray(img)


stamps = [
    (stencil("EX-47E / S.R"), "Porcelain", -0.080, 0.065, -0.100, -0.073, 0.205),
    (stencil("RETURN  07"), "ServiceLid", -0.038, 0.063, -0.237, -0.219, 0.225),
]
covered = 0
for start in range(0, len(xs), 100000):
    ix = xs[start : start + 100000]
    iy = ys[start : start + 100000]
    f = face[iy, ix]
    b = bar[iy, ix]
    w = np.column_stack([1 - b.sum(1), b])
    pt = np.einsum("ij,ijk->ik", w, p[f])
    n = unit(np.einsum("ij,ijk->ik", w, norm[f]))
    tangent = unit(t[f] - n * np.sum(t[f] * n, axis=1, keepdims=True))
    bt = unit(np.cross(n, tangent)) * np.sign(det[f])[:, None]
    mat = mid[f]
    # Dominant-plane scan sampling is in metres and independent of island scale.
    axis = np.argmax(np.abs(n), axis=1)
    st = np.column_stack(
        (np.where(axis == 0, pt[:, 1], pt[:, 0]), np.where(axis == 2, pt[:, 1], pt[:, 2]))
    )
    rough = sample(images["Rough"], st / 0.37)[:, 0]
    broad = sample(images["Color"], st / 0.79 + 0.17).mean(1)
    fine = sample(images["Normal"], st / 0.19)
    # Fixed cosine-weighted hemisphere around each surface normal. Distances attenuate up to 8 cm.
    u = unit(np.cross(n, np.where(abs(n[:, 2:3]) > 0.88, [1, 0, 0], [0, 0, 1])).astype("f"))
    vv = unit(np.cross(n, u))
    origin = (pt + ng[f] * 0.00024).astype("f")
    occ = np.zeros(len(f), "f")
    for j in range(24):
        phi = j * 2.39996323
        radius = np.sqrt((j + 0.5) / 24)
        ray = (n * np.sqrt(1 - radius**2) + radius * (u * np.cos(phi) + vv * np.sin(phi))).astype(
            "f"
        )
        dist = lo.run(origin, ray, query="DISTANCE", dists=np.full(len(f), 0.08, "f"))
        occ += np.maximum(0, 1 - dist / 0.08)
    ao = np.clip(1 - occ / 24, 0, 1)
    # Geometry-distance wear mostly remains where tools, edges or neighbouring parts could touch.
    ed = edge_tree.query(pt, k=1, distance_upper_bound=0.009, workers=4)[0]
    ridge = np.exp(-np.minimum(ed, 0.05) / 0.0032)
    paint = (mat == list(names).index("Porcelain")) | (mat == list(names).index("ServiceLid"))
    field = np.clip((rough - 0.43) * 3.0 + 0.33, 0, 1)
    # High curvature is a candidate, not a continuous stripe of exposed steel.
    chip = (
        np.clip((ridge - 0.37) * 2.4, 0, 1)
        * np.clip((rough - 0.54) * 4.6, 0, 1)
        * np.clip((broad - 0.21) * 3.8, 0, 1)
        * paint
    )
    chip[mat == list(names).index("ServiceLid")] *= 0.48
    lip = np.clip((0.7 - ao) * 1.65, 0, 0.52)
    dirt = lip * (0.55 + rough * 0.40)
    base = colors[mat] / 255 * (0.95 + 0.13 * (broad - 0.3))[:, None]
    base = base * (1 - chip[:, None]) + np.array([0.39, 0.41, 0.41]) * chip[:, None]
    base *= 1 - 0.35 * dirt[:, None]
    # Long, interrupted tool marks on exposed edges only. Read under grazing light.
    scratch = (
        np.maximum(0, 1 - abs(np.sin(st[:, 0] * 1084 + st[:, 1] * 127)) / 0.07)
        * np.clip((broad - 0.19) * 2, 0, 0.8)
        * ridge
    )
    metalmask = (constants[mat, 1] > 0.5) | paint
    scratch *= metalmask
    base += scratch[:, None] * 0.035
    ink = np.zeros(len(f), "f")
    for stamp, finish, x0, x1, z0, z1, ymin in stamps:
        a, bcoord = (x1 - pt[:, 0]) / (x1 - x0), (z1 - pt[:, 2]) / (z1 - z0)
        inside = (
            (a >= 0)
            & (a < 1)
            & (bcoord >= 0)
            & (bcoord < 1)
            & (pt[:, 1] > ymin)
            & (n[:, 1] > 0.65)
            & (mat == list(names).index(finish))
        )
        if inside.any():
            ink[inside] = (
                stamp[
                    (bcoord[inside] * stamp.shape[0]).astype(int),
                    (a[inside] * stamp.shape[1]).astype(int),
                ]
                / 255.0
            )
    ink *= np.clip(0.86 + (0.36 - rough) * 0.85, 0.57, 0.96)
    base = base * (1 - ink[:, None]) + np.array([0.23, 0.25, 0.24]) * ink[:, None]
    rr = np.clip(
        constants[mat, 0]
        + (rough - 0.50) * 0.26
        + (broad - 0.30) * 0.09
        + dirt * 0.27
        - chip * 0.10
        - scratch * 0.10,
        0.12,
        0.88,
    )
    metal = constants[mat, 1] * (1 - chip) + 0.93 * chip
    tx = np.zeros((len(f), 2), "f")
    # Sample fine relief from the existing DirectX normal map. Project the material-space slopes
    # onto the atlas tangent frame so mirrored islands don't reverse the relief.
    sdir = np.where((axis == 0)[:, None], [0, 1, 0], [1, 0, 0])
    vdir = np.where((axis == 2)[:, None], [0, 1, 0], [0, 0, 1])
    slopes = (fine[:, :2] * 2 - 1) * constants[mat, 2, None]
    micro = sdir * slopes[:, 0, None] + vdir * slopes[:, 1, None]
    n_hi = n.copy()
    lid = mat == list(names).index("ServiceLid")
    valid = lid & (n[:, 1] > 0.55)
    if valid.any():
        result = hi.run(
            (pt[valid] + n[valid] * 0.009).astype("f"), (-n[valid]).astype("f"), output=1
        )
        hit = (result["primID"] >= 0) & (result["tfar"] < 0.014)
        indices = np.where(valid)[0][hit]
        hn = die_norm[result["primID"][hit]]
        hn *= np.sign((hn * n[indices]).sum(1))[:, None]
        n_hi[indices] = hn
        covered += len(indices)
    bump = unit(n_hi + micro)
    tx[:, 0] = np.sum(bump * tangent, axis=1)
    tx[:, 1] = -np.sum(bump * bt, axis=1)
    maps["Normal"][iy, ix] = rgb(
        np.column_stack((tx, np.maximum(0.05, (bump * n).sum(1)))) * 0.5 + 0.5
    )
    maps["Color"][iy, ix] = rgb(base)
    maps["ORM"][iy, ix] = rgb(np.column_stack((ao, rr, metal)))
    maps["CurvatureWear"][iy, ix] = rgb(np.column_stack((ridge, chip, dirt)))
print("Shader bake finished; stamped pixels", covered, flush=True)
# Nearest-island colour dilation avoids black fringes in mipmaps, while all occupied pixels stay original.
dist, indices = cv2.distanceTransformWithLabels(
    (~taken).astype("uint8"), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL
)
for name, atlas in maps.items():
    lookup = np.zeros((indices.max() + 1, 3), "uint8")
    lookup[indices[taken]] = atlas[taken]
    Image.fromarray(lookup[indices]).save(textures / ("T_Shin_" + name + ".png"), compress_level=5)
density = np.sqrt(abs(det) * size**2 / np.maximum(np.linalg.norm(np.cross(g1, g2), axis=1), 1e-12))
visible_density = density[(mid == list(names).index("ServiceLid")) & (density > 0)]
info = dict(
    atlas=size,
    covered_pixels=len(xs),
    coverage=round(len(xs) / size**2, 4),
    overlap_pixels=int(overlaps),
    high_to_low_projected_lid_pixels=covered,
    median_lid_pixels_per_metre=round(float(np.median(visible_density))),
    ao_rays=24,
    ao_radius_m=0.08,
)
(out / "Bake.json").write_text(json.dumps(info, indent=2))
print(info)
