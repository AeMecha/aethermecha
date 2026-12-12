"""Bake the two skin atlases from the same anatomical field and author tiled costume maps."""
import io, json, os, struct, math
from pathlib import Path
import numpy as np, cv2
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt, gaussian_filter
from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parents[1]
dst = ROOT / 'Textures'
dst.mkdir(exist_ok=True)
work = Path(os.environ.get('LHAEIRA_WORK', '/tmp/lhaeira-build'))
raw = (ROOT / 'Base/HairSample_Female.vrm').read_bytes()
n = struct.unpack_from('<I', raw, 12)[0]
g = json.loads(raw[20:20 + n])
buf = raw[28 + n:]


def read(i):
    v = g['bufferViews'][g['images'][i]['bufferView']]
    off = v.get('byteOffset', 0)
    return Image.open(io.BytesIO(buf[off:off + v['byteLength']])).convert('RGBA')


def save(n, im):
    im.save(dst / (n + '.png'), compress_level=5)


def rgb8(x):
    return np.uint8(np.clip(x, 0, 255))


rng = np.random.default_rng(413)
# Anatomical projection paths in metres. Introduce fine side branches at a diminishing gauge.
paths = [[(.138, 1.498), (.102, 1.48), (.087, 1.466), (.064, 1.455), (.049, 1.451), (.041, 1.444)],
         [(.086, 1.469), (.073, 1.482), (.068, 1.491)],
         [(.070, 1.452), (.080, 1.433), (.066, 1.413), (.047, 1.391), (.034, 1.367), (.055, 1.348),
          (.084, 1.337), (.113, 1.321), (.150, 1.318)],
         [(.034, 1.367), (.023, 1.345), (.036, 1.321), (.041, 1.295), (.057, 1.278)],
         [(.045, 1.307), (.009, 1.288), (.005, 1.268)],
         [(.113, 1.321), (.185, 1.313), (.222, 1.304), (.269, 1.3), (.314, 1.311), (.350, 1.303),
          (.39, 1.297), (.422, 1.3), (.461, 1.305), (.508, 1.298), (.548, 1.304)],
         [(.078, 1.132), (.055, 1.109), (.063, 1.082), (.049, 1.057), (.061, 1.031)],
         [(.105, .865), (.111, .831), (.101, .79), (.113, .754), (.098, .718), (.117, .673),
          (.104, .623)], [(.075, .56), (.080, .527), (.064, .489), (.071, .445), (.056, .418)],
         [(.059, .389), (.072, .356), (.064, .324), (.060, .30)]]


def network(lines, scale):
    coords = []
    radii = []

    def strand(a, b, r):
        count = max(3, int(np.linalg.norm(b - a) / .00030))
        t = np.linspace(0, 1, count)
        v = b - a
        normal = np.array([-v[1], v[0]]) / (np.linalg.norm(v) + 1e-7)
        noise = np.sin(np.pi * t) * np.sin(3 * np.pi * t + rng.random() * 5) * min(
            np.linalg.norm(v) * .08, .0017)
        coords.extend(a + v * t[:, None] + normal * noise[:, None])
        radii.extend(r * (1 - .24 * t))

    for idx, line in enumerate(lines):
        pp = np.asarray(line, dtype=float)
        width = scale * (.76 + .18 * rng.random())
        for j, (a, b) in enumerate(zip(pp, pp[1:])):
            strand(a, b, width)
            v = b - a
            w = np.array([-v[1], v[0]]) * (1 if j % 2 else -1)
            start = a + v * .53
            end = start + .49 * v + .46 * w
            strand(start, end, width * .58)
            if j % 2 == 0: strand(end, end + .28 * v + .12 * w, width * .33)
    return cKDTree(coords), np.array(radii)


left = [
    np.asarray(z) * [-1, 1] + np.array([-.003, 0]) for i, z in enumerate(paths) if i in (0, 2, 3, 5, 7, 9)
]
front = network(paths + left, .00073)
handpaths = []
for sign in (-1, 1):
    for y, tip in [(-.041, .675), (-.021, .688), (-.003, .677), (.014, .665)]:
        handpaths.append([(sign * .492, -.001), (sign * .549, -.009), (sign * .577, (y - .008) * .55),
                          (sign * .605, y + .003), (sign * tip, y)])
    handpaths.append([(sign * .558, -.017), (sign * .587, -.051), (sign * .605, -.084)])
hands = network(handpaths, .00060)


def lookup(tree, loc):
    ds, ids = tree[0].query(loc)
    rad = tree[1][ids]
    return np.exp(-.5 * (ds / rad)**2) * np.clip(rad / .0006, .35, 1)


