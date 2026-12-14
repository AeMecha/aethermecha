"""Build matched photographic proofs using the unchanged Warmth print."""

import sys, shutil, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "Warmth"))
from grade import read, print_frame, RAW, OUT, np, cv2

B = RAW.parent / "Cast"
E = OUT.parent / "Cast"
for folder in ["Linear", "Neutral"]:
    (E / folder).mkdir(parents=True, exist_ok=True)


def develop(source, dest):
    base = dest.stem
    saved = E / "Linear" / (base + ".exr")
    if source.is_file():
        shutil.copyfile(source, saved)
    c, h = read(saved)
    assert np.isfinite(c).all()
    im = print_frame(c, 0.85, c.shape[1] / 1920)
    if base == "826_Before":
        shutil.copyfile(OUT / "SmilePath.png", dest)
        assert np.max(cv2.absdiff(cv2.imread(str(dest))[:, :, ::-1], im)) <= 1
    else:
        assert cv2.imwrite(str(dest), im[:, :, ::-1])
    return {
        "size": [c.shape[1], c.shape[0]],
        **{
            k: v
            for k, v in h.items()
            if k.startswith(("unreal/camera/cur", "unreal/aa/"))
            or k.endswith("/focalLength")
            or k == "unreal/sequenceFrameNumber"
        },
    }


def pair(key, src, dst):
    a, b = [develop(f, fn) for f, fn in zip(src, dst)]
    assert a == b, (a, b)
    print("Matched", key, a["size"])
    return a


def inventory():
    rows = {
        "826": pair(
            "826",
            [OUT / "Linear/SmilePath.exr", B / "PairPath/000826.exr"],
            [E / "826_Before.png", E / "826_After.png"],
        )
    }
    for i, who in enumerate(["Jay", "Ryder"]):
        for j, angle in enumerate(["Front", "ThreeQuarter", "Profile"]):
            key = who + "_" + angle
            rows[key] = pair(
                key,
                [
                    B / (p + "Path") / f"main_camera_{i * 3 + j:06}.exr"
                    for p in ["Original", "Refined"]
                ],
                [E / "Neutral" / f"{who}_{v}_{angle}.png" for v in ["Before", "After"]],
            )
    (HERE / "Print.json").write_text(json.dumps(rows, indent=2))


def font(size, bold=False):
    f = "space-grotesk/SpaceGrotesk-Bold" if bold else "dm-mono/DMMono-Regular"
    return ImageFont.truetype("/usr/share/fonts/truetype/" + f + ".ttf", size)


bg = "#0A111C"
paper = "#EFF3F6"
cyan = "#74D7DC"
grey = "#9AAEC0"
amber = "#FCB35D"


def label(d, x, y, text, col=grey, size=26, bold=False, right=False):
    d.text(
        (x, y), text, fill=col, font=font(size, bold), anchor="rm" if right else "lm"
    )


def sheet(name, title, desc, lines, heads, plates, dims):
    w, h = dims
    n = len(heads)
    W = 96 + w * n + (n - 1) * 16
    panel = Image.new("RGB", (W, 316 + 2 * h + 104), bg)
    d = ImageDraw.Draw(panel)
    label(d, 48, 46, "AETHERMECHA    /    NIGHT TRANSIT", cyan, 27)
    label(d, W - 48, 46, desc, grey, 25, right=True)
    label(d, 45, 125, title, paper, 68, True)
    d.line((48, 197, W - 48, 197), "#364255", width=2)
    for i, (row, caption) in enumerate(zip(plates, lines)):
        y = 261 + i * (h + 95)
        strong = amber if not i else cyan
        label(d, 48, y - 27, caption, strong, 28, True)
        for j, (col, plate) in enumerate(zip(heads, row)):
            x = 48 + j * (w + 16)
            label(d, x + w, y - 27, col, grey, 24, right=True)
            panel.paste(plate.resize((w, h), Image.Resampling.LANCZOS), (x, y + 12))
    panel.save(E / (name + ".jpg"), quality=97, subsampling=0)


def proofs():
    versions = ["Before", "After"]
    for n in ["Jay", "Ryder"]:
        rows = [
            [
                Image.open(E / "Neutral" / f"{n}_{v}_{a}.png")
                for a in ["Front", "ThreeQuarter", "Profile"]
            ]
            for v in versions
        ]
        sheet(
            n,
            n + "   /   Neutral light",
            "PATH TRACER    /    79 MM",
            ["Original", "Revised"],
            ["FRONT", "THREE-QUARTER    42°", "PROFILE    90°"],
            rows,
            (800, 800),
        )
    plates = [Image.open(E / f"826_{v}.png") for v in versions]
    sheet(
        "Frame826",
        "The carriage   /   Frame 826",
        "PATH TRACER    /    39 MM",
        ["Original", "Revised"],
        ["00:00:34:10    /    24 FPS"],
        [[p] for p in plates],
        (1920, 1080),
    )
    sheet(
        "Details",
        "Jay & Ryder   /   Frame 826",
        "NATIVE CROPS    /    1:1",
        ["Original", "Revised"],
        ["JAY", "RYDER"],
        [[p.crop((x, 270, x + 960, 1390)) for x in (175, 1340)] for p in plates],
        (960, 1120),
    )


if __name__ == "__main__":
    inventory()
    proofs()
