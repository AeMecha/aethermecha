"""Author repeating, independent scales of smoke density for the moving gray veil."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

rng = np.random.default_rng(9754)
y, x = np.mgrid[:256, :256] / 256.


def noise(size):
    lattice = rng.uniform(-1, 1, (size, size))
    return map_coordinates(lattice, [y * size, x * size], order=3, mode='grid-wrap')


channels = []
for coarse in (5, 7, 11):
    values = noise(coarse) + .45 * noise(2 * coarse) + .20 * noise(4 * coarse) + .08 * noise(
        8 * coarse)
    channels.append(np.clip(.5 + .205 * values, 0, 1))
out = Path(__file__).resolve().parents[1] / 'Source/Woodland/VeilTurbulence.png'
Image.fromarray(np.uint8(np.stack(channels, axis=2) * 255 + .5)).save(out)
