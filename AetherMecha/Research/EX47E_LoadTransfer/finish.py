"""Finish one continuous 24 fps shot from the untouched linear EXR master."""

from pathlib import Path
import json
import shutil
import subprocess
import time

import cv2
import numpy as np
import OpenEXR
from PIL import Image, ImageDraw, ImageFont

here = Path(__file__).resolve().parent
out = here.parents[1] / "Renders/Research/EX47E_LoadTransfer"
raw = here.parents[2] / "UnrealProjects/AetherMecha/Saved/MovieRenders/EX47E_LoadTransfer"
frames = out / "Frames"
linear = out / "Linear"
frames.mkdir(exist_ok=True)
linear.mkdir(exist_ok=True)
cv2.setNumThreads(4)


def read(path):
    with OpenEXR.File(str(path)) as ex:
        channels = ex.channels()
        image = channels.get("RGBA", channels.get("RGB")).pixels[:, :, :3].astype(np.float32)
        assert np.isfinite(image).all()
        metadata = {
            k: str(v)
            for k, v in ex.header().items()
            if k.startswith(("unreal/aa/", "unreal/camera/PathTracer/"))
        }
    return np.maximum(image, 0), metadata


def film(x):
    return np.clip(x * (2.51 * x + 0.03) / (x * (2.43 * x + 0.59) + 0.14), 0, 1)


def display(x):
    return np.where(x <= 0.0031308, 12.92 * x, 1.055 * np.power(x, 1 / 2.4) - 0.055)


def rgb8(x):
    return (np.clip(x, 0, 1) * 255 + 0.5).astype("uint8")


def grade(source, index):
    # All thresholds are scene-linear. Only concentrated sources create optical spread.
    lum = source @ np.float32([0.2126, 0.7152, 0.0722])
    mask = np.clip((lum - 0.58) / np.maximum(lum, 0.0001), 0, 1)
    bright = source * mask[:, :, None]
    h, w = lum.shape
    small = cv2.resize(bright, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    broad = cv2.GaussianBlur(small, (0, 0), 5.6)
    near = cv2.GaussianBlur(small, (0, 0), 1.05)
    scatter = cv2.resize(near * 0.033 + broad * 0.019, (w, h), interpolation=cv2.INTER_LINEAR)
    x = source * 0.965 + scatter * np.float32([1.04, 0.91, 0.79])
    # Warm highlights transition smoothly into a faint cool response in shadow.
    shadow = np.exp(-lum * 3.2)[:, :, None]
    x *= np.float32([1.020, 1.003, 0.978]) + shadow * np.float32([-0.041, -0.005, 0.045])
    # Desaturate only the brightest shoulder, retaining the saturated fluid return.
    shoulder = (0.075 * lum / (1.8 + lum))[:, :, None]
    x = x * (1 - shoulder) + (x @ np.float32([0.2126, 0.7152, 0.0722]))[:, :, None] * shoulder
    rendered = film(x)
    # Soft luminance shoulder before the display transfer with extra room for hotspots.
    rendered = rendered / (1 + 0.027 * rendered)
    y = display(rendered)
    grain = np.random.default_rng(47_000 + index).standard_normal((h, w), dtype=np.float32)
    amplitude = 0.0018 * np.sqrt(np.clip(4 * y.mean(axis=2) * (1 - y.mean(axis=2)), 0, 1))
    return rgb8(y + (amplitude * grain)[:, :, None])


def encoder(path, w, h):
    # Frames arrive in sRGB. Explicitly convert to Rec.709 for tagged video playback.
    args = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{w}x{h}",
        "-r",
        "24",
        "-i",
        "pipe:0",
        "-an",
        "-vf",
        "format=gbrp,zscale=matrixin=gbr:primariesin=709:transferin=iec61966-2-1:rangein=full:matrix=709:primaries=709:transfer=709:range=limited:dither=error_diffusion,format=yuv420p",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-threads",
        "4",
        "-crf",
        "15",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_range",
        "tv",
        "-movflags",
        "+faststart",
        str(path),
    ]
    return subprocess.Popen(args, stdin=subprocess.PIPE)


def preview():
    movie = encoder(out / "Lumen_blocking.mp4", 960, 540)
    for f in sorted((raw / "Lumen").glob("*.exr")):
        im, _ = read(f)
        movie.stdin.write(rgb8(display(film(im))).tobytes())
    movie.stdin.close()
    assert movie.wait() == 0


def publish():
    start = time.monotonic()
    paths = sorted((raw / "Path").glob("*.exr"))
    assert [p.stem for p in paths] == [f"{i:06d}" for i in range(132)]
    movie = encoder(out / "EX47E_LoadTransfer.mp4", 1920, 1080)
    neutral = encoder(out / "EX47E_LoadTransfer_Ungraded.mp4", 1920, 1080)
    samples = {8: "Load", 62: "Swing", 94: "Heel", 124: "Settle"}
    pages = []
    font = ImageFont.truetype("/usr/share/fonts/truetype/ibm-plex/IBMPlexSans-Medium.ttf", 20)
    per_frame = []
    for i, p in enumerate(paths):
        linear_file = linear / p.name
        # Preserve an independent master even when MRQ later rewrites its scratch frame.
        temporary = linear_file.with_suffix(".exr.tmp")
        shutil.copyfile(p, temporary)
        temporary.replace(linear_file)
        src, meta = read(linear_file)
        assert src.shape == (1080, 1920, 3)
        assert (
            meta.get("unreal/aa/spatialSampleCount") == "32"
            and meta.get("unreal/aa/temporalSampleCount") == "4"
        ), meta
        assert abs(float(meta["unreal/camera/PathTracer/focalLength"]) - 32) < 0.001
        assert abs(float(meta["unreal/camera/PathTracer/fstop"]) - 7.1) < 0.001
        original = rgb8(display(film(src)))
        finished = grade(src, i)
        movie.stdin.write(finished.tobytes())
        neutral.stdin.write(original.tobytes())
        per_frame.append(
            [round(float(src.mean()), 6), round(float(np.quantile(src[::8, ::8], 0.99)), 6)]
        )
        if i in samples:
            a, b = Image.fromarray(original), Image.fromarray(finished)
            name = f"{i:03d}_{samples[i]}"
            a.save(frames / (name + "_ungraded.png"))
            b.save(frames / (name + "_finished.png"))
            row = Image.new("RGB", (1440, 449), "#11191b")
            for k, img in enumerate([a, b]):
                row.paste(img.resize((720, 405), Image.Resampling.LANCZOS), (720 * k, 44))
                ImageDraw.Draw(row).text(
                    (14 + 720 * k, 9),
                    f"{samples[i]}   /   {i:03d}     "
                    + ("Ungraded · display transform" if k == 0 else "Finished composite"),
                    font=font,
                    fill="#deddd4",
                )
            pages.append(row)
        if not i:
            header = meta
    for pipe in [movie, neutral]:
        pipe.stdin.close()
        assert pipe.wait() == 0
    sheet = Image.new("RGB", (1440, 449 * len(pages)))
    for k, row in enumerate(pages):
        sheet.paste(row, (0, k * 449))
    sheet.save(out / "Comparison.jpg", quality=94)
    (out / "Finish.json").write_text(
        json.dumps(
            {
                "finishing_seconds": round(time.monotonic() - start, 1),
                "first_frame_header": header,
                "frame_mean_and_99th_linear": per_frame,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["Lumen"]:
        preview()
    else:
        publish()
