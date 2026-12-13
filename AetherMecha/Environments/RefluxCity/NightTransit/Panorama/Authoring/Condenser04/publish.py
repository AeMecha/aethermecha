"""Finish the warehouse within the existing shot look. Requires OpenEXR, OpenCV, numpy, Pillow and ffmpeg."""

from pathlib import Path
import shutil, subprocess
import numpy as np
import cv2
import OpenEXR
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
DRIVE = next(
    p for p in HERE.parents if (p / "UnrealProjects/AetherMecha/AetherMecha.uproject").exists()
)
OUT = DRIVE / "AetherMecha/Renders/RefluxCity/NightTransit/UpperLine/Condenser04"
RAW = DRIVE / "UnrealProjects/AetherMecha/Saved/MovieRenders/Condenser04"
FRAMES = OUT / "Linear"
CAM = "unreal/camera/"
F = np.float32
Y = F([0.2126, 0.7152, 0.0722])
cv2.setNumThreads(4)


def load(path):
    with OpenEXR.File(str(path)) as ex:
        planes = ex.channels()
        pixels = planes.get("RGBA", planes.get("RGB")).pixels[:, :, :3].astype("f")
        assert np.isfinite(pixels).all()
        return np.maximum(pixels, 0), dict(ex.header())


def project(header, points):
    v = lambda prefix, keys: np.array([float(header[CAM + prefix + "/" + k]) for k in keys])
    pos = v("curPos", "xyz")
    yaw, pitch = np.deg2rad(v("curRot", ["yaw", "pitch"]))
    f = np.array([np.cos(yaw) * np.cos(pitch), np.sin(yaw) * np.cos(pitch), np.sin(pitch)])
    r = np.array([-np.sin(yaw), np.cos(yaw), 0])
    u = np.cross(f, r)
    v = np.array(points) - pos
    lens = CAM + ("FinalImage/" if CAM + "FinalImage/fov" in header else "PathTracer/")
    focal = 1920 * float(header[lens + "focalLength"]) / float(header[lens + "sensorWidth"])
    return F(np.stack([960 + focal * (v @ r) / (v @ f), 540 - focal * (v @ u) / (v @ f)], axis=1))


def footprint(h):
    corners = [
        (14300 + x, 2940 + y, 475 + z)
        for x in (-1800, 1800)
        for y in (-990, 1170)
        for z in (80, 1920)
    ]
    poly = cv2.convexHull(project(h, corners).astype("int32"))
    plate = np.zeros((1080, 1920), "f")
    cv2.fillConvexPoly(plate, poly, 1)
    return cv2.GaussianBlur(plate, (0, 0), 17)[:, :, None]


def transfer(a):
    return np.where(a <= 0.0031308, 12.92 * a, 1.055 * np.maximum(a, 0) ** (1 / 2.4) - 0.055)


def finish(linear, delivery, h):
    # Optical spread and local contrast operate before the display transform.
    # A fixed differential film response preserves the approved UE toe, stock and FFT bloom.
    y = linear @ Y
    small = cv2.resize(
        linear * np.clip((y - 0.32) / np.maximum(y, 0.0001), 0, 1)[:, :, None],
        (480, 270),
        interpolation=cv2.INTER_AREA,
    )
    halo = cv2.resize(cv2.GaussianBlur(small, (0, 0), 2.3), (1920, 1080)) * 0.037
    ly = np.log2(y + 0.012)
    surround = cv2.resize(
        cv2.GaussianBlur(cv2.resize(ly, (480, 270), interpolation=cv2.INTER_AREA), (0, 0), 3.2),
        (1920, 1080),
    )
    definition = np.exp2(np.clip(0.11 * (ly - surround), -0.18, 0.18))
    x = linear * definition[:, :, None] + halo * F([1.04, 0.95, 0.84])
    shoulder = 1 / (1 + 0.035 * (np.maximum(y - 0.25, 0) / (y + 1)))
    x *= shoulder[:, :, None]
    curve = lambda a: a * (2.51 * a + 0.03) / (a * (2.43 * a + 0.59) + 0.14)
    diff = curve(x) - curve(linear)
    beauty = np.maximum(delivery + diff * footprint(h), 0)
    return (np.clip(transfer(beauty), 0, 1) * 255 + 0.5).astype("uint8")


def spread(name, imgs, labels, cropped=False):
    panels = [Image.open(p).convert("RGB") for p in imgs]
    if cropped:
        panels = [
            im.crop((820, 317, 1320, 767)).resize((1000, 900), Image.Resampling.LANCZOS)
            for im in panels
        ]
    w, h = panels[0].size
    canvas = Image.new("RGB", (2 * w, h + 60), (12, 21, 27))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24)
    for i, (im, t) in enumerate(zip(panels, labels)):
        canvas.paste(im, (w * i, 60))
        draw.text((w * i + 22, 15), t, font=font, fill=(208, 222, 221))
    canvas.save(OUT / name)


