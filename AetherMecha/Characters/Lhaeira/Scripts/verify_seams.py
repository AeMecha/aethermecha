"""Compare front/back atlas samples along coincident edges, including the two skin materials."""
from pathlib import Path
from collections import defaultdict
from PIL import Image
import os, json, numpy as np

root = Path(__file__).resolve().parents[1]
work = Path(os.environ.get('LHAEIRA_WORK', '/tmp/lhaeira-build'))
edges = defaultdict(list)
maps = {}
for mat in ('Face', 'Body'):
    d = np.load(work / (mat + 'Skin.npz'))
    maps[mat] = np.asarray(Image.open(root / 'Textures' /
                                      (mat + 'Veins.png')))[:, :, 0].astype(float) / 255
    for tri, uv in zip(d['v'][d['tr']], d['uv']):
        for i in range(3):
            j = (i + 1) % 3
            p, q = tri[[i, j]]
            a, b = uv[[i, j]]
            pk = tuple(np.round(p, 5))
            qk = tuple(np.round(q, 5))
            if pk > qk:
                pk, qk = qk, pk
                a, b = b, a
            if pk != qk: edges[(pk, qk)].append((mat, np.array([a, b])))


def sample(m, curve):
    h, w = maps[m].shape
    t = np.linspace(.04, .96, 31)
    uv = curve[0] + t[:, None] * (curve[1] - curve[0])
    xy = uv * [w, -h] + [-.5, h - .5]
    ij = np.floor(xy).astype(int)
    co = xy - ij
    return sum(maps[m][(ij[:, 1] + j).clip(0, h - 1),
                       (ij[:, 0] + i).clip(0, w - 1)] * abs(1 - i - co[:, 0]) * abs(1 - j - co[:, 1])
               for i in (0, 1) for j in (0, 1))


stats = defaultdict(list)
for (p, q), entries in edges.items():
    if len(entries) != 2: continue
    (m, a), (n, b) = entries
    if n == m and np.allclose(a, b, atol=1e-6): continue
    if m != n: region = 'Face to body'
    elif abs(p[0]) > .48 and p[2] > 1.2: region = 'Hands'
    elif m == 'Face' and abs(p[0]) > .083: region = 'Ears and temples'
    else: region = m + ' other UV edges'
    va, vb = sample(m, a), sample(n, b)
    stats[region].append(np.c_[abs(va - vb), np.maximum(va, vb)])
out = {}
for name, rows in stats.items():
    arr = np.concatenate(rows)
    active = arr[arr[:, 1] > .03, 0]
    out[name] = {
        'edges': len(rows),
        'samples': len(arr),
        'active_samples': len(active),
        'mean_active_difference_0_to_1': round(float(active.mean()), 3) if len(active) else None,
        'max_difference_0_to_1': round(float(arr[:, 0].max()), 3)
    }
print(out)
assert out['Face to body']['edges'] > 20
(root / 'Renders/Vein_seams.json').write_text(json.dumps(out, indent=2))
