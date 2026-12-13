"""Full original frames at native aspect, without reframing or relighting."""

import hashlib
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from finish import OUT


def review():
    page = Image.new("RGB", (3424, 1548), "#080e16")
    draw = ImageDraw.Draw(page)
    ice, white, grey = "#8ddded", "#eaf0f1", "#a8b7c7"

    def label(x, y, s, size, color=white, mono=False, right=False):
        name = "dm-mono/DMMono-Regular" if mono else "space-grotesk/SpaceGrotesk-Medium"
        font = ImageFont.truetype("/usr/share/fonts/truetype/" + name + ".ttf", size)
        draw.text((x, y), s, font=font, fill=color, anchor="rt" if right else "lt")

    def place(src, x, y, h):
        with Image.open(src) as img:
            w = round(h * img.width / img.height)
            page.paste(
                img.convert("RGB").resize((w, h), Image.Resampling.LANCZOS), (x, y)
            )
            return w

    source = OUT.parent / "IntoTheAbyss" / "Into_the_Abyss.png"
    baseline = OUT / "Baseline.png"
    shutil.copyfile(source, baseline)
    assert (
        hashlib.sha256(source.read_bytes()).digest()
        == hashlib.sha256(baseline.read_bytes()).digest()
    )
    label(60, 46, "AETHERMECHA    /    REFLUX CITY    /    UPPER LINE", 25, ice, True)
    label(60, 96, "Into the Abyss", 58)
    label(
        3364, 53, "FRAME 408     /     00:00:17     /     24 FPS", 25, ice, True, True
    )
    label(3364, 108, "Still study     /     Undercurrent", 35, grey, False, True)
    for x, title, sub, w, f in [
        (60, "Original portrait", "54829fbd    /    28 mm", 1000, baseline),
        (1092, "Refined portrait", "28 mm    /    4:5", 1000, OUT / "Portrait.png"),
        (2124, "Episode framing", "19.5 mm    /    16:9", 1240, OUT / "Wide.png"),
    ]:
        label(x, 193, title, 35)
        label(x + w, 202, sub, 23, grey, True, True)
        place(f, x, 250, 1250 if w == 1000 else 697)
    label(2124, 990, "COMPOSITION REFERENCES", 22, ice, True)
    for i, desc, n in [
        (1, "Foreground", 0),
        (2, "Rail and vapor", 1),
        (3, "Display spill", 2),
    ]:
        p = Path.home() / f"Pictures/AetherMecha/ref{i}.png"
        x = 2124 + 422 * n
        place(p, x, 1044, 392)
        label(x, 1469, f"{i:02d}", 22, ice, True)
        label(x + 52, 1467, desc, 25, grey)
    page.save(OUT / "Comparison.jpg", quality=97, subsampling=0)


if __name__ == "__main__":
    review()
