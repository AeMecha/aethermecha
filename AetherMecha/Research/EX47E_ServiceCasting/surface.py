"""Author the service history in part coordinates and repack it into the existing 4K UVs."""

import ctypes, json, subprocess, tempfile
from pathlib import Path
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parent
old = root.parent / "EX47E_Shin"
out = root.parents[1] / "Renders/Research/EX47E_ServiceCasting"
tex = root / "Textures"
data = np.load(old / "BakeMesh.npz")
verts, tri, uv, norm, mid, names = [
    data[k] for k in ("vertices", "triangles", "uv", "normals", "material", "names")
]
swatches = {
    "Porcelain": (168, 165, 146),
    "ServiceLid": (151, 155, 145),
    "Steel": (105, 113, 114),
    "Fitting": (148, 147, 137),
    "Chrome": (188, 196, 195),
    "Graphite": (57, 65, 68),
    "Gasket": (29, 32, 33),
    "Rubber": (36, 39, 38),
    "JointDark": (43, 45, 45),
    "Amber": (244, 111, 13),
    "Sleeve": (176, 92, 18),
    "Coolant": (246, 104, 3),
}
roughness = {
    "Porcelain": 0.37,
    "ServiceLid": 0.32,
    "Steel": 0.4,
    "Fitting": 0.29,
    "Chrome": 0.21,
    "Graphite": 0.43,
    "Gasket": 0.64,
    "Rubber": 0.72,
    "JointDark": 0.58,
}
colors = np.array([swatches[n] for n in names], np.float32)
r0 = np.array([roughness.get(n, 0.3) for n in names])
size = 4096
face = np.full((size, size), -1, "i")
bar = np.zeros((size, size, 2), "f")
with tempfile.TemporaryDirectory() as tmp:
    lib = Path(tmp) / "raster.so"
    subprocess.run(
        ["c++", "-O3", "-shared", "-fPIC", str(old / "raster.cpp"), "-o", str(lib)], check=True
    )
    raster = ctypes.CDLL(str(lib)).raster
    raster.restype = ctypes.c_long
    raster(size, len(tri), *[ctypes.c_void_p(a.ctypes.data) for a in (uv, face, bar)])
taken = face >= 0
ty, tx = np.nonzero(taken)
geo = verts[tri]


def unit(x):
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-8)


uvd = uv[:, 1:] - uv[:, :1]
det = uvd[:, 0, 0] * uvd[:, 1, 1] - uvd[:, 0, 1] * uvd[:, 1, 0]
tan = unit(
    ((geo[:, 1] - geo[:, 0]) * uvd[:, 1, 1, None] - (geo[:, 2] - geo[:, 0]) * uvd[:, 0, 1, None])
    * np.sign(det[:, None])
)


def stencil(s):
    im = Image.new("L", (536, 96))
    d = ImageDraw.Draw(im)
    d.text(
        (12, 3),
        s,
        font=ImageFont.truetype("/usr/share/fonts/truetype/ibm-plex/IBMPlexMono-Medium.ttf", 56),
        fill=255,
    )
    d.line((15, 80, 480, 80), fill=160, width=4)
    return np.array(im)


lid_stamp = stencil("RETURN  07")
cover_stamp = stencil("EX-47E / S.R")


def ink_mask(x, z, x0, x1, z0, z1, img):
    a = (x1 - x) / (x1 - x0)
    b = (z1 - z) / (z1 - z0)
    ok = (a >= 0) & (a < 1) & (b >= 0) & (b < 1)
    return (
        img[np.clip((b * 96).astype(int), 0, 95), np.clip((a * 536).astype(int), 0, 535)] / 255 * ok
    )


def scuff(x, z, cx, cz, r, start, end, width):
    dx, dz = x - cx, z - cz
    a = np.arctan2(dz, dx)
    return (
        np.exp(-(((np.hypot(dx, dz) - r) / width) ** 2))
        * np.clip((a - start) * 15, 0, 1)
        * np.clip((end - a) * 15, 0, 1)
    )


