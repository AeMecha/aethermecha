"""Review media. Side-by-side uses one copy of the original programme audio."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import subprocess as sp
from motion import B, E, lo

previous = E.parent / "KiKi"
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
        (0, "Previous carriage", old, "01    KIKI"),
        (1, "Lower Line", new, "02    HUSH"),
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
        + [str(E / "Hush.mp4")],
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


if __name__ == "__main__":
    movies()
