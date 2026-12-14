"""Arrange full-frame prints without additional grading."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[4] / "Renders/RefluxCity/OffTheClock/Contacts"
family = "/usr/share/fonts/truetype/dejavu/DejaVuSans"


def font(s, b=False):
    return ImageFont.truetype(family + ("-Bold" if b else "") + ".ttf", s)


def page(filename, title, subtitle, rows):
    width = 1968
    canvas = Image.new(
        "RGB",
        (
            width + 96,
            160
            + sum(
                (width - 24 * (len(row) - 1)) // len(row) * 9 // 16 + 88 for row in rows
            ),
        ),
        "#091017",
    )
    d = ImageDraw.Draw(canvas)
    d.text(
        (48, 28),
        "A E T H E R M E C H A     /     O F F   T H E   C L O C K      +      T R A N S F E R    0 6",
        fill="#71d8d5",
        font=font(18, True),
    )
    d.text((45, 64), title, fill="#edf4fa", font=font(45, True))
    d.text((48, 125), subtitle, fill="#a9baca", font=font(21))
    y = 177
    for row in rows:
        w = (width - 24 * (len(row) - 1)) // len(row)
        h = w * 9 // 16
        for j, (name, cap) in enumerate(row):
            x = 48 + (w + 24) * j
            with Image.open(root / (name + ".png")) as im:
                assert im.size == (2560, 1440)
                canvas.paste(im.resize((w, h), Image.Resampling.LANCZOS), (x, y))
            d.text((x, y + h + 13), cap, fill="#d6e2ec", font=font(22))
        y += h + 88
    canvas.save(root / (filename + ".jpg"), quality=95, subsampling=0)


page(
    "Home_Continuity",
    "Jay at home",
    "Residence camera match    /    Full groom and folded beanie    /    Held poses",
    [
        [
            ("../Residence/Engineers", "Approved residence   /   5d8cc9b9"),
            ("Engineers", "Revised residence   /   matched camera"),
        ],
        [
            ("Jay", "Terminal side   /   fringe and temples"),
            ("Crown", "Rear view   /   beanie on the coffee table"),
        ],
        [("Home", "Living room"), ("Rig", "Garage"), ("Doorway", "Landing")],
    ],
)
page(
    "Stage_B",
    "A delivery at Transfer 06",
    "Prop and contact tests    /    Path Tracer    /    24 fps sequence frame numbers",
    [
        [
            ("Landing", "04    The damaged motor"),
            ("HalfOnTheLid", "08    Half the toppings stayed on the lid"),
        ],
        [
            ("Readback", "00    Jay’s read-only archive"),
            ("Keys", "01    Key travel and trackball"),
            ("BenchTest", "02    Ryder’s coupling test"),
        ],
        [
            ("Strike", "03    First contact"),
            ("Confirmation", "05    The courier’s verdict"),
            ("Unlatched", "06    Box lifted clear of the catches"),
        ],
        [
            ("Parcel", "07    Back at the table"),
            ("Restored", "09    Toppings returned"),
            ("Serving", "10    Slice lifted for the grip test"),
        ],
    ],
)
