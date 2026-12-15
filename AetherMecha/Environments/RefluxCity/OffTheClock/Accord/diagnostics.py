from compare import r, out
from PIL import Image, ImageDraw, ImageFont

font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)


def chart(name, box, frames, root=out):
    x, y, x2, y2 = box
    w = x2 - x
    h = y2 - y
    chart = Image.new("RGB", (w * 2 + 10, (h + 38) * len(frames)), (13, 18, 26))
    text = ImageDraw.Draw(chart)
    for i, key in enumerate(frames):
        for j, folder in enumerate(["Aside", "Accord"]):
            r.raw = r.raw.parent / folder
            img = Image.fromarray(r.develop(("WorkshopReaction", key), True))
            left = j * (w + 10)
            top = i * (h + 38)
            text.text(
                (left + 12, top + 5),
                f"{'A    5358e11a' if not j else 'B    Accord'}     /     {key:03d}",
                font=font,
                fill="#c9deed",
            )
            chart.paste(img.crop(box), (left, top + 38))
    chart.save(root / (name + ".png"))


if __name__ == "__main__":
    chart("Face", (475, 0, 1190, 643), [510, 520, 540, 552])
    chart("Sleeve", (273, 538, 1373, 1080), [512, 525, 531, 548])
