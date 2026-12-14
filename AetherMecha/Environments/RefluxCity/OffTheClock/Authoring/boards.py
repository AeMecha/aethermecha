"""Lay out full-frame renders for review without cropping or regrading them."""

from pathlib import Path
from PIL import Image, ImageFont, ImageDraw

renders = Path(__file__).resolve().parents[4] / "Renders"
home = renders / "RefluxCity/OffTheClock/Home"
night = renders / "RefluxCity/NightTransit/UpperLine/Nightglass/TogetherPath.png"
house = renders / "Research/PressureHouse/Pressure_House_09.png"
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


shots = [
    (home / (n + ".png"), f"{i:02}    {labels[i]}", focal[i])
    for i, n in enumerate(names)
]
board([shots[:2], shots[2:]], "STAGE A   /   ENVIRONMENT REVIEW", "Off_the_Clock.jpg")
board(
    [
        [(night, "Night Transit", "Nightglass"), shots[1]],
        [(house, "Pressure House 09", "Intake hall"), shots[2]],
    ],
    "SCENE CONTINUITY   /   REFERENCES AT LEFT",
    "Continuity.jpg",
)
