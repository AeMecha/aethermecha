"""Paint water paths from the folded eaves, repairs at the three service unions and a fired enamel nameplate."""

from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent / "Source"
w, h = 2048, 2048
x = np.linspace(-18.5, 18.5, w, dtype="f")[None, :]
z = np.linspace(21, -3, h, dtype="f")[:, None]
water = np.zeros((h, w), "f")
wear = water.copy()
oil = water.copy()
rng = np.random.default_rng(404)
for cx, zz in [(-13.4, 8.6), (-4.6, 8.6), (4.2, 8.6), (13.0, 8.6), (-4.6, 14.5), (4.2, 14.18)]:
    for k in range(9):
        xx = cx - 4 + k + rng.uniform(-0.10, 0.10)
        d = np.maximum(0, zz - z)
        line = x - xx - 0.021 * np.sin(2.4 * d + xx)
        water += (
            np.exp(-(line**2) / (0.012 + 0.027 * d))
            * np.exp(-d / rng.uniform(1.0, 3.7))
            * (z < zz)
            * rng.uniform(0.30, 0.75)
        )
for xx, zz, wx, hz in [
    (-11.0, 17.05, 0.83, 0.40),
    (-12.05, 13.1, 0.44, 0.34),
    (17.5, 1.0, 0.23, 1.03),
    (12.2, 1.5, 0.43, 0.16),
    (-3.3, 8.22, 0.63, 0.16),
]:
    d = ((x - xx) / wx) ** 2 + ((z - zz) / hz) ** 2
    wear += np.exp(-d * 1.8)
    oil += np.exp(-(((x - xx) / (0.55 * wx)) ** 2 + ((z - zz + 0.65) / 1.36) ** 2))
# The fan bearings, split scroll plate and junction box leave different runoff tracks.
for cx, cz, r in [(-12.05, 14.48, 0.145), (-9.47, 13.90, 0.23), (-0.2, 5.82, 0.35)]:
    d = cz - z
    for ix in (-1, 1):
        line = x - cx - ix * r * 0.86
        oil += 0.69 * np.exp(-(line**2) / 0.0022 - np.maximum(d, 0) / 0.44) * (d > 0)
        wear += 0.77 * np.exp(-(((x - cx - ix * r * 0.93) / 0.044) ** 2) - ((z - cz) / 0.19) ** 2)
for j in range(27, 126, 6):
    a = 2 * np.pi * j / 128
    r = 1.47 + 0.72 * j / 128
    cx = -12.05 + r * np.sin(a)
    cz = 14.48 + r * np.cos(a)
    u0 = int((cx + 18.5) * (w - 1) / 37)
    v0 = int((21 - cz) * (h - 1) / 24)
    region = np.s_[v0 - 12 : v0 + 106, u0 - 13 : u0 + 15]
    d = cz - z[region[0]]
    line = x[:, region[1]] - cx
    water[region] += np.exp(-(line**2) / 0.003 - d**2 / 0.12) * (d > 0) * 0.81
    wear[region] += np.exp(-(line**2) / 0.005 - d**2 / 0.006) * 0.88
img = np.stack([water, wear, oil], axis=2).clip(0, 1)
Image.fromarray((img * 255 + 0.5).astype("uint8")).save(HERE / "T_C04_Maintenance.png")
im = Image.new("RGB", (2048, 336), (31, 57, 60))
d = ImageDraw.Draw(im)


def font(size):
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)


d.rounded_rectangle((17, 16, 2030, 320), radius=10, outline=(148, 157, 148), width=5)
d.rectangle((25, 24, 410, 312), fill=(155, 101, 48))
d.text((43, 11), "04", font=font(247), fill=(234, 209, 159), stroke_width=0)
d.text((446, 29), "CONDENSER WORKS", font=font(126), fill=(208, 212, 185))
d.line((455, 207, 1987, 207), fill=(141, 154, 138), width=3)
d.text(
    (454, 218),
    "AIR RETURN    /    UPPER LINE     •     SERVICE GALLERY",
    font=font(42),
    fill=(158, 180, 168),
)
im.resize((2048, 512), Image.Resampling.LANCZOS).save(HERE / "T_C04_EnamelSign.png")
