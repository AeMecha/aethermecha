"""Bake a seamless twill with charcoal warp and irregular taupe picks for the scarf."""
from pathlib import Path
import numpy as np
from PIL import Image


def bake_scarf(directory):
    n = 1024
    rng = np.random.default_rng(412)
    y, x = np.mgrid[:n, :n] / n

    def slub(k):
        coarse = rng.integers(0, 255, (k, k), dtype=np.uint8)
        tiled = Image.fromarray(np.tile(coarse, (3, 3)))
        smooth = tiled.resize((3 * n, 3 * n), Image.Resampling.BICUBIC)
        return (np.asarray(smooth)[n:2 * n, n:2 * n].astype(float) - 127.) / 127.

    large, fine = slub(12), slub(86)
    warp = 76 * x + .14 * np.sin(2 * np.pi * (5 * y + 2 * x)) + .07 * large
    pick = 80 * y + .15 * np.sin(2 * np.pi * (3 * x - y)) + .08 * large
    wi, pi = np.floor(warp).astype(int), np.floor(pick).astype(int)
    # Reverse the twill direction at each chevron. Interleaved warp and weft
    # interrupt even the light picks, the way the bands do in Jay's portrait.
    direction = np.where((wi // 19) % 2 == 0, 1, -1)
    over = ((direction * wi + pi) % 4) < 2
    wc = np.maximum(0, np.sin(np.pi * (warp % 1)))**.62
    pc = np.maximum(0, np.sin(np.pi * (pick % 1)))**.62
    thread = np.where(over, .76 * wc + .24 * pc, .79 * pc + .21 * wc)

    def band(center, width, soft=.012):
        distance = np.abs((y + .0025 * large - center + .5) % 1 - .5)
        return np.clip((width / 2 - distance) / soft + .5, 0, 1)

    taupe = (.79 * band(.32, .167) + .73 * band(.465, .026, .006) + .49 * band(.708, .062, .009) +
             .53 * band(.782, .021, .006))
    flecks = rng.uniform(.52, 1.22, 80)[pi % 80]
    warp_yarn = rng.uniform(.78, 1.24, 76)[wi % 76]
    heather = 2.6 * large + 2.5 * fine + 2.1 * np.sin(2 * np.pi * (warp * 3 - pick))
    color = (np.array([27., 25., 25.]) + (5.5 * thread + heather)[:, :, None] +
             (taupe * np.where(over, .23 * warp_yarn, flecks) *
              (.32 + .68 * thread))[:, :, None] * np.array([85., 73., 62.]))
    Image.fromarray(np.uint8(np.clip(color, 0, 255))).save(directory / 'Scarf.png')
    relief = thread + .12 * fine
    dx = (np.roll(relief, 1, 1) - np.roll(relief, -1, 1)) * .79
    dy = (np.roll(relief, -1, 0) - np.roll(relief, 1, 0)) * .79
    normal = np.stack((dx, dy, np.ones_like(dx)), axis=-1)
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    Image.fromarray(np.uint8(np.rint(
        (normal * .5 + .5) * 255))).save(directory / 'Scarf_Normal.png')


if __name__ == '__main__':
    bake_scarf(Path(__file__).resolve().parents[1] / 'Textures')
