"""Deliver the MRQ image pair unchanged, with an uncropped review board."""

import re
import shutil
from pathlib import Path

import numpy as np
import OpenEXR
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = next(d for d in HERE.parents if (d / "UnrealProjects/AetherMecha").is_dir())
RAW = ROOT / "UnrealProjects/AetherMecha/Saved/MovieRenders/Abyss"
OUT = ROOT / "AetherMecha/Renders/RefluxCity/NightTransit/UpperLine/IntoTheAbyss"
PREVIOUS = OUT.parent / "PressureHouse/City.png"
REFS = [Path.home() / f"Pictures/AetherMecha/ref{i}.png" for i in (1, 2, 3)]
HERO = OUT / "Into_the_Abyss.png"
EXR = OUT / "Into_the_Abyss_display_linear.exr"


def check_pair():
    log = (RAW / "Path.log").read_text()
    assert (
        "LogMovieRenderPipeline: Error:" not in log
        and "Failed to compile Material for platform" not in log
    )
    duration = re.search(r"Movie Pipeline completed. Duration: (\S+)", log)[1]
    device = max(
        float(x) for x in re.findall(r"Total Allocated .*?Peak (\d+\.\d+) MB", log)
    )
    print(duration, device)
    path = RAW / "Path/000408"
    assert (
        max(p.stat().st_mtime for p in (RAW / "Path").glob("*"))
        >= (RAW / "Path.started").stat().st_mtime
    )
    with Image.open(path.with_suffix(".png")) as image:
        assert image.size == (2400, 3000)
        image.load()
    with OpenEXR.File(str(path.with_suffix(".exr"))) as data:
        pixels = data.channels()["RGBA"].pixels
        assert pixels.shape == (3000, 2400, 4) and np.isfinite(pixels).all()
        meta = data.header()
        assert meta["unreal/sequenceFrameNumber"] == "000408"
        assert [
            int(meta["unreal/aa/" + key + "SampleCount"])
            for key in ("spatial", "temporal")
        ] == [4, 32]
        print(
            {
                k: v
                for k, v in meta.items()
                if k.startswith(
                    ("unreal/camera/cur", "unreal/camera/PathTracer", "unreal/aa/")
                )
            }
        )
    OUT.mkdir(parents=True, exist_ok=True)
    for dst in [HERO, EXR]:
        src = path.with_suffix(dst.suffix)
        assert src.stat().st_mtime >= (RAW / "Path.started").stat().st_mtime
        shutil.copyfile(src, dst)


def review_board():
    page = Image.new("RGB", (2448, 1760), "#070e17")
    draw = ImageDraw.Draw(page)
    cyan, white, muted = "#76d9f0", "#f3f4f1", "#a5b7c6"

    def label(x, y, s, size, ink=white, mono=False, right=False):
        name = "dm-mono/DMMono-Regular" if mono else "space-grotesk/SpaceGrotesk-Medium"
        font = ImageFont.truetype("/usr/share/fonts/truetype/" + name + ".ttf", size)
        draw.text((x, y), s, font=font, fill=ink, anchor="rt" if right else "lt")

    def place(file, x, y, height):
        with Image.open(file) as img:
            w = round(height * img.width / img.height)
            page.paste(
                img.convert("RGB").resize((w, height), Image.Resampling.LANCZOS), (x, y)
            )
            return w

    x = 1328
    label(64, 47, "AETHERMECHA    /    REFLUX CITY", 23, cyan, True)
    label(64, 97, "Into the Abyss", 56)
    label(1264, 119, "28 mm    /    53° DOWN", 22, muted, True, True)
    label(x, 47, "UPPER LINE    /    FRAME 408    /    00:00:17", 23, cyan, True)
    label(x, 98, "Pressure House 09", 51)
    label(2384, 119, "e657e608", 22, muted, True, True)
    assert place(HERO, 64, 190, 1500) == 1200
    assert place(PREVIOUS, x, 190, 594) == 1056
    label(x, 811, "The intake and tram give both views a common scale.", 29, muted)
    draw.line((x, 889, 2384, 889), "#254354", 2)
    label(x, 936, "COMPOSITION REFERENCES", 23, cyan, True)
    refs = ["Near silhouettes", "Rail over the shaft", "Luminous portrait"]
    dx = x
    for i, (f, title) in enumerate(zip(REFS, refs)):
        w = place(f, dx, 1000, 560)
        label(dx, 1597, f"0{i + 1}", 22, cyan, True)
        label(dx, 1643, title, 29)
        dx += w + 21
    assert abs(dx - 21 - 2384) < 3
    page.save(OUT / "Comparison.jpg", quality=97, subsampling=0)


if __name__ == "__main__":
    check_pair()
    review_board()
