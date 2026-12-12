"""Bake the working Jay face maps and tileable garment colour into portable PNGs."""
from pathlib import Path
import shutil
import numpy as np
from PIL import Image, ImageFilter

root = Path(__file__).resolve().parents[1]
out = root / 'Textures'
perf = root / 'Base/JayUV'
for name in [
        'FaceAdult', 'Face', 'Neck', 'Brow', 'EyeLight', 'EyeRim', 'Iris', 'Lashes', 'Liner',
        'Mouth', 'Sclera', 'Hair'
]:
    if name == 'Face': continue
    im = Image.open(perf / f'T_Jay_{name}.png').convert('RGBA')
    if name == 'FaceAdult':
        # Blend the two facial passes to retain his mature eyelids, jaw and clean skin.
        im = Image.blend(Image.open(perf / 'T_Jay_Face.png').convert('RGBA'), im, .60)
    if name == 'Brow':
        im.putalpha(im.getchannel('A').filter(ImageFilter.MaxFilter(3)))
    im.save(out / (name + '.png'))
n = 768
rng = np.random.default_rng(91203)
y, x = np.mgrid[:n, :n] / n


def field(k):
    values = rng.normal(128, 28, (k, k)).clip(0, 255).astype('uint8')
    tiled = np.tile(values, (3, 3))
    img = Image.fromarray(tiled).resize((3 * n, 3 * n), Image.Resampling.BICUBIC)
    return (np.asarray(img)[n:2 * n, n:2 * n].astype(float) - 128) / 28


broad = field(12)
medium = field(55)
small = field(192)
noise = rng.normal(0, 1, (n, n))
s = np.sin
pi = np.pi
for name, col in {
        'Shell': (58, 47, 40),
        'Lapel': (47, 39, 34),
        'TrouserWeave': (59, 57, 54),
        'GloveHide': (41, 35, 34),
        'BootHide': (55, 43, 35),
        'Sole': (36, 33, 32),
        'Webbing': (47, 44, 41),
        'Knit': (36, 34, 34),
        'Shirt': (34, 33, 33),
        'Binding': (65, 55, 47),
        'Metal': (48, 46, 44),
        'Rivets': (135, 127, 114)
}.items():
    fib = (1.5 * s(2 * pi * (x * 120 + y * 83)) + 2 * s(2 * pi * (y * 160)))
    variation = 3 * broad + 1.8 * medium + 1.1 * small + noise + fib
    if name in ['Metal', 'Rivets']: variation = 2 * medium + noise + 2 * s(2 * pi * y * 170)
    if name in ['BootHide', 'GloveHide', 'Shell', 'Lapel']:
        variation = 4 * broad + 2.5 * medium + 1.5 * small + noise + fib * .25
    if name == 'Knit':
        phase = 2 * pi * (x * 28 + .15 * s(2 * pi * y * 48))
        variation = 4 * np.cos(phase) + 3 * np.cos(
            phase * 2) + 4 * np.cos(2 * pi * y * 48 + 2.3 * np.cos(phase)) + 1.2 * small
    if name == 'Webbing':
        variation = 2 * s(2 * pi * y * 118) + 3 * s(2 * pi *
                                                    (x * 90 + 2 * s(2 * pi * y * 45))) + 2 * medium
    Image.fromarray(np.uint8(np.clip(np.asarray(col) + variation[:, :, None], 0,
                                     255))).save(out / (name + '.png'))
# Reuse the original Jay trouser UV layout, which carries the tailored creases and pocket stitching.
tr = np.asarray(Image.open(perf / 'T_Jay_ShiftTwill.png').convert('RGB'), dtype=float)
Image.fromarray(np.uint8(np.clip(tr * 1.11 + [1, 0, -1], 0, 255))).save(out / 'TrouserWeave.png')
# Longitudinal pigment for the fine locks, without a transverse highlight painted across the head.
strand = 4 * np.cos(x * 2 * pi * 70 + 3 * s(2 * pi * y)) + 2 * np.cos(
    2 * pi * (200 * x + 1.4 * y)) + 1.4 * medium
tone = 4 + 8 * (1 - (2 * x - 1)**2) + 2 * np.cos(2 * pi * y)
Image.fromarray(np.uint8(np.clip(np.array([26, 19, 16]) + (tone + strand)[:, :, None], 0,
                                 255))).save(out / 'Lock.png')
for name in ['Knit', 'Shell', 'Lapel', 'BootHide', 'GloveHide', 'Webbing']:
    if name == 'Knit':
        phase = 2 * pi * (x * 28 + .16 * s(2 * pi * y * 48))
        height = .72 * np.cos(phase) + .32 * np.cos(2 * pi * y * 48 + 2.3 * np.cos(phase))
        strength = 2.
    else:
        height = .58 * medium + .32 * small + .17 * noise
        strength = .28
    nx = -(np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) * strength
    ny = (np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)) * strength
    normal = np.stack([nx, ny, np.ones_like(nx)], axis=-1)
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    Image.fromarray(np.uint8(np.rint((normal * .5 + .5) * 255))).save(out / (name + '_Normal.png'))
# Deepen the brows and break up the scarf stripes into yarn-scale warp and weft.
im = Image.open(out / 'Brow.png').convert('RGBA')
alpha = np.asarray(im.getchannel('A'))
ink = np.zeros_like(alpha)
for i in range(alpha.shape[1]):
    ids = np.flatnonzero(alpha[:, i] > 8)
    if not len(ids): continue
    center = (ids[0] + ids[-1]) * .5
    ink[:, i] = np.interp((np.arange(len(ink)) - center) / 1.65 + center,
                          np.arange(len(ink)),
                          alpha[:, i],
                          left=0,
                          right=0).astype(np.uint8)
im = Image.new('RGBA', im.size, (36, 26, 22, 255))
im.putalpha(Image.fromarray(ink))
im.save(out / 'Brow.png')
from woven_wool import bake_scarf

bake_scarf(out)
