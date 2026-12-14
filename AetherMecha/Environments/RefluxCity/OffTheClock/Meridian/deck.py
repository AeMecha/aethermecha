"""Console states paired with independent physical keystrokes at film rate."""

states = {
    0: "ConsoleIdle",
    28: "Console",
    151: "Shelf",
    187: "Record",
    192: "Cue",
    196: "Play",
    204: "Meter",
    215: "Console",
    499: "ConsoleIdle",
    564: "Console",
    613: "ConsoleIdle",
    626: "Console",
    637: "ConsoleIdle",
    670: "Console",
    771: "ConsoleIdle",
    869: "Console",
}
screens = list(dict.fromkeys(states.values()))


def cards():
    from PIL import Image, ImageFont, ImageDraw
    from stereo import pcm
    import numpy as np

    y = pcm("Warehouse*")
    bank = np.array([np.sqrt(np.mean(a**2)) for a in np.array_split(y, 236)])
    for n in screens[2:]:
        active = n in ("Play", "Meter")
        select = n != "Shelf"
        bg = "#071922"
        blue = "#61d0c5"
        white = "#c6f1ec"
        amber = "#ffb473"
        line = "#38717a"
        page = Image.new("RGB", (1920, 994), bg)
        d = ImageDraw.Draw(page)

        def text(x, y, s, f=38, c=white):
            d.text((x, y), s, font=ImageFont.truetype("DejaVuSansMono.ttf", f), fill=c)

        d.rectangle((18, 18, 1901, 975), outline=line, width=3)
        d.rectangle((52, 46, 1190, 148), fill="#103845")
        text(77, 59, "LOCAL   /   AUDIO DECK", 62)
        text(1345, 66, "OUTPUT   02", 54, blue)
        text(76, 209, "01    /    EVENING", 42, blue)
        text(1330, 210, "STEREO    48 kHz", 42, blue)
        d.rectangle(
            (58, 304, 1862, 468),
            fill="#19505a" if select else "#0a2731",
            outline=blue if select else line,
            width=3,
        )
        text(99, 330, "Warehouse Hypnosis", 84)
        text(1524, 342, "03:27", 65)
        for j, rms in enumerate(bank):
            x = 81 + 7.4 * j
            a = 4 + 320 * rms
            d.line((x, 618 - a, x, 618 + a), fill=(blue if select else line), width=4)
        text(
            82,
            763,
            "▶  PLAYING"
            if active
            else {"Shelf": "BROWSE", "Record": "SELECTED", "Cue": "READY"}[n],
            54,
            amber,
        )
        text(631, 773, "NEARFIELD   /   DESK", 41)
        for i in range(18):
            for a, b in enumerate(
                (10, 8) if n == "Play" else (14, 13) if active else (0, 0)
            ):
                x = 1433 + i * 22
                h = 767 + 31 * a
                d.rectangle(
                    (x, h, x + 15, h + 20),
                    fill=amber if i >= 12 and i < b else blue if i < b else line,
                )
        d.line((61, 866, 1860, 866), fill=line, width=4)
        text(
            83,
            893,
            "[G] SELECT     [H] CUE     [I] PLAY     [L] RETURN TO RUBY",
            46,
            blue,
        )
        page.save("Source/T_" + n + ".png")


if __name__ == "__main__":
    cards()
