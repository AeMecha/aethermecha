"""Decode the approved and replacement cuts at the same frame numbers."""

from review import out, raw, Image, ImageDraw, sp
from PIL import ImageFont
from io import BytesIO
from shutil import copyfile
from pathlib import Path


def frame(movie, n):
    data = sp.check_output(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-ss",
            str(n / 24),
            "-i",
            movie,
            "-frames:v",
            "1",
            "-f",
            "image2pipe",
            "-vcodec",
            "png",
            "-",
        ]
    )
    return Image.open(BytesIO(data)).convert("RGB")


def compare():
    sets = {
        "Workshop": [
            (144, "Typing"),
            (233, "Grip on dial"),
            (199, "Jay starts the deck"),
            (327, "Ryder tightens the coupling"),
            (529, "Diagnostic switch"),
        ],
        "Delivery": [
            (60, "Drone impact"),
            (164, "Rising"),
            (216, "Approach"),
            (311, "Door switch"),
        ],
        "Supper": [
            (108, "Lifting the carton"),
            (264, "Lowering the carton"),
            (350, "Couch shadows"),
            (617, "First bite"),
            (759, "Couch and terminal"),
        ],
    }
    previous = out.parent / "Foundry" / "Off_the_Clock.mp4"
    current = out / "Off_the_Clock.mp4"
    font = ImageFont.truetype("DejaVuSans.ttf", 19)
    for part, marks in sets.items():
        offset = {"Workshop": 0, "Delivery": 888, "Supper": 1332}[part]
        board = Image.new("RGB", (1728, 56 + len(marks) * 516), (10, 16, 24))
        draw = ImageDraw.Draw(board)
        for col, (label, movie) in enumerate(
            [("FOUNDRY   /   6cd4ab19", previous), ("MERIDIAN", current)]
        ):
            x = 20 + col * 856
            draw.text((x, 16), label, font=font, fill=(170, 211, 230))
            for row, (n, title) in enumerate(marks):
                y = 52 + row * 516
                i = n + offset
                board.paste(
                    frame(movie, i).resize((832, 468), Image.Resampling.LANCZOS), (x, y)
                )
                draw.text(
                    (x, y + 475),
                    f"{i // 1440:02}:{(i // 24) % 60:02}:{i % 24:02}     {title}",
                    font=font,
                    fill=(216, 223, 230),
                )
        board.save(out / (part + "_compare.jpg"), quality=95)
        board.thumbnail((778, 950))
        board.save(raw / (part + "_compare.jpg"), quality=92)
        d = out / "Contact"
        d.mkdir(exist_ok=True)
        for src in raw.glob(part + "[0-9]*.jpg"):
            copyfile(src, d / src.name)


if __name__ == "__main__":
    compare()