def line(x, z, a, b, width):
    vx, vz = b[0] - a[0], b[1] - a[1]
    t = np.clip(((x - a[0]) * vx + (z - a[1]) * vz) / (vx * vx + vz * vz), 0, 1)
    return np.exp(-((x - a[0] - t * vx) ** 2 + (z - a[1] - t * vz) ** 2) / width**2) * np.sqrt(
        np.maximum(0, np.sin(np.pi * t))
    )


def write8(x):
    return np.uint8(np.clip(x, 0, 255) + 0.5)


def make_cap():
    # Cover has its own planar UV in metres. Only the stamped face uses it.
    pix = (np.arange(2048) + 0.5) / 2048
    x, z = np.meshgrid(pix * 0.46 - 0.23, 0.048 - pix * 0.24)
    ink = ink_mask(x, z, -0.067, 0.079, -0.101, -0.074, cover_stamp)
    cut = scuff(x, z, 0.125, -0.057, 0.025, -2.55, -1.05, 0.00051) + scuff(
        x, z, -0.125, -0.057, 0.023, 0.2, 0.78, 0.00035
    )
    cut = np.clip(cut, 0, 1) * (
        0.50 + 0.17 * np.sin(x * 820 + z * 506) + 0.23 * np.cos(x * 391 - z * 244)
    )
    # Tiny displacement in a local height field: a cast-in tool number, pressed shoulder around the
    # seats and two shallow cooling/draw depressions. Build real slope in metres before encoding.
    height = np.zeros_like(x)
    for cx, cz, sx, sz, h in [
        (-0.032, -0.092, 0.078, 0.066, 0.00072),
        (0.123, -0.059, 0.031, 0.027, -0.00041),
        (-0.123, -0.057, 0.033, 0.029, -0.00047),
        (0.07, -0.115, 0.085, 0.025, -0.00037),
    ]:
        height += h * np.exp(-(((x - cx) / sx) ** 2) - ((z - cz) / sz) ** 2)
    glyph = Image.new("L", (2048, 2048))
    d = ImageDraw.Draw(glyph)
    fnt = ImageFont.truetype("/usr/share/fonts/truetype/ibm-plex/IBMPlexMono-Medium.ttf", 82)
    d.text((620, 462), "47 B", font=fnt, fill=230, stroke_width=1)
    relief = cv2.GaussianBlur(
        np.asarray(glyph.transpose(Image.Transpose.FLIP_LEFT_RIGHT)).astype("f") / 255, (0, 0), 4.5
    )
    height += relief * 0.00038
    dz, dx = np.gradient(height, 0.24 / 2048, 0.46 / 2048)
    n = unit(np.stack((-dx, -dz, np.ones_like(dx)), -1))
    Image.fromarray(write8((n + 1) * 127.5)).save(tex / "T_Cap_Normal.png")
    for k, img in {
        "Color": np.array([168, 165, 146])[None, None, :]
        * (1 - 0.66 * ink[:, :, None] - 0.15 * cut[:, :, None]),
        "CurvatureWear": np.stack((0 * cut, cut * 0.39, 0 * cut), -1) * 255,
        "ORM": np.stack(
            (1 + 0 * cut, 0.37 + 0.075 * np.exp(-(((z + 0.14) / 0.025) ** 2)) - 0.05 * cut, cut), -1
        )
        * 255,
    }.items():
        Image.fromarray(write8(img)).save(tex / ("T_Cap_" + k + ".png"))


make_cap()

