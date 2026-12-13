"""Use camera depth to integrate the vent into scene-linear light. Apply one scene-to-display transform."""

import json
from pathlib import Path
import shutil
import sys
import time
import cv2
import numpy as np
import OpenEXR
from scipy.special import erf
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent / "EX47E_LoadTransfer"))
from finish import read, film, display, rgb8, encoder

out = root.parents[1] / "Renders/Research" / root.name
raw = root.parents[2] / "UnrealProjects/AetherMecha/Saved/MovieRenders" / root.name
K = json.loads((root / "Grade.json").read_text())
Y = np.float32([0.2126, 0.7152, 0.0722])
F = np.float32
cv2.setNumThreads(4)


def camera(i):
    # Original physical move, centered on the shutter.
    t = i / 131
    s = t * t * (3 - 2 * t)
    p = F([265, -253, 27]) + s * F([41, -29, 4])
    target = F([55, 6, 63]) + s * F([45, -72, -4])
    f = target - p
    f /= np.linalg.norm(f)
    r = np.cross(F([0, 0, 1]), f)
    r /= np.linalg.norm(r)
    return p, f, r, np.cross(f, r)


def read_depth(path):
    with OpenEXR.File(str(path)) as ex:
        c = ex.channels()
        plane = (
            c["FinalImageMovieRenderQueue_WorldDepth"].pixels[:, :, 0]
            if "Z" not in c
            else c["Z"].pixels
        )
        return np.clip(np.nan_to_num(plane.astype("f"), nan=0, posinf=4000), 0, 4000)


def mist(depth, i):
    # Integral of finite Gaussian density along the visible part of each camera ray.
    h, w = depth.shape
    p, forward, right, up = camera(i)
    y = (0.5 - (np.arange(h, dtype="f")[:, None] + 0.5) / h) * (20.25 / 32)
    x = ((np.arange(w, dtype="f")[None, :] + 0.5) / w - 0.5) * (36 / 32)
    rays = [forward[k] + right[k] * x + up[k] * y for k in range(3)]
    optical = np.zeros_like(depth)
    vent = F(K["mist_source_cm"])
    sec = i / 24.0
    for j, (shift, radii, strength) in enumerate(
        [
            ((0, 0, 0), (16, 13, 12), 1.0),
            ((-4, -14, 18), (27, 22, 21), 0.84),
            ((-18, -30, 45), (45, 35, 32), 0.62),
            ((-40, -48, 75), (58, 46, 41), 0.39),
        ]
    ):
        drift = F(
            [
                np.sin(sec * 0.69 + j * 0.53) * 2.2,
                np.cos(sec * 0.51 + j * 0.42) * 1.65,
                np.sin(sec * 0.63 + j) * 1.9,
            ]
        )
        d = (p - (vent + shift + drift)) / radii
        q = [rays[k] / radii[k] for k in range(3)]
        a = q[0] ** 2 + q[1] ** 2 + q[2] ** 2
        b = d[0] * q[0] + d[1] * q[1] + d[2] * q[2]
        near = -b / a
        dist2 = np.maximum(0, np.dot(d, d) - b * b / a)
        scale = np.sqrt(a * 0.5)
        length = (
            np.sqrt(np.pi / (2 * a))
            * np.exp(-0.5 * dist2)
            * (erf((depth - near) * scale) - erf(-near * scale))
        )
        optical += np.maximum(0, length) * strength * K["mist_extinction_per_cm"]
    return 1 - np.exp(-optical)


