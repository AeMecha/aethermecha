"""Compare the original and revised, decoded Lock Nine prints at matching timecodes."""

from pathlib import Path
import re
from PIL import Image, ImageDraw, ImageFont
from develop import MOVIE, PREVIOUS, BASE, PRINT, OUT, frames, stamp
import json
import sys
import numpy as np

REVIEWS = {
    "Exchange": [
        (54, "The running crowd"),
        (134, "The first glimpse"),
        (312, "Making way"),
        (918, "Last light in the hall"),
    ],
    "Refuge": [
        (1134, "The shutter closes"),
        (1161, "Emergency circuit"),
        (1350, "At the grille"),
        (1512, "The handoff"),
    ],
}
FONT = Path("/usr/share/fonts/truetype")
MONO = ImageFont.truetype(str(FONT / "dm-mono/DMMono-Regular.ttf"), 20)
BODY = ImageFont.truetype(str(FONT / "space-grotesk/SpaceGrotesk-Medium.ttf"), 31)


def compare(name, pairs, proof=False):
    selected = [f for f, _ in pairs]
    assert sorted(selected) == selected
    w, h = 800, 450
    d = Image.new("RGB", (2 * w + 98, 137 + len(pairs) * (h + 56)), "#081017")
    draw = ImageDraw.Draw(d)
    draw.text(
        (40, 20),
        "AETHERMECHA    /    LOCK NINE     +     " + name.upper(),
        font=MONO,
        fill="#89bfd0",
    )
    draw.text(
        (2 * w + 56, 20),
        "24 FPS    /    MM:SS:FF",
        anchor="ra",
        font=MONO,
        fill="#89bfd0",
    )
    for j, movie in enumerate((PREVIOUS, MOVIE)):
        x = 40 + j * (w + 18)
        draw.text((x, 60), ("Original", "Nightglass")[j], font=BODY, fill="#e2edf0")
        if proof and j == 1:
            views = [
                Image.open(PRINT / f"{f:06}.png").resize(
                    (w, h), Image.Resampling.LANCZOS
                )
                for f in selected
            ]
        else:
            views = list(frames(movie, w, selected))
        assert len(views) == len(pairs)
        for r, (img, (f, desc)) in enumerate(zip(views, pairs)):
            y = 119 + r * (h + 56)
            d.paste(img, (x, y))
            if not j:
                draw.text(
                    (x, y + h + 10),
                    f"{stamp(f)}      {desc}",
                    font=MONO,
                    fill="#a2c7d1",
                )
    d.save((BASE if proof else OUT) / f"{name}.jpg", quality=96, subsampling=0)


def cut_checks():
    # Verify pictures against the fresh 1080p renders on both sides of every cut.
    data = json.loads((OUT / "Playback.json").read_text())
    cuts = [r[0] for r in data["camera_changes"]]
    assert len(cuts) == 49
    warn = set()
    for path in BASE.glob("Exchange*.log"):
        warn |= {
            int(k)
            for k in re.findall(
                r"from frame -?\d+ to (\d+)\)",
                path.read_text(errors="replace"),
            )
        }
    selected = sorted(
        {
            i + j
            for i in (set(cuts) | warn | {1144, 1149, 1154, 1166, 1704})
            for j in (-1, 0, 1)
            if 0 <= i + j < 1705
        }
    )
    w = 640
    error = {}
    for f, pic in zip(selected, frames(MOVIE, w, selected), strict=True):
        with Image.open(PRINT / f"{f:06}.png") as original:
            b = original.resize(pic.size, Image.Resampling.LANCZOS)
        error[f] = round(
            float(np.abs(np.asarray(b, dtype="int16") - np.asarray(pic)).mean()), 3
        )
    assert max(error.values()) < 5, error
    stats = {
        "cuts": len(cuts),
        "inspected_frames": len(selected),
        "comparison_width": w,
        "max_mean_code_error": max(error.values()),
        "mrq_preroll_frames": sorted(warn),
    }
    print(stats)
    for k in ["Exchange", "Refuge"]:
        compare(k, REVIEWS[k])
    data["cut_checks"] = stats
    (OUT / "Playback.json").write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    if "proof" in sys.argv:
        for k in REVIEWS:
            early = [p for p in REVIEWS[k] if (PRINT / f"{p[0]:06}.png").exists()]
            if early:
                compare(k, early, True)
    else:
        cut_checks()
