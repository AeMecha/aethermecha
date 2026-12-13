"""Make the published contact sheets from native-resolution Path Tracer EXRs."""

from pathlib import Path
import shutil, json
from PIL import Image, ImageDraw, ImageFont
import numpy as np, OpenEXR

here = Path(__file__).resolve().parent
out = here.parents[1] / "Renders/Research/EX47E_Shin"
scratch = Path("/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/EX47E_Shin")
versions = ("Original", "Refined")
fontroot = Path("/usr/share/fonts/truetype/ibm-plex")


def font(px):
    return ImageFont.truetype(str(fontroot / "IBMPlexSans-Medium.ttf"), px)


def canvas(w, h):
    return Image.new("RGB", (w, h), "#171c20")


def label(im, p, txt, sz=28, color="#e6e7e2"):
    ImageDraw.Draw(im).text(p, txt, font=font(sz), fill=color)


def exr(path):
    e = OpenEXR.File(str(path))
    x = e.channels()["RGBA"].pixels[..., :3].astype("f")
    h = e.header()
    assert np.isfinite(x).all() and x.max() > 0.1 and x.shape == (1080, 1920, 3)
    keys = ("focalLength", "fstop", "focalDistance")
    meta = {k: h["unreal/camera/PathTracer/" + k] for k in keys}
    assert str(h["unreal/aa/spatialSampleCount"]) == "256"
    x = np.maximum(0, x)
    x = np.clip((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0, 1)
    x = np.where(x < 0.0031308, 12.92 * x, 1.055 * x ** (1 / 2.4) - 0.055)
    return Image.fromarray(np.uint8(x * 255 + 0.5)), meta


def pair(names, title, footer, output):
    a, b = names
    w, h = a.size
    sheet = canvas(w * 2 + 6, h + 128)
    label(sheet, (26, 12), title, 32)
    label(sheet, (26, 61), "Original", 21)
    label(sheet, (w + 32, 61), "Refined", 21)
    sheet.paste(a, (0, 96))
    sheet.paste(b, (w + 6, 96))
    label(sheet, (26, h + 98), footer, 18, "#bcc5c6")
    sheet.save(out / output)


if __name__ == "__main__":
    frames = {}
    metadata = {}
    for view, title in [
        ("Detail", "Starboard shin   /   Bay close-up"),
        ("Wide", "EX-47E   /   Maintenance bay"),
        ("Neutral", "Starboard shin   /   Neutral clay"),
        ("Finish", "Starboard shin   /   Neutral-light finishes"),
    ]:
        for version in versions:
            name = version + view
            file = out / (name + ".exr")
            if (scratch / name / "000000.exr").is_file():
                shutil.copyfile(scratch / name / "000000.exr", file)
            frames[name], metadata[name] = exr(file)
        assert metadata["Original" + view] == metadata["Refined" + view], view
        pair(
            [frames[v + view] for v in versions],
            title,
            "Unreal Path Tracer    /    256 samples    /    identical framing and exposure",
            view + "_comparison.png",
        )
    pair(
        [Image.open(out / (v + "_Wire.png")).convert("RGB") for v in versions],
        "Editable wireframe   /   Starboard shin",
        "Blender    /    visible modeling edges over solid geometry",
        "Wire_comparison.png",
    )
    sheet = canvas(1808, 2120)
    label(sheet, (24, 16), "Blender inspection   /   Solid and neutral material", 32)
    for i, v in enumerate(versions):
        label(sheet, (i * 908 + 24, 72), v, 21)
        for j, k in enumerate(("Solid", "Clay")):
            sheet.paste(
                Image.open(out / (v + "_" + k + ".png")).convert("RGB"), (i * 908, 120 + j * 1000)
            )
    sheet.save(out / "Blender_inspection.png")
    # Use native-sized crops from the rendered material view plus the four actual source maps.
    sheet = canvas(2048, 1380)
    label(sheet, (30, 16), "EX-47E   /   Starboard shin material inspection", 36)
    label(
        sheet,
        (30, 74),
        "Unique 4096 px atlas    /    geometry-baked wear and occlusion    /    DirectX tangent normal",
        22,
        "#aab9bb",
    )
    tiles = [
        ("Color", "Base color · sRGB"),
        ("ORM", "R occlusion   G roughness   B metallic"),
        ("Normal", "Tangent normal · stamped relief"),
        ("CurvatureWear", "R convex edge   G paint loss   B residue"),
    ]
    for i, (k, caption) in enumerate(tiles):
        tile = Image.open(here / "Textures" / ("T_Shin_" + k + ".png")).convert("RGB")
        tile.thumbnail((486, 486), Image.Resampling.LANCZOS)
        sheet.paste(tile, (18 + i * 510, 142))
        label(sheet, (18 + i * 510, 638), caption, 19)
    label(sheet, (26, 733), "Material response   /   Native image crops", 28)
    for i, (title, box) in enumerate(
        [
            ("Cast shell and service hardware", (710, 260, 1346, 760)),
            ("Hydraulic feed and return", (560, 430, 1196, 930)),
            ("Seals, fins and plating", (840, 487, 1476, 987)),
        ]
    ):
        sheet.paste(frames["RefinedDetail"].crop(box), (28 + 676 * i, 804))
        label(sheet, (28 + i * 676, 1320), title, 20)
    sheet.save(out / "Materials.png")
    # Show the development layout and its non-overlapping replacement at equal scale.
    uv_sheet = canvas(1616, 932)
    label(uv_sheet, (20, 10), "Starboard shin   /   UV inspection", 32)
    for i, (file, title) in enumerate(
        [("Source_UV", "Original projected detail UV"), ("Refined_UV", "Unique 4K bake atlas")]
    ):
        label(uv_sheet, (i * 808 + 22, 60), title, 22)
        atlas = (
            Image.open(out / (file + ".png"))
            .convert("RGB")
            .resize((800, 800), Image.Resampling.LANCZOS)
        )
        uv_sheet.paste(atlas, (808 * i, 110))
    uv_sheet.save(out / "UV_comparison.png")
    (out / "Cameras.json").write_text(json.dumps(metadata, indent=2))
