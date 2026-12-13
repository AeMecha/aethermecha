"""A matching pair of complete film gates plus three references and two 1:1 crops."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from finish import OUT


def review():
    page = Image.new("RGB", (3384, 1928), "#070e16")
    paint = ImageDraw.Draw(page)
    ice, white, grey = "#88dce8", "#f2f6f9", "#a2b8c6"

    def label(x, y, text, hue=white, sz=28, mono=False, align="lt"):
        f = "dm-mono/DMMono-Regular" if mono else "space-grotesk/SpaceGrotesk-Medium"
        face = ImageFont.truetype("/usr/share/fonts/truetype/" + f + ".ttf", sz)
        paint.text((x, y), text, font=face, fill=hue, anchor=align)

    def place(img, x, y, height):
        w = round(height * img.width / img.height)
        page.paste(
            img.convert("RGB").resize((w, height), Image.Resampling.LANCZOS), (x, y)
        )

    label(74, 53, "AETHERMECHA    /    REFLUX CITY    /    UPPER LINE", ice, 24, True)
    label(74, 102, "Into the Abyss    /    Night Market", white, 57)
    label(
        3310,
        53,
        "FRAME 408      /      00:00:17      /      24 FPS",
        ice,
        24,
        True,
        "rt",
    )
    label(3310, 113, "19.5 mm     /     f8     /     53.4° down", grey, 32, False, "rt")
    for x, file, code, title in [
        (
            74,
            OUT.parent / "Undercurrent" / "Wide.png",
            "01",
            "Undercurrent     /     061d31de",
        ),
        (1710, OUT / "Wide.png", "02", "Night Market     /     Habitation study"),
    ]:
        label(x, 215, code, ice, 25, True)
        label(x + 63, 211, title, white, 33)
        with Image.open(file) as im:
            assert im.size == (3840, 2160)
            place(im, x, 271, 900)
    label(74, 1230, "ORIGINAL REFERENCES", ice, 23, True)
    for j, detail in enumerate(["Framing", "Depth", "Display spill"]):
        x = 74 + j * 337
        with Image.open(Path.home() / f"Pictures/AetherMecha/ref{j + 1}.png") as r:
            place(r, x, 1292, 508)
        label(x, 1836, detail, grey, 28)
    with Image.open(OUT / "Wide.png") as im:
        for x, left, top, head, note in [
            (
                1098,
                831,
                1049,
                "MARKET CROSSING",
                "Footbridge between the passenger lines",
            ),
            (
                2225,
                2755,
                199,
                "BATHS AND LODGINGS",
                "Late trading on the east gallery",
            ),
        ]:
            label(x, 1230, head, ice, 23, True)
            label(x + 1085, 1230, "1 : 1", grey, 23, True, "rt")
            page.paste(im.crop((left, top, left + 1085, top + 508)), (x, 1292))
            label(x, 1836, note, grey, 28)
    page.save(OUT / "Comparison.jpg", quality=97, subsampling=0)


if __name__ == "__main__":
    review()
