"""Static prop typography for scale and spill tests. No interactive or timed assets."""

from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

root = Path(__file__).parent / "Source"


def card(name, rig=False):
    im = Image.new("RGB", (1920, 994), "#061722")
    d = ImageDraw.Draw(im)

    def text(x, y, value, size=32, fill="#a0e7df"):
        d.text(
            (x, y),
            value,
            font=ImageFont.truetype(
                "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", size
            ),
            fill=fill,
        )

    mint = "#59d3c5"
    light = "#d4f4ec"
    amber = "#ffad65"
    d.rectangle((18, 18, 1900, 977), outline="#396570", width=3)
    d.rectangle((46, 44, 1290, 142), fill="#103845")
    text(
        72,
        57,
        "RAIL SALVAGE   /   BENCH  02" if rig else "THE RUBY   /   SERVICE DESK",
        57,
        light,
    )
    text(1375, 56, "LOCAL   /   DRIVE" if rig else "REMOTE   /   READ", 42, mint)
    text(1375, 113, "BUS  01   -   IDLE" if rig else "SESSION   00:00:18", 32)
    text(
        63,
        189,
        "HUB REDUCTION   /   TRAVEL"
        if rig
        else "PROJECTION    /    CONTROLLER  04     /    ARCHIVE",
        41,
    )
    for y in (265, 355, 884):
        d.line((64, y, 1840, y), fill="#397380", width=4)
    text(
        64,
        286,
        "CHANNEL         ASSEMBLY             HOME         RUNOUT"
        if rig
        else "TIME            SERVICE           EVENT                LINK",
        38,
        mint,
    )
    rows = (
        [
            "01             PORT  /  A           8.1          0.38",
            "02             PORT  /  B           8.3          0.42",
            "03             STBD  /  A           8.0          0.51",
            "04             STBD  /  B           8.4          0.68",
            "05             REAR  /  A           7.9          0.71",
            "06             REAR  /  B           7.9          0.63",
        ]
        if rig
        else [
            "01:18:03.188    show.clock        sync                 OK",
            "01:18:03.202    ruby.holo04       frame ack            OK",
            "01:18:03.244    ruby.holo04       frame ack            OK",
            "01:18:03.286    ruby.holo04       frame ack            OK",
            "01:18:03.328    ruby.holo04       no response          --",
            "01:18:03.402    supply.bus        power loss           --",
            "01:18:03.405    archive           end of journal       --",
        ]
    )
    for i, line in enumerate(rows):
        if i == 4:
            d.rectangle((54, 377 + 68 * i, 1540, 440 + 68 * i), fill="#174654")
        text(65, 381 + i * 68, line, 39, amber if i == 5 else light)
    for i in range(25):
        y = 396 + i * 18
        d.line(
            (1600, y, 1600 + (35 + 41 * (i % 3) + i * 2 if rig or i < 16 else 6), y),
            fill=mint if i < 16 else amber,
            width=10,
        )
    text(
        63,
        906,
        "R.   /   AXLE  2      RECHECK AFTER PRELOAD"
        if rig
        else "relay.ruby   /   12 ms       [ 04 : 04 ]       HISTORY ONLY",
        34,
    )
    im.save(root / ("T_" + name + ".png"))


card("Console")
card("Bench", True)
