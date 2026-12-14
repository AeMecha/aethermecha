from review import *


def hair():
    board = Image.new("RGB", (1920, 1180), (7, 12, 19))
    d = ImageDraw.Draw(board)
    for j, key in enumerate(["NeutralTest", "GroomTest"]):
        for i in range(4):
            img = Image.fromarray(develop((key, i)))
            img = img.crop((240, 0, 720, 540))
            board.paste(img, (480 * i, 590 * j + 38))
            d.text(
                (480 * i + 18, 590 * j + 10),
                key[:-4].upper()
                + "   /   "
                + ["FRONT", "THREE QUARTER", "PROFILE", "REAR"][i],
                fill="#d8e7ef",
            )
    board.save(out / "Jay.png")
    board.resize((1080, 664)).save(raw / "Jay.jpg", quality=95)


if __name__ == "__main__":
    hair()


def pairs(part, seconds):
    previous = raw.parent / "Performance"
    board = Image.new("RGB", (1920, len(seconds) * 560 + 48), (9, 14, 19))
    draw = ImageDraw.Draw(board)
    for j, desc in enumerate(
        ("ORIGINAL     /     68a4a53f", "REVISION     /     24 FPS")
    ):
        draw.text((j * 960 + 16, 15), desc + "      " + part.upper(), fill="#bce4fb")
        for i, x in enumerate(seconds):
            k = round(24 * x)
            p = (previous if not j else raw) / (part + "Review") / f"{k:06}.exr"
            frame = Image.fromarray(
                texture(print_frame(read(p)[0], 0.85, 2 / 3), k)
            ).resize((956, 538), Image.Resampling.LANCZOS)
            board.paste(frame, (j * 960, 48 + i * 560))
            draw.text(
                (j * 960 + 12, 586 + i * 560),
                f"{k}   /   {k / 24:.2f} s",
                fill="#8cc0de",
            )
    board.save(out / (part + "_compare.jpg"), quality=95)