maps = {k: np.zeros((size, size, 3), "uint8") for k in ("Color", "ORM", "Normal", "CurvatureWear")}
orm = np.asarray(Image.open(old / "Textures/T_Shin_ORM.png"))
normal = np.asarray(Image.open(old / "Textures/T_Shin_Normal.png"))
nc = 0
npaint = 0
for i in range(0, len(tx), 160000):
    ix = tx[i : i + 160000]
    iy = ty[i : i + 160000]
    f = face[iy, ix]
    ab = bar[iy, ix]
    w = np.column_stack([1 - ab.sum(1), ab])
    pt = np.einsum("ij,ijk->ik", w, geo[f])
    n = unit(np.einsum("ij,ijk->ik", w, norm[f]))
    x, y, z = pt.T
    mat = mid[f]
    paint = np.isin(mat, [list(names).index("ServiceLid"), list(names).index("Porcelain")])
    visible = paint & (n[:, 1] > 0.6) & (y > 0.15)
    wear = np.maximum(
        scuff(x, z, 0.1145, -0.32, 0.017, -2.6, -0.7, 0.00075),
        scuff(x, z, -0.116, -0.196, 0.016, 0.1, 1.15, 0.00048),
    )
    wear = np.maximum(wear, 0.85 * line(x, z, (-0.056, -0.332), (-0.031, -0.336), 0.0007)) * visible
    # Vertical return-oil streak follows gravity immediately below one service screw.
    trail = (
        np.exp(-(((x + 0.116 + 0.001 * np.sin(110 * z)) / 0.0027) ** 2))
        * np.exp(-np.maximum(0, -0.206 - z) / 0.025)
        * (z < -0.204)
        * (z > -0.282)
        * visible
    )
    ink = (
        ink_mask(x, z, -0.038, 0.063, -0.237, -0.219, lid_stamp)
        * visible
        * (mat == list(names).index("ServiceLid"))
    )
    paint_shadow = 0.022 * np.exp(-(((z + 0.321) / 0.034) ** 2)) * visible
    tint = colors[mat] * (1 - 0.66 * ink - 0.12 * wear - 0.16 * trail - paint_shadow)[:, None]
    # Clean flats have no edge detector. The old stamped service-lid relief stays in the normal.
    tangent = unit(tan[f] - n * np.sum(tan[f] * n, axis=1, keepdims=True))
    bt = unit(np.cross(n, tangent)) * np.sign(det[f, None])
    oldn = normal[iy, ix].astype("f") / 127.5 - 1
    coat = paint.astype(float)
    slope = np.zeros_like(n)
    for cx, cz, sx, sz, height in [
        (-0.059, -0.218, 0.09, 0.040, 0.00085),
        (0.094, -0.281, 0.065, 0.075, -0.0011),
        (-0.12, -0.32, 0.026, 0.023, -0.00045),
        (0.11, -0.194, 0.023, 0.020, -0.0004),
    ]:
        bell = height * np.exp(-(((x - cx) / sx) ** 2) - ((z - cz) / sz) ** 2) * coat
        slope[:, 0] += 2 * (x - cx) / sx**2 * bell
        slope[:, 2] += 2 * (z - cz) / sz**2 * bell
    oldn[:, 0] += np.sum(slope * tangent, axis=1)
    oldn[:, 1] -= np.sum(slope * bt, axis=1)
    maps["Normal"][iy, ix] = write8((unit(oldn) + 1) * 127.5)
    maps["Color"][iy, ix] = write8(tint)
    maps["CurvatureWear"][iy, ix] = write8(np.stack((0 * wear, 0.4 * wear, 0.42 * trail), -1) * 255)
    # Keep original AO as a distinct channel. Reflections are not stained with it.
    rough = (
        r0[mat] + 0.068 * np.exp(-(((z + 0.306) / 0.072) ** 2)) * coat - 0.14 * trail - 0.08 * wear
    )
    maps["ORM"][iy, ix] = write8(np.stack((orm[iy, ix, 0], rough * 255, orm[iy, ix, 2]), -1))
    nc += np.count_nonzero(wear > 0.15)
    npaint += np.count_nonzero(paint)
_, labels = cv2.distanceTransformWithLabels(
    (~taken).astype("uint8"), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL
)
for kind, arr in maps.items():
    lookup = np.zeros((labels.max() + 1, 3), "uint8")
    lookup[labels[taken]] = arr[taken]
    Image.fromarray(lookup[labels]).save(tex / f"T_Served_{kind}.png", compress_level=4)
(out / "Surface.json").write_text(
    json.dumps(
        dict(
            atlas=size,
            paint_texels=int(npaint),
            contact_mark_texels=int(nc),
            percent_of_paint_texels=100 * nc / npaint,
        ),
        indent=2,
    )
)
