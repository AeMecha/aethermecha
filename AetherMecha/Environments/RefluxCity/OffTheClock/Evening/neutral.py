"""Check surface deformation in white light alongside on-set cues."""

from review import *
from PIL import ImageFont
from trials import tests

board = Image.new("RGB", (1920, 3 * 582), "#090e15")
pen = ImageDraw.Draw(board)
font = ImageFont.truetype("DejaVuSans.ttf", 20)
for row, action in enumerate(("Keys", "Dial", "Switch")):
    for c, label in enumerate(("Study", "Workshop")):
        i = tests["Study" + action][1]
        rgb = develop((label + action, i), finish=c == 1)
        im = Image.fromarray(rgb).resize((960, 540), Image.Resampling.LANCZOS)
        board.paste(im, (960 * c, 582 * row + 42))
        pen.text(
            (960 * c + 20, 582 * row + 8),
            f"{action.upper()}     /     {i:03d}     •     "
            + ("NEUTRAL WORK LIGHT" if not c else "ON SET"),
            font=font,
            fill="#bcdcec",
        )
board.save(out / "HandStudy.png")
board.resize((1060, 964)).save(raw / "hands.jpg", quality=94)
