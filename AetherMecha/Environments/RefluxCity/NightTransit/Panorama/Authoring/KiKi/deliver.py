"""Review media. Side-by-side uses one copy of the original programme audio."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import json, sys, subprocess as sp, shutil
from motion import B, E, HERE, read, print_frame, np, cv2, lo, hi

previous = E.parent / "Cast"
bg = "#09121E"
old = "#EEB875"
new = "#7BE5E6"
paper = "#E9F0F5"
grey = "#A1B3C6"


def label(d, x, y, text, col=grey, size=26, bold=False, right=False):
    face = "space-grotesk/SpaceGrotesk-Bold" if bold else "dm-mono/DMMono-Regular"
    font = ImageFont.truetype("/usr/share/fonts/truetype/" + face + ".ttf", size)
    d.text((x, y), text, fill=col, font=font, anchor="rm" if right else "lm")


def bar(w, h):
    plate = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(plate)
    for i, txt, tone, tag in [
        (0, "Existing performance", old, "01    CAST"),
        (1, "Revised performance", new, "02    KIKI"),
    ]:
        x = i * w // 2
        label(d, x + 36, h // 2, tag, tone, 30)
        label(d, x + 296, h // 2, txt, paper, 41, True)
        label(
            d,
            x + w // 2 - 36,
            h // 2,
            "NIGHT TRANSIT    /    24 FPS",
            grey,
            25,
            right=True,
        )
        d.rectangle((x, h - 4, x + w // 2 - 1, h - 1), fill=tone)
    return plate


def develop(key, src, dest):
    stored = E / "Linear" / (dest.stem + ".exr")
    if src.exists():
        shutil.copyfile(src, stored)
    x, h = read(stored)
    assert np.isfinite(x).all()
    im = print_frame(x, 0.85, x.shape[1] / 1920)
    assert cv2.imwrite(str(dest), im[:, :, ::-1])
    row = {
        "size": [x.shape[1], x.shape[0]],
        **{
            k: v
            for k, v in h.items()
            if k.startswith(("unreal/camera/cur", "unreal/aa/"))
            or k.endswith("/focalLength")
            or k == "unreal/sequenceFrameNumber"
        },
    }
    baseline = json.loads((HERE.parent / "Cast/Print.json").read_text())
    if key in baseline:
        assert row == baseline[key], (row, baseline[key])
    return row


def stills():
    for folder in ["Neutral", "Linear"]:
        (E / folder).mkdir(exist_ok=True)
    rows = {
        "826": develop("826", B / "PairPath/000826.exr", E / "Two_Shot.png"),
        "786": develop("786", B / "ReactionPath/000786.exr", E / "Ryder_Reaction.png"),
    }
    for i, name in enumerate(["Jay", "Ryder"]):
        for j, angle in enumerate(["Front", "ThreeQuarter", "Profile"]):
            k = name + "_" + angle
            rows[k] = develop(
                k,
                B / "FacePath" / f"main_camera_{i * 3 + j:06}.exr",
                E / "Neutral" / (k + ".png"),
            )
    (HERE / "Print.json").write_text(json.dumps(rows, indent=2))
    plate = Image.new("RGB", (3200, 1000), bg)
    plate.paste(bar(3200, 100), (0, 0))
    for i, file in enumerate([previous / "826_After.png", E / "Two_Shot.png"]):
        plate.paste(
            Image.open(file).resize((1600, 900), Image.Resampling.LANCZOS),
            (1600 * i, 100),
        )
    plate.save(E / "Comparison.jpg", quality=96, subsampling=0)
    plate = Image.new("RGB", (2472, 1412), bg)
    d = ImageDraw.Draw(plate)
    label(d, 34, 50, "Night Transit   /   Portraits", paper, 45, True)
    label(
        d,
        2434,
        50,
        "MATCHED LIGHT    /    79 MM    /    PATH TRACER",
        grey,
        26,
        right=True,
    )
    for col in range(4):
        x = 36 + col * 600
        name = ["Jay", "Ryder"][col // 2]
        label(d, x, 131, name, paper, 35, True)
        label(
            d,
            x + 566,
            131,
            ["EXISTING", "REVISED"][col % 2],
            [old, new][col % 2],
            25,
            right=True,
        )
        for j, angle in enumerate(["Front", "ThreeQuarter"]):
            file = (
                E / "Neutral" / (name + "_" + angle + ".png")
                if col % 2
                else previous / "Neutral" / (name + "_After_" + angle + ".png")
            )
            tile = (
                Image.open(file)
                .crop((240, 76, 1040, 876))
                .resize((580, 580), Image.Resampling.LANCZOS)
            )
            plate.paste(tile, (x, 172 + 601 * j))
    plate.save(E / "Portraits.jpg", quality=96, subsampling=0)


def acting():
    plate = Image.new("RGB", (1936, 1338), bg)
    d = ImageDraw.Draw(plate)
    label(d, 32, 48, "The KiKi exchange", paper, 44, True)
    label(d, 1904, 48, "CARRIAGE    /    REVISED    /    24 FPS", new, 23, right=True)
    for i, (f, desc) in enumerate(
        [
            (732, "The time is right"),
            (767, "Looking away"),
            (786, "Checking Jay’s reaction"),
            (799, "You do you, Ryder"),
            (805, "Holding the smile"),
            (825, "Don’t get mad"),
            (845, "Some other guy"),
            (865, "There first"),
            (891, "Such is life"),
        ]
    ):
        x, y = 32 + (i % 3) * 630, 100 + (i // 3) * 408
        box = (
            (402, 256, 1362, 788)
            if f < 798
            else (97, 242, 747, 602)
            if f < 882
            else (412, 296, 1212, 739)
        )
        tile = (
            Image.open(B / "Print" / f"{f:06}.png")
            .crop(box)
            .resize((612, 339), Image.Resampling.LANCZOS)
        )
        plate.paste(tile, (x, y))
        label(d, x, y + 368, f"F{f:04}", old if f < 798 or f >= 882 else new, 22)
        label(d, x + 100, y + 368, desc, paper, 26, True)
    plate.save(E / "Beats.jpg", quality=95, subsampling=0)


def movies():
    bar(3200, 100).save(B / "Header.png")
    common = ["ffmpeg", "-y", "-v", "error"]
    opts = [
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-colorspace",
        "bt709",
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-threads",
        "8",
        "-crf",
        "14",
        "-c:a",
        "copy",
        "-movflags",
        "+faststart",
    ]
    sp.run(
        common
        + [
            "-framerate",
            "24",
            "-start_number",
            str(lo),
            "-i",
            str(B / "Print/%06d.png"),
            "-i",
            str(previous / "Performance.mp4"),
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-t",
            "8",
            "-vf",
            "scale=out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p",
        ]
        + opts
        + [str(E / "KiKi.mp4")],
        check=True,
    )
    sp.run(
        common
        + [
            "-i",
            str(previous / "Performance.mp4"),
            "-i",
            str(E / "Performance.mp4"),
            "-loop",
            "1",
            "-framerate",
            "24",
            "-i",
            str(B / "Header.png"),
            "-filter_complex",
            "[0:v][1:v]hstack=shortest=1[p];[2:v]scale=out_color_matrix=bt709,format=yuv420p[h];[h][p]vstack=shortest=1[v]",
            "-map",
            "[v]",
            "-map",
            "0:a",
        ]
        + opts
        + [str(E / "Comparison.mp4")],
        check=True,
    )
    acting()


if __name__ == "__main__":
    if "--movies" in sys.argv:
        movies()
    else:
        stills()
