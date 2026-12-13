"""Verify native Path Tracer outputs, preserve the originals and lay out the inspection pair."""

import hashlib, json, re, shutil
from pathlib import Path
import numpy as np
import OpenEXR
from PIL import Image, ImageDraw, ImageFont

src = Path(__file__).resolve().parent
raw = src.parents[2] / "UnrealProjects/AetherMecha/Saved/MovieRenders/PressureHouse"
out = src.parents[1] / "Renders/Research/PressureHouse"
out.mkdir(parents=True, exist_ok=True)
records = {}
authored = json.loads((src / "Assembly.json").read_text())
imported = json.loads((src / "Imports.json").read_text())
assert authored.keys() == imported.keys()
for key, obj in authored.items():
    assert (
        obj["triangles"] == imported[key]["triangles"]
        and len(obj["slots"]) == imported[key]["slots"]
        and imported[key]["uv"] == 2
    ), key
for key, name, mm in [
    ("Archive", "Condenser_04", 31),
    ("Section", "Neutral", 31),
    ("Detail", "Intake", 35),
    ("Track", "Railway", 37),
    ("Hero", "Pressure_House_09", 27.39),
]:
    png = raw / key / "000000.png"
    exr = png.with_suffix(".exr")
    assert (
        min(png.stat().st_mtime, exr.stat().st_mtime)
        > (raw / (key + ".started")).stat().st_mtime
    )
    text = (raw / (key + ".log")).read_text(errors="replace")
    assert (
        "Failed to compile Material" not in text
        and "LogMovieRenderPipeline: Error:" not in text
    )
    duration = re.search(
        r"Movie Pipeline completed. Duration: \+00:00:([\d.]+)", text
    ).group(1)
    p = Image.open(png).convert("RGB")
    assert p.size == ((3200, 1800) if key == "Hero" else (2560, 1440))
    assert all(hi - lo > 100 for lo, hi in p.getextrema())
    with OpenEXR.File(str(exr)) as f:
        pixels = f.channels()["RGBA"].pixels
        assert pixels.shape[:2] == (p.height, p.width) and np.isfinite(pixels).all()
        meta = f.header()
        samples = [
            int(meta["unreal/aa/" + i + "SampleCount"]) for i in ("spatial", "temporal")
        ]
        assert samples == [4, 48 if key == "Hero" else 24]
        lens = {
            k: round(float(meta["unreal/camera/PathTracer/" + k]), 3)
            for k in [
                "focalLength",
                "fstop",
                "sensorWidth",
                "sensorHeight",
                "focalDistance",
            ]
        }
        assert lens["focalLength"] == mm and lens["fstop"] == 11
    records[key] = dict(
        file=name + ".png",
        dimensions=p.size,
        mrq_seconds=float(duration),
        spatial_temporal=samples,
        PathTracer=lens,
        sha256=hashlib.sha256(png.read_bytes()).hexdigest(),
        exr_finite=True,
        denoise_on_cpu="Denoised on CPU" in text,
    )
    shutil.copyfile(png, out / (name + ".png"))
    if key == "Hero":
        shutil.copyfile(exr, out / (name + ".exr"))
assert records["Section"]["PathTracer"] == records["Archive"]["PathTracer"]
stats = dict(
    mesh_count=len(imported),
    new_triangles=sum(i["triangles"] for i in imported.values()),
    slot_count=sum(i["slots"] for i in imported.values()),
    renders=records,
)
(out / "Validation.json").write_text(json.dumps(stats, indent=2) + "\n")


def font(size, bold=False):
    return ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans"
        + ("-Bold" if bold else "")
        + ".ttf",
        size,
    )


bg = "#09131b"
sheet = Image.new("RGB", (3304, 1196), bg)
d = ImageDraw.Draw(sheet)
d.text(
    (42, 30),
    "AETHERMECHA    /    REFLUX CITY                                         ENVIRONMENT ART      +      09",
    fill="#83c7ce",
    font=font(23, True),
)
d.text((40, 74), "Architecture at track level", font=font(54, True), fill="#e1e8eb")
d.text(
    (3258, 112),
    "NEUTRAL LIGHT     /     31 mm     /     f11     /     PATH TRACER",
    font=font(24),
    fill="#c6d2d9",
    anchor="rm",
)
for x, key, label, caption in [
    (
        40,
        "Archive",
        "01    Condenser 04",
        "Existing hall and retrofit, isolated from the panorama.",
    ),
    (
        1664,
        "Section",
        "02    Pressure House 09",
        "New hall, intake, service gallery and elevated line.",
    ),
]:
    sheet.paste(
        Image.open(out / records[key]["file"])
        .convert("RGB")
        .resize((1600, 900), Image.Resampling.LANCZOS),
        (x, 165),
    )
    d.text((x, 1084), label, font=font(32, True), fill="#dce9ec")
    d.text((x, 1134), caption, font=font(25), fill="#acc5ce")
sheet.save(out / "Comparison.jpg", quality=97, subsampling=0)
print(stats)