for name, i in [('Face', 11), ('Body', 15)]:
    arr = read(i).resize((2048, 2048), Image.Resampling.LANCZOS)
    px = np.array(arr).astype(np.float32)
    lum = px[:, :, :3] @ np.array([.27, .54, .19])
    px[:, :, :3] = px[:, :, :3] * [.89, .89, .93] + lum[:, :, None] * .075 + [8, 2, 3]
    if name == 'Body':
        # Remove the sample avatar's printed blue underwear from the skin underneath the fitted costume.
        old = np.asarray(arr).astype(float)
        cool = np.clip((old[:, :, 2] - old[:, :, 0] + 9) / 24, 0, 1)
        px[:, :, :3] = px[:, :, :3] * (1 - cool[:, :, None]) + np.array([232, 195, 187]) * cool[:, :,
                                                                                                None]
    desc = np.load(work / (name + 'Skin.npz'))
    v = desc['v']
    tr = desc['tr']
    uv = desc['uv']
    h, w = px.shape[:2]
    pos = np.zeros((h, w, 3), np.float32)
    valid = np.zeros((h, w), bool)
    for t, uvt in zip(tr, uv):
        xy = uvt * [w, -h] + [-.5, h - .5]
        l = np.maximum(0, np.floor(xy.min(0)).astype(int))
        r = np.minimum([w - 1, h - 1],
                       np.ceil(xy.max(0)).astype(int))
        M = (xy[1:] - xy[0]).T
        if np.any(l > r) or abs(np.linalg.det(M)) < 1e-6: continue
        yy, xx = np.mgrid[l[1]:r[1] + 1, l[0]:r[0] + 1]
        bw = (np.stack([xx, yy], -1) - xy[0]) @ np.linalg.inv(M).T
        hit = (bw.min(2) >= -.0001) & (bw.sum(2) <= 1.0001)
        yy, xx = yy[hit], xx[hit]
        pos[yy, xx] = v[t[0]] + bw[hit] @ (v[t[1:]] - v[t[0]])
        valid[yy, xx] = True
    # UV padding uses the same world-space function on both sides of the face/body boundary.
    dist, ix = distance_transform_edt(~valid, return_indices=True)
    extend = dist < 7
    pp = pos[ix[0][extend], ix[1][extend]]
    x, y, z = pp.T
    mask = np.zeros(len(x))
    for off in range(0, len(x), 120000):
        q = pp[off:off + 120000]
        mask[off:off + len(q)] = lookup(front, q[:, [0, 2]])
    mask *= np.where((abs(x) > .09) & (z > 1.43), 1, np.clip((.028 - y) / .048, 0, 1))
    hp = (abs(x) > .48) & (z > 1.22) & (z < 1.35)
    if hp.any():
        mask[hp] = np.maximum(mask[hp], lookup(hands, pp[hp, :2]) * np.clip((z[hp] - 1.286) / .013, 0, 1))
    if name == 'Face':
        # Subtle wine lip stain and smoky outer-eye color match the portrait in neutral light.
        lip = np.exp(-((x / .020)**4) - ((z - 1.421) / .0033)**2) * np.clip((-y - .063) / .018, 0, 1)
        lid = np.exp(-((abs(x) - .047) / .033)**4 - ((z - 1.493) / .007)**2) * np.clip(
            (-y - .045) / .02, 0, 1)
        cheek = np.exp(-((abs(x) - .054) / .030)**2 - ((z - 1.456) / .012)**2) * np.clip(
            (-y - .038) / .024, 0, 1)
        ear = np.clip((abs(x) - .087) / .024, 0, 1) * np.exp(-((z - 1.479) / .017)**2)
        cartilage = np.clip((abs(x) - .090) / .025, 0, 1) * np.clip(
            (.185 - abs(x)) / .018, 0, 1) * np.exp(-((z - (1.472 + .54 * (abs(x) - .105))) / .0037)**2)
        px[extend, :3] -= ear[:, None] * [4, 33, 26] + cartilage[:, None] * [13, 45, 37]
        px[extend, :3] -= lip[:, None] * [29, 62, 50] + lid[:, None] * [18, 45, 37
                                                                        ] + cheek[:, None] * [0, 11, 6]
    px[extend, :3] = px[extend, :3] * (1 - .43 * mask[:, None]) + np.array([239, 129, 71
                                                                            ]) * .43 * mask[:, None]
    veins = np.zeros((h, w), np.uint8)
    veins[extend] = rgb8(mask * 213)
    save(name, Image.fromarray(rgb8(px)))
    save(name + 'Veins',
         Image.fromarray(np.stack([veins, rgb8(veins * .30), rgb8(veins * .068)], axis=2)))