def suspended_dust(depth, i):
    # Deterministic drifting centres in a vent-sized volume, projected and clipped by camera Z.
    h, w = depth.shape
    p, f, r, up = camera(i)
    t = i / 24.0
    rng = np.random.default_rng(471000)
    pts = rng.uniform([-34, 354, 96], [73, 415, 179], (48, 3))
    phase = rng.uniform(0, 6.28, len(pts))
    pts[:, 0] += 2.1 * np.sin(0.58 * t + phase)
    pts[:, 1] -= 0.82 * t
    pts[:, 2] += 1.45 * t + 0.75 * np.sin(0.72 * t + phase)
    view = pts - p
    z = view @ f
    px = (0.5 + (view @ r) / z * 32 / 36) * w - 0.5
    py = (0.5 - (view @ up) / z * 32 / 20.25) * h - 0.5
    # Defocused specks stay faint even at their maximum. No global grain substitutes for particles.
    plate = np.zeros_like(depth)
    sigma = w / 1920 * 0.90
    flux = rng.uniform(0.003, 0.028, len(pts)) * (0.65 + 0.35 * np.sin(phase + 0.5 * t))
    for x, y, d, energy in zip(px, py, z, flux):
        ix, iy = int(np.floor(x)), int(np.floor(y))
        if not (3 <= ix < w - 4 and 3 <= iy < h - 4):
            continue
        yy, xx = np.mgrid[iy - 3 : iy + 4, ix - 3 : ix + 4]
        visible = np.clip((depth[yy, xx] - d) / 3, 0, 1)
        plate[iy - 3 : iy + 4, ix - 3 : ix + 4] += (
            visible * energy * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * sigma * sigma))
        )
    return plate


def small_glow(v, rad, w, h):
    return cv2.resize(
        cv2.GaussianBlur(v, (0, 0), max(0.55, rad * w / 1920 / 4)),
        (w, h),
        interpolation=cv2.INTER_LINEAR,
    )


