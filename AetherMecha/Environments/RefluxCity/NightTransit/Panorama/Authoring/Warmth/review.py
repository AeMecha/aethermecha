"""Review the decoded edit and compare it to the original at identical frame indices."""

from pathlib import Path
import json
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from print_cut import ORIGINAL, MOVIE, OUT, RAW, audio_info

PAIRS = [
    (36, "The ride home"),
    (573, "Jay on KiKi"),
    (826, "Ryder listens"),
    (1141, "The last line"),
    (1187, "Through the glass"),
    (1425, "Pressure House 09"),
    (1584, "Night Market"),
]
CUTS = [63, 116, 170, 270, 340, 395, 506, 650, 798, 882, 1098, 1176, 1362, 1506]


def frames(path, w, indices=None):
    h = w * 9 // 16
    vf = ""
    if indices:
        vf = "select=" + "+".join("eq(n\\,%d)" % n for n in indices) + ","
    vf += (
        f"scale={w}:{h}:flags=lanczos:in_color_matrix=bt709:out_range=full,format=rgb24"
    )
    with subprocess.Popen(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-threads",
            "6",
            "-i",
            str(path),
            "-an",
            "-vf",
            vf,
            "-threads",
            "2",
            "-fps_mode",
            "passthrough",
            "-f",
            "rawvideo",
            "-",
        ],
        stdout=subprocess.PIPE,
    ) as p:
        while True:
            data = p.stdout.read(w * h * 3)
            if not data:
                break
            yield Image.frombytes("RGB", (w, h), data)
        assert p.wait() == 0


def stamp(f):
    return f"{f // 1440:02d}:{(f // 24) % 60:02d}:{f % 24:02d}"


def compare():
    w = 960
    sheet = Image.new("RGB", (2 * w + 112, 187 + len(PAIRS) * 616 + 22), "#080f18")
    d = ImageDraw.Draw(sheet)
    fonts = Path("/usr/share/fonts/truetype")

    def line(x, y, s, color="#b5edff", size=23, head=False):
        name = (
            "space-grotesk/SpaceGrotesk-Medium.ttf"
            if head
            else "ibm-plex/IBMPlexMono-Regular.ttf"
        )
        d.text(
            (x, y),
            s,
            font=ImageFont.truetype(str(fonts / name), size),
            fill=color,
            anchor="lt",
        )

    line(48, 34, "AETHERMECHA    /    EPISODE 01     +     NIGHT TRANSIT", size=21)
    line(46, 78, "Warmth Within the Abyss", "#fff8e8", 58, True)
    line(1660, 105, "24 FPS   /   MM:SS:FF", "#7197af", 23)
    for j, (name, path) in enumerate(
        [("01    ORIGINAL", ORIGINAL), ("02    REVISED", MOVIE)]
    ):
        x = 48 + j * (w + 16)
        line(x, 163, name, "#8facbf" if j == 0 else "#ffb975", 22)
        shots = list(frames(path, w, [f for f, _ in PAIRS]))
        assert len(shots) == len(PAIRS)
        for i, ((f, desc), im) in enumerate(zip(PAIRS, shots)):
            y = 215 + i * 616
            sheet.paste(im, (x, y))
            if j == 0:
                line(x, y + 557, stamp(f))
                line(x + 162, y + 554, desc, "#edeae4", 26, True)
    sheet.save(OUT / "Comparison.jpg", quality=96, subsampling=0)


def analyze():
    old = None
    changes = []
    levels = []
    check = Image.new("RGB", (4 * 384, 9 * 216))
    indices = [
        0,
        2,
        37,
        75,
        120,
        157,
        218,
        286,
        343,
        390,
        407,
        470,
        524,
        576,
        676,
        771,
        827,
        903,
        964,
        1010,
        1100,
        1151,
        1175,
        1176,
        1205,
        1274,
        1350,
        1362,
        1425,
        1505,
        1506,
        1540,
        1584,
        1624,
        1663,
        1677,
    ]
    for n, img in enumerate(frames(MOVIE, 384)):
        rgb = np.array(img, dtype=np.float32)
        levels.append(round(float(np.mean(rgb)), 3))
        if old is not None:
            changes.append((round(float(np.abs(rgb - old).mean()), 3), n))
        old = rgb
        if n in indices:
            k = indices.index(n)
            check.paste(img, (k % 4 * 384, k // 4 * 216))
    assert len(levels) == 1680
    check.save(RAW / "Playback.jpg", quality=95)
    packets = audio_info(MOVIE)
    assert packets == audio_info(ORIGINAL)
    review = dict(
        frames=len(levels),
        identical_audio_packets=len(packets),
        cuts=CUTS,
        largest=sorted(changes, reverse=True)[:20],
        near_black=[n for n, v in enumerate(levels) if v < 1],
        duplicates=[i for v, i in changes if v == 0],
        quietest=min(changes),
        off_cut=sorted([c for c in changes if c[1] not in CUTS], reverse=True)[:15],
    )
    print(review, flush=True)
    (RAW / "Playback.json").write_text(json.dumps(review, indent=2))


if __name__ == "__main__":
    analyze()
    compare()