for label, i in [('Mouth', 0), ('Sclera', 4), ('Eyeliner', 5), ('Lashes', 7), ('Brows', 8),
                 ('EyeLight', 10), ('EyeExtra', 14)]:
    a = np.array(read(i))
    if label in ('Brows', 'Lashes', 'Eyeliner'):
        shade = a[:, :, :3].mean(2)
        a[:, :, :3] = rgb8(np.stack([16 + .29 * shade, 7 + .12 * shade, 15 + .21 * shade], -1))
    save(label, Image.fromarray(a))
a = np.array(read(9))
v = a[:, :, :3].max(2) / 255
mh = (a[:, :, :3].min(2) > 164)
val = np.clip(v, 0, 1)
a[:, :, :3] = rgb8(np.stack([25 + 174 * val**.75, 3 + 28 * val**2, 13 + 41 * val**1.2], -1))
a[mh, :3] = [252, 218, 215]
save('Iris', Image.fromarray(a))
h, w = 1024, 512
Y, X = np.mgrid[0:h, 0:w]
U = X / w
V = Y / h
waves = U + .010 * np.sin(8 * V + .4) + .004 * np.sin(17 * V + 3 * U)
fiber = (.5 + .5 * np.cos(2 * np.pi * (waves * 9 + .10 * np.sin(waves * 21))))**4
gloss = .25 + .75 * np.exp(-((V - .39 - .08 * np.sin(9 * U)) / .24)**2)
grain = rng.normal(0, 1, (h, w)) * .65 + 1.4 * np.sin(2 * np.pi * waves * 83)
save(
    'Hair',
    Image.fromarray(
        rgb8(
            np.stack([
                18 + 30 * fiber + 11 * gloss + grain, 8 + 3 * fiber + 3 * gloss + grain * .4,
                15 + 13 * fiber + 8 * gloss + grain * .6
            ], -1))))
save(
    'BurgundyLock',
    Image.fromarray(
        rgb8(
            np.stack([
                30 + 48 * fiber + 18 * gloss + grain, 8 + 5 * fiber + 3 * gloss + grain * .4,
                20 + 23 * fiber + 10 * gloss + grain * .6
            ], -1))))
# An authored repeat for the brocade. Borders are woven into each panel's local UV.
S = 1024
canvas = Image.new('RGB', (S, S))
Y, X = np.mgrid[:S, :S]
weave = 2 * np.sin(X * 2.1) + 1.5 * np.sin(Y * 2.3) + rng.normal(0, 1.4, (S, S))
q = np.cos(np.pi * X / S * 4) * 3
bg = rgb8(np.array([71, 16, 35]) + weave[:, :, None] * [1, .62, .78] + q[:, :, None] * [1, .2, .5])
canvas = Image.fromarray(bg)
draw = ImageDraw.Draw(canvas)
for bx in range(-105, 1250, 236):
    for by in range(-300, 1350, 240):
        cx = bx + (118 if (by // 240) % 2 else 0)
        cy = by
        poly = [(cx, cy - 109), (cx + 68, cy - 10), (cx + 2, cy + 113), (cx - 68, cy + 10),
                (cx, cy - 109)]
        draw.line(poly, fill=(117, 33, 57), width=3)
        for sx in [-1, 1]:
            for sy in [-1, 1]:
                pts = [(cx, cy), (cx + sx * 46, cy + sy * 31), (cx + sx * 31, cy + sy * 58),
                       (cx + sx * 14, cy + sy * 69), (cx + sx * 20, cy + sy * 41), (cx, cy)]
                draw.line(pts, fill=(147, 52, 67), width=4)
                draw.line([(cx, cy), (cx + sx * 27, cy + sy * 44)], fill=(109, 35, 52), width=3)
        draw.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=(178, 83, 83))
for side in [0, 1]:
    for margin, color, width in [(18, (42, 15, 25), 18), (33, (143, 61, 63), 5), (61, (109, 40, 55), 4)]:
        x = margin if side == 0 else S - margin
        draw.line((x, 0, x, S), fill=color, width=width)
    for y in range(-32, S + 32, 30):
        x = 47 if side == 0 else S - 47
        draw.line([(x, y), (x + 8, y + 15), (x, y + 30), (x - 8, y + 15), (x, y)],
                  fill=(161, 75, 72),
                  width=2)
save('OxbloodBrocade', canvas)
leather = rng.normal(0, 1.6, (512, 512)) + gaussian_filter(rng.normal(0, 1, (512, 512)), 3) * 15
save('Leather', Image.fromarray(rgb8(np.array([47, 24, 31]) + leather[:, :, None])))