def publish():
    OUT.mkdir(exist_ok=True)
    FRAMES.mkdir(exist_ok=True)
    raw_frames = sorted((RAW / "PreviewLinear").glob("*.exr"))
    assert [p.stem for p in raw_frames] == [f"{i:06}" for i in range(360, 444)]
    stock = OUT / "UE_Display"
    stock.mkdir(exist_ok=True)
    for p in raw_frames:
        shutil.copy2(p, FRAMES / p.name)
        shutil.copy2(RAW / "Preview" / p.name, stock / p.name)
    for job, name in [
        ("Before", "Before_408.png"),
        ("Wide", "After_408_ungraded.png"),
        ("Drive", "Extraction_Drive.png"),
        ("Gallery", "Gallery_Inspection.png"),
        ("Elevation", "Elevation.png"),
    ]:
        shutil.copy2(RAW / job / "000408.png", OUT / name)
    old = RAW.parent / "SurfaceBenchmark/AfterWarehouse/000408.png"
    if old.exists():
        spread(
            "Elevation_pair.png",
            [old, OUT / "Elevation.png"],
            [
                "01   Existing works     /     inspection camera",
                "02   Condenser 04     /     inspection camera",
            ],
        )
    shutil.copy2(RAW / "Path/000408.png", OUT / "Path_408.png")
    spread(
        "Renderers.png",
        [OUT / "After_408_ungraded.png", OUT / "Path_408.png"],
        ["01   Lumen     /     1 x 6", "02   Path Tracer     /     2 x 24"],
    )
    for job, name in [
        ("BeforeLinear", "Before_408_linear.exr"),
        ("WideLinear", "After_408_linear.exr"),
        ("Gallery", "Gallery_display_linear.exr"),
        ("Drive", "Drive_display_linear.exr"),
    ]:
        shutil.copy2(RAW / job / "000408.exr", OUT / name)
    a, h = load(RAW / "WideLinear/000408.exr")
    d, _ = load(RAW / "Wide/000408.exr")
    Image.fromarray(finish(a, d, h)).save(OUT / "After_408_finished.png")
    spread(
        "Matched_17s.png",
        [OUT / "Before_408.png", OUT / "After_408_ungraded.png"],
        [
            "01   Approved surface benchmark     /     00:17.000",
            "02   Condenser 04     /     same production view",
        ],
    )
    spread(
        "Warehouse_at_17s.png",
        [OUT / "Before_408.png", OUT / "After_408_ungraded.png"],
        ["01   Existing elevation", "02   Extraction plant and north lights"],
        True,
    )
    spread(
        "Finish_pair.png",
        [OUT / "After_408_ungraded.png", OUT / "After_408_finished.png"],
        ["01   Engine output", "02   Warehouse finish"],
        True,
    )
    render_movies()


def encoding():
    # The original exterior score stem uses the same 24 fps shot clock as Sequencer.
    common = [
        "-ss",
        "15",
        "-t",
        "3.5",
        "-i",
        str(HERE.parents[1] / "Source/UpperLine.wav"),
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-c:a",
        "aac",
        "-b:a",
        "256k",
        "-vf",
        # Display-referred frames already have a transfer curve. Preserve their
        # code values when converting the RGB master to video-range YCbCr.
        "format=gbrp,zscale=matrixin=gbr:rangein=full:matrix=709:range=limited:dither=error_diffusion,format=yuv420p",
        "-c:v",
        "libx264",
        "-threads",
        "4",
        "-preset",
        "fast",
        "-crf",
        "15",
        "-color_primaries",
        "bt709",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-movflags",
        "+faststart",
        "-shortest",
    ]
    return common


def render_movies():
    common = encoding()
    start = ["ffmpeg", "-v", "error", "-y"]
    subprocess.run(
        start
        + [
            "-framerate",
            "24",
            "-start_number",
            "408",
            "-i",
            str(RAW / "Path/%06d.png"),
            "-frames:v",
            "12",
        ]
        + common[common.index("-vf") : -1]
        + [str(OUT / "Path_sample.mp4")],
        check=True,
    )
    subprocess.run(
        start
        + ["-framerate", "24", "-start_number", "360", "-i", str(RAW / "Preview/%06d.png")]
        + common
        + [str(OUT / "Condenser_04_Ungraded.mp4")],
        check=True,
    )
    regrade()


def regrade():
    common = encoding()
    start = ["ffmpeg", "-v", "error", "-y"]
    enc = subprocess.Popen(
        start
        + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", "24", "-i", "pipe:0"]
        + common
        + [str(OUT / "Condenser_04.mp4")],
        stdin=subprocess.PIPE,
    )
    try:
        for n in range(360, 444):
            p = FRAMES / f"{n:06}.exr"
            a, h = load(p)
            d, _ = load(OUT / "UE_Display" / p.name)
            enc.stdin.write(finish(a, d, h).tobytes())
    finally:
        enc.stdin.close()
    assert enc.wait() == 0
    print("PUBLISHED", OUT)


if __name__ == "__main__":
    publish()
