"""Undercurrent. Camera-matched depth and path traced scene-linear frames."""

import ctypes
import re
import shutil
import subprocess
import sys
from math import cos, radians, sin
from pathlib import Path

import cv2
import numpy as np
import OpenEXR
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = next(d for d in HERE.parents if (d / "UnrealProjects/AetherMecha").is_dir())
RAW = ROOT / "UnrealProjects/AetherMecha/Saved/MovieRenders/Undercurrent"
OUT = ROOT / "AetherMecha/Renders/RefluxCity/NightTransit/UpperLine/Undercurrent"
SRC = OUT / "Linear"
F = lambda x: np.asarray(x, dtype="f")
Y = F([0.2126, 0.7152, 0.0722])
cv2.setNumThreads(6)


def read(view):
    path = RAW / view / "000408.exr"
    zpath = RAW / (view + "Z") / "000408.exr"
    hero = "Proof" not in view
    archive = SRC / (view + ".exr")
    if not path.exists() or not zpath.exists():
        assert hero
        path = archive
        zpath = SRC / (view + "_Z.exr")
    with OpenEXR.File(str(path)) as e:
        meta = dict(e.header())
        c = e.channels()["RGBA"].pixels
        assert np.isfinite(c).all()
        col = F(c[:, :, :3]).copy()
        assert meta["unreal/sequenceFrameNumber"] == "000408"
        samples = [
            int(meta["unreal/aa/" + s + "SampleCount"]) for s in ("spatial", "temporal")
        ]
        assert samples == ([4, 32] if hero else [2, 10])
    with OpenEXR.File(str(zpath)) as e:
        ch = e.channels()
        z = F(
            ch["Z"].pixels
            if "Z" in ch
            else ch["FinalImageMovieRenderQueue_WorldDepth"].pixels[..., 0]
        ).copy()
        if "Z" not in ch:
            for k, v in meta.items():
                if k.startswith(
                    (
                        "unreal/camera/curPos/",
                        "unreal/camera/curRot/",
                        "unreal/sequenceFrameNumber",
                    )
                ):
                    assert v == e.header()[k], (k, v, e.header()[k])
        assert z.shape == col.shape[:2] and np.isfinite(z).all()
    if hero:
        assert z.shape == ((3000, 2400) if view == "Portrait" else (2160, 3840))
        if path != archive:
            for key in (view, view + "Z"):
                log = (RAW / (key + ".log")).read_text()
                assert "Failed to compile Material for platform" not in log
                print(
                    key,
                    re.search(r"Movie Pipeline completed. Duration: (\S+)", log)[1],
                    max(
                        float(i)
                        for i in re.findall(
                            r"Total Allocated .*?Peak (\d+\.\d+) MB", log
                        )
                    ),
                )
                assert (RAW / key / "000408.exr").stat().st_mtime >= (
                    RAW / (key + ".started")
                ).stat().st_mtime
            SRC.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(path, archive)
            OpenEXR.File({"units": "cm", "frame": 408}, {"Z": z}).write(
                str(SRC / (view + "_Z.exr"))
            )
    val = lambda k: float(meta["unreal/camera/" + k])
    pos = F([val("curPos/" + s) / 100 for s in "xyz"])
    p, a = map(radians, [val("curRot/pitch"), val("curRot/yaw")])
    scale = 36 / val("PathTracer/focalLength")
    f = F([cos(p) * cos(a), cos(p) * sin(a), sin(p)])
    r = F([-sin(a), cos(a), 0])
    cam = np.concatenate((pos, f, r * scale, np.cross(f, r) * scale))
    print(view, z.shape, cam[:3], round(36 / scale, 2), samples, flush=True)
    return col, z, cam


