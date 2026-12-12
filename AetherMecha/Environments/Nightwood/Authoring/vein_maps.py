"""Broaden the authored subdermal masks into an emissive core and soft falloff."""
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

project = Path(__file__).resolve().parents[3]
sources = project / 'Characters/Lhaeira/Textures'
output = Path(__file__).resolve().parents[1] / 'Source/Woodland'
for slot, width in [('Face', 3), ('Body', 5)]:
    mask = np.asarray(Image.open(sources / (slot + 'Veins.png')).convert('RGB'))[:, :, 0] / 213.
    core = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (width, width)))**1.16
    spill = cv2.GaussianBlur(core, (0, 0), 1.8 if slot == 'Face' else 2.6)
    light = np.clip(core[:, :, None] * [0.84, .18, .009] + spill[:, :, None] * [.14, .027, .002], 0,
                    1)
    encoded = np.where(light <= .0031308, 12.92 * light, 1.055 * np.power(light, 1 / 2.4) - .055)
    Image.fromarray(np.uint8(encoded * 255 + .5)).save(output / ('Midnight' + slot + 'Veins.png'))

# Use the separate iris atlas. Keep its pupil aperture and outer limbus dark.
iris = np.asarray(Image.open(sources / 'Iris.png').convert('RGBA')) / 255.
h, w = iris.shape[:2]
y, x = np.mgrid[:h, :w]
dx = ((x % (w // 2)) - 255.5) / 118.
dy = (y - 253.) / 133.
radius = np.hypot(dx, dy)
angle = np.arctan2(dy, dx)
aperture = np.clip((np.hypot(dx / 0.30, dy / 0.39) - 1.) / .37, 0, 1)
limbus = np.clip((1. - radius) / .20, 0, 1)
fibres = .84 + .09 * np.sin(angle * 41. + radius * 8.) + .07 * np.cos(angle * 73. - radius * 6.)
rays = (.23 + .52 * iris[:, :, 0] + .17 * np.clip(dy, 0, 1)) * fibres
mask = aperture * limbus * iris[:, :, 3] * (rays + .22 * np.exp(-((radius - .60) / .095)**2))
light = np.clip(mask[:, :, None] * [1., .004, .014], 0, 1)
encoded = np.where(light <= .0031308, 12.92 * light, 1.055 * np.power(light, 1 / 2.4) - .055)
Image.fromarray(np.uint8(encoded * 255 + .5)).save(output / 'MidnightIrisGlow.png')
