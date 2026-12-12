"""Fit a smooth support surface to the skin surrounding the lips, in bind space."""
from pathlib import Path
import sys
import numpy as np
from scipy.ndimage import distance_transform_edt
from PIL import Image

root = Path(__file__).resolve().parents[1]
cache = Path(sys.argv[1])
data = np.load(cache / 'FaceSkin.npz')
v, tr, uv = data['v'], data['tr'], data['uv']
# Use the actual front surface on either side, above and below the lips.
p = v[np.unique(tr)]
x, y, z = p.T
z0 = 1.4215
shell = (abs(x) < .056) & (abs(z - z0) < .030) & (y < -.062)
shell &= ((x / .021)**2 + ((z - z0) / .0085)**2 > 1.)
p = np.unique(p[shell].round(6), axis=0)
x, y, z = p.T
X, Z = x / .040, (z - z0) / .022
A = np.column_stack((np.ones_like(x), X, Z, X * X, X * Z, Z * Z, X * X * Z, Z**3))
weight = np.exp(-.38 * X * X - .34 * Z * Z)
for iteration in range(5):
    fit = np.linalg.lstsq(A * weight[:, None], y * weight, rcond=None)[0]
    residual = np.abs(y - A @ fit)
    weight = np.exp(-.38 * X * X - .34 * Z * Z) * np.minimum(1., .002 / np.maximum(residual, 1.e-6))
n = 1024
skin = Image.open(root.parents[1] / 'Characters/Lhaeira/Textures/Face.png').convert('RGB')
albedo = np.asarray(skin.resize((n, n), Image.Resampling.BOX), dtype=float) / 255.
image = np.full((n, n, 4), (128, 255, 128, 0), np.uint8)
valid = np.zeros((n, n), bool)
for ids, face_uv in zip(tr, uv):
    pos = v[ids]
    if pos[:, 1].min() > -.057 or pos[:, 0].min() > .053 or pos[:, 0].max(
    ) < -.053 or pos[:, 2].min() > 1.454 or pos[:, 2].max() < 1.389:
        continue
    xy = face_uv * [n, -n] + [-.5, n - .5]
    lo = np.maximum(np.floor(xy.min(0)).astype(int), 0)
    hi = np.minimum(np.ceil(xy.max(0)).astype(int), n - 1)
    M = (xy[1:] - xy[0]).T
    if abs(np.linalg.det(M)) < 1e-6: continue
    jj, ii = np.mgrid[lo[1]:hi[1] + 1, lo[0]:hi[0] + 1]
    bary = (np.stack((ii, jj), axis=-1) - xy[0]) @ np.linalg.inv(M).T
    active = (bary.min(axis=2) >= -1e-5) & (bary.sum(axis=2) <= 1.00001)
    if not np.any(active): continue
    x, y, z = (pos[0] + bary[active] @ (pos[1:] - pos[0])).T
    X, Z = x / .040, (z - z0) / .022
    dx = (fit[1] + 2 * fit[3] * X + fit[4] * Z + 2 * fit[6] * X * Z) / .040
    dz = (fit[2] + fit[4] * X + 2 * fit[5] * Z + fit[6] * X * X + 3 * fit[7] * Z * Z) / .022
    normals = np.stack((dx, np.ones_like(dx), dz), axis=1)
    normals /= np.linalg.norm(normals, axis=1, keepdims=True)
    r = np.hypot(x / .024, (z - z0) / .010)
    t = np.clip((1.98 - r) / 1.18, 0, 1)
    w = t * t * (3 - 2 * t) * np.clip((-.061 - y) / .011, 0, 1)
    yy, xx = jj[active], ii[active]
    # Preserve the vermilion and the rounded central lip. The dark radial
    # folds outside that border get the full soft normal.
    texel = albedo[yy, xx]
    stain = np.clip(((texel[:, 0] - texel[:, 1]) - .19) / .25, 0, 1)
    stain = stain * stain * (3. - 2. * stain)
    central = np.exp(-(abs(x) / .019)**6)
    body = np.exp(-((z - z0) / .0035)**2) * central
    w *= .95 - .52 * stain - .22 * body
    image[yy, xx, :3] = np.rint((normals * .5 + .5) * 255).astype('uint8')
    image[yy, xx, 3] = np.rint(w * 255).astype('uint8')
    valid[yy, xx] = True
dist, nearest = distance_transform_edt(~valid, return_indices=True)
pad = (dist > 0) & (dist < 3.5)
image[pad] = image[nearest[0][pad], nearest[1][pad]]
assert image[:, :, 3].max() > 240 and np.count_nonzero(image[:, :, 3]) > 10000
Image.fromarray(image).save(root / 'Source/Woodland/PerioralShading.png')
print('MOUTH_SHADING_MASK', np.count_nonzero(image[:, :, 3]), len(p), fit)