def volume(z, cam):
    h, w = z.shape
    so = RAW / "mist.so"
    src = HERE / "volume.cpp"
    if not so.exists() or so.stat().st_mtime_ns < src.stat().st_mtime_ns:
        RAW.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                "g++",
                "-std=c++17",
                "-O3",
                "-ffast-math",
                "-fopenmp",
                "-march=native",
                "-fPIC",
                "-shared",
                str(src),
                "-o",
                str(so),
            ],
            check=True,
        )
    f = ctypes.CDLL(str(so)).vapor
    arr = np.ctypeslib.ndpointer(dtype=np.float32, flags="C_CONTIGUOUS")
    f.argtypes = [ctypes.c_int, ctypes.c_int, arr, arr, arr]
    f.restype = None
    out = np.empty((h, w, 4), "f")
    f(w, h, cam, z, out)
    return out


def glow(x, radius):
    h, w = x.shape[:2]
    k = max(1, int(radius / 3))
    if k == 1:
        return cv2.GaussianBlur(x, (0, 0), radius)
    a = cv2.resize(x, (w // k, h // k), interpolation=cv2.INTER_AREA)
    return cv2.resize(
        cv2.GaussianBlur(a, (0, 0), radius / k), (w, h), interpolation=cv2.INTER_LINEAR
    )


def finish(col, z, cam):
    h, w = z.shape
    area = (w * h / 2304000) ** 0.5
    # Match the single-sample depth matte to subpixel coverage along the cables.
    # Filter only the atmosphere. Retain the traced surface radiance at full resolution.
    v = cv2.GaussianBlur(volume(z, cam), (5, 5), 0.63)
    tr = v[:, :, 3:]
    air = v[:, :, :3]
    x = np.maximum(col, 0)
    # Falloff below the passenger level. Preserve self-lit signals.
    L = (x @ Y)[..., None]
    deep = cv2.GaussianBlur(np.clip((z - 7100) / 4800, 0, 1), (5, 5), 0.63)[..., None]
    x *= tr * (0.85 - 0.31 * deep + 0.10 * L / (L + 0.12))
    x += air
    # Weighted lens spread and asymmetric emulsion return in linear space.
    l = (x @ Y)[..., None]
    bright = x * np.maximum(0, 1 - 0.15 / (l + 0.001))
    inner = glow(bright, 3.7 * area)
    middle = glow(bright, 14 * area)
    outer = glow(bright, 52 * area)
    x += 0.095 * (inner - bright) + 0.070 * (middle - bright) + 0.037 * (outer - bright)
    x += 0.016 * middle * F([1, 0.31, 0.09])
    l = x @ Y
    log = np.log2(l + 0.016)
    x *= np.exp2(0.123 * np.clip(log - glow(log, 23 * area), -1.32, 1.4))[..., None]
    x *= (
        F([0.92, 0.94, 1.0])
        + F([0.145, 0.07, -0.024]) * (1 - np.exp(-l / 0.28))[..., None]
    )
    s = (0.052 + 0.068 * l / (l + 0.9))[..., None]
    x = x * (1 - s) + (x @ Y)[:, :, None] * s
    x /= 1 + 0.44 * np.maximum(0, l - 0.65)[..., None] ** 0.72
    v = np.maximum(0, x * 0.81)
    v = (v / 0.18) ** 1.07 * 0.18
    t = v * (2.31 * v + 0.024) / (v * (2.36 * v + 0.55) + 0.145)
    y = np.where(t < 0.0031308, 12.92 * t, 1.055 * t ** (1 / 2.4) - 0.055)
    grain = np.random.default_rng(10408).standard_normal((h, w), dtype="f")
    mid = y @ Y
    y += (grain * 0.0041 * np.sqrt(4 * mid * (1 - mid)))[..., None]
    assert np.isfinite(y).all()
    return np.clip(y * 255 + 0.5, 0, 255).astype("uint8")


if __name__ == "__main__":
    for view in sys.argv[1:]:
        img = finish(*read(view))
        dest = (RAW if "Proof" in view else OUT) / (view + ".png")
        Image.fromarray(img).save(dest, compress_level=4)