def finish_image(im, depth, i):
    h, w = depth.shape
    assert im.shape == (h, w, 3)
    air = mist(depth, i)[:, :, None]
    x = (
        im * (1 - air)
        + F(K["mist_radiance"]) * air
        + suspended_dust(depth, i)[:, :, None] * F([0.74, 0.91, 1])
    )
    l = x @ Y
    # Lens spread redistributes concentrated light before either the printer lights or the tone curve.
    bright = x * np.maximum(0, 1 - K["lens_threshold"] / np.maximum(l, 1e-5))[:, :, None]
    thumb = cv2.resize(bright, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    near = small_glow(thumb, 5, w, h)
    outer = small_glow(thumb, 23, w, h)
    x += K["near_diffusion"] * (near - bright) + K["outer_diffusion"] * (outer - bright)
    x += K["red_halation"] * outer * F([1, 0.37, 0.12])
    l = x @ Y
    coarse = cv2.resize(np.log2(l + 0.018), (w // 6, h // 6), interpolation=cv2.INTER_AREA)
    surround = cv2.resize(cv2.GaussianBlur(coarse, (0, 0), max(1, 18 * w / 1920 / 6)), (w, h))
    x *= np.exp2(np.clip(np.log2(l + 0.018) - surround, -1.5, 1.5) * K["local_contrast"])[:, :, None]
    t = (1 - np.exp(-l / 0.19))[:, :, None]
    x *= F(K["printer_lights_shadows"]) * (1 - t) + F(K["printer_lights_highlights"]) * t
    # Desaturate gently into the shoulder and retain the white enamel. Single display transform.
    s = (0.19 * l / (l + 0.75))[:, :, None]
    x = (1 - s) * x + s * (x @ Y)[:, :, None]
    # A custom print response rolls intense sources into a long, smooth shoulder.
    v = np.maximum(0, x * K["film_exposure"])
    v = np.power(v / 0.18, 1.045) * 0.18
    linear_display = v * (2.31 * v + 0.025) / (v * (2.36 * v + 0.55) + 0.145)
    y = display(np.clip(linear_display, 0, 1))
    grain = np.random.default_rng(990001 + i).standard_normal((h, w), dtype="f")
    mid = np.clip(y @ Y, 0, 1)
    return rgb8(y + (grain * K["grain_display_amplitude"] * np.sqrt(4 * mid * (1 - mid)))[:, :, None])


def still(archive=False):
    frames = out / "Frames"
    frames.mkdir(exist_ok=True)
    a = out.parent / "EX47E_LoadTransfer/Frames/094_Heel_finished.png"
    b = frames / "094_ServiceLight_linear.exr"
    depth_path = frames / "094_depth_cm.exr"
    if not archive:
        shutil.copyfile(next((raw / "Still").glob("*.exr")), b)
        z = read_depth(next((raw / "DepthStill").glob("*.exr")))
        OpenEXR.File({"compression": OpenEXR.ZIP_COMPRESSION}, {"Z": z.astype("f2")}).write(
            str(depth_path)
        )
    z = read_depth(depth_path)
    im, meta = read(b)
    assert (
        meta["unreal/aa/spatialSampleCount"] == "32"
        and abs(float(meta["unreal/camera/PathTracer/fstop"]) - 5.6) < 0.001
    ), meta
    base = rgb8(display(film(im)))
    g = finish_image(im, z, 94)
    shutil.copyfile(a, frames / "094_A_previous.png")
    Image.fromarray(base).save(frames / "094_B_relight.png")
    Image.fromarray(g).save(frames / "094_C_composite.png")
    labels = ["A  ·  Existing finish", "B  ·  Service bay relight", "C  ·  Photographic composite"]
    sheet = Image.new("RGB", (2160, 454), "#111819")
    font = ImageFont.truetype("/usr/share/fonts/truetype/ibm-plex/IBMPlexSans-Medium.ttf", 22)
    for j, p in enumerate([a, frames / "094_B_relight.png", frames / "094_C_composite.png"]):
        sheet.paste(Image.open(p).resize((720, 405), Image.Resampling.LANCZOS), (720 * j, 49))
        ImageDraw.Draw(sheet).text((720 * j + 15, 10), labels[j], font=font, fill="#dddcd5")
    sheet.save(out / "Comparison_094.jpg", quality=95)
    print(
        "Depth cm",
        np.quantile(z, [0, 0.25, 0.50, 0.9, 1]),
        "B/C RGB delta",
        np.abs(base.astype("f") - g).mean(),
    )


def motion(archive=False):
    start = time.monotonic()
    linear = out / "LinearPreview"
    depthdir = out / "DepthPreview"
    for d in (linear, depthdir):
        d.mkdir(exist_ok=True)
    files = sorted((linear if archive else raw / "Motion").glob("*.exr"))
    ds = sorted((depthdir if archive else raw / "DepthMotion").glob("*.exr"))
    assert len(files) == len(ds) == 132
    proc = encoder(out / "EX47E_PhotographicBay.mp4", 1280, 720)
    ungraded = encoder(out / "EX47E_ServiceLight_Ungraded.mp4", 1280, 720)
    for i, (b, d) in enumerate(zip(files, ds)):
        assert int(b.stem) == int(d.stem) == i
        dst = linear / b.name
        if not archive:
            shutil.copyfile(b, dst)
            z = read_depth(d)
            OpenEXR.File({"compression": OpenEXR.ZIP_COMPRESSION}, {"Z": z.astype("f2")}).write(
                str(depthdir / d.name)
            )
        im, meta = read(dst)
        z = read_depth(depthdir / d.name)
        proc.stdin.write(finish_image(im, z, i).tobytes())
        ungraded.stdin.write(rgb8(display(film(im))).tobytes())
    for enc in [proc, ungraded]:
        enc.stdin.close()
        assert enc.wait() == 0
    print("Motion finishing seconds", round(time.monotonic() - start, 1))


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pass_name", choices=["Still", "Motion"])
    parser.add_argument(
        "--archive", action="store_true", help="Regrade from archived EXRs without rendering."
    )
    args = parser.parse_args()
    (still if args.pass_name == "Still" else motion)(args.archive)
