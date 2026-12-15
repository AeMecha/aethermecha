"""Read MRQ plates for the review edit with the same scene-linear finish as the movie."""

from assemble import e, r, reels, root
from PIL import Image, ImageDraw
import sys


def strip(name, picks, cols=3, width=392):
    h = round(width * 9 / 16)
    sheet = Image.new(
        "RGB", (cols * width, ((len(picks) + cols - 1) // cols) * (h + 16))
    )
    frames = [(job, int(n)) for job, ids in reels for n in ids]
    for j, i in enumerate(picks):
        job, n = frames[i]
        r.correction = (
            e.pickup_light if job in ("SupperCarry", "SupperCeiling") else e.base_print
        )
        rgb = r.develop((job, n), True)
        x, y = j % cols * width, j // cols * (h + 16)
        sheet.paste(
            Image.fromarray(rgb).resize((width, h), Image.Resampling.LANCZOS), (x, y)
        )
        ImageDraw.Draw(sheet).text(
            (x + 5, y + h + 2), f"{i}   {job}   {n}", fill="white"
        )
    sheet.save(root / (name + ".jpg"), quality=96)


if __name__ == "__main__":
    lists = {
        "first": [
            10,
            238,
            239,
            266,
            290,
            300,
            312,
            313,
            467,
            468,
            469,
            545,
            887,
            888,
            960,
            1015,
            1170,
            1268,
        ],
        "walk": [
            1476,
            1477,
            1478,
            1479,
            1492,
            1494,
            1495,
            1518,
            1533,
            1541,
            1558,
            1559,
            1560,
            1566,
            1571,
            1572,
            1573,
            1590,
        ],
        "closing": [
            1614,
            1656,
            1710,
            1760,
            1820,
            1880,
            1926,
            1960,
            2053,
            2192,
            2264,
            2315,
        ],
    }
    for name in sys.argv[1:]:
        strip(name, lists[name])
