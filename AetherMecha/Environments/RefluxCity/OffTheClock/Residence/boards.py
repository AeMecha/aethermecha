"""Lay out full-frame renders for review without cropping or regrading them."""

from pathlib import Path
from PIL import Image, ImageFont, ImageDraw

renders = Path(__file__).resolve().parents[4] / "Renders"
original = renders / "RefluxCity/OffTheClock/Home"
home = original.with_name("Residence")
names = ["Home", "Engineers", "Rig", "Doorway"]
labels = ["Home", "Two different engineers", "Ryder’s project", "Delivery threshold"]
focal = ["20 mm", "22.5 mm", "22.5 mm", "24 mm"]
fontdir = Path("/usr/share/fonts/truetype/dejavu")


def font(name, size):
    return ImageFont.truetype(str(fontdir / ("DejaVuSans" + name + ".ttf")), size)


def board(rows, subtitle, output):
    width = 2024
    bg = Image.new("RGB", (width, 128 + 630 * len(rows)), "#091118")
    draw = ImageDraw.Draw(bg)
    draw.text((40, 30), "OFF THE CLOCK", font=font("-Bold", 34), fill="#d3e8ef")
    draw.text(
        (41, 77),
        "AETHERMECHA   /   EPISODE 01    +    " + subtitle,
        font=font("Mono", 18),
        fill="#8cb8c9",
    )
    draw.text(
        (width - 40, 54),
        "TRANSFER   /   06",
        font=font("Mono", 22),
        fill="#daa472",
        anchor="rm",
    )
    for j, row in enumerate(rows):
        for i, (path, title, note) in enumerate(row):
            x, y = 40 + 984 * i, 124 + 630 * j
            with Image.open(path) as im:
                im.thumbnail((960, 540), Image.Resampling.LANCZOS)
                bg.paste(im, (x + (960 - im.width) // 2, y + (540 - im.height) // 2))
            draw.text((x + 1, y + 559), title, font=font("-Bold", 22), fill="#d3e8ef")
            draw.text(
                (x + 956, y + 563),
                note,
                font=font("Mono", 17),
                fill="#8cb8c9",
                anchor="rt",
            )
    bg.save(home / output, quality=96, subsampling=0)


import json

before, after = [
    json.loads((where / "Stills.json").read_text()) for where in (original, home)
]
for n in names:
    assert all(before[n][k] == after[n][k] for k in ("size", "frame", "metadata")), n
shots = [
    (home / (n + ".png"), f"{i:02}    {labels[i]}", focal[i])
    for i, n in enumerate(names)
]
board(
    [shots[:2], shots[2:]], "STAGE A   /   JAY AND RYDER’S RESIDENCE", "Residence.jpg"
)
board(
    [
        [
            (original / (n + ".png"), labels[i], "23f179cd"),
            (home / (n + ".png"), labels[i], "Residence"),
        ]
        for i, n in enumerate(names)
    ],
    "STAGE A   /   ORIGINAL AND REFINED",
    "Comparison.jpg",
)
