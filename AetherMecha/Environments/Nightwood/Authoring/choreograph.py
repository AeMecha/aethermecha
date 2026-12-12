"""Blend project dance capture with singing gestures on Lhaeira's native joint axes."""
from pathlib import Path
import json, math, gzip, struct
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.ndimage import gaussian_filter1d

D = Path(__file__).resolve().parents[1]
s = D / 'Source'
data = json.loads((s / 'cast_motion.json').read_text())
tim = json.loads((s / 'timing.json').read_text())
fps = 30
N = math.ceil(tim['duration'] * fps) + 1
t = np.arange(N) / fps
u = np.interp(t, tim['beats'], np.arange(len(tim['beats'])) * .5)
phase = u * 2 * np.pi


def interp(x):
    return np.interp(t, np.arange(len(x)) / 24, x)


v = gaussian_filter1d(interp(tim['voice']), fps * 1.6)
energy = interp(tim['energy'])
sway = np.sin(phase / 4)
swing = np.sin(phase / 2)
slow = np.sin(phase / 12)
phrase = np.sin(phase / 16 + .33)
amount = np.clip(.27 + (.29 + .27 * (1 - v)) * energy + .16 * (1 - v) - .19 * (t < 13), .15, .84)


def blend(a, b, f):
    a = np.broadcast_to(a, (N, 4))
    b = np.broadcast_to(b, (N, 4))
    b = b * np.where(np.sum(a * b, axis=1) < 0, -1, 1)[:, None]
    q = a * (1 - f[:, None]) + b * f[:, None]
    return q / np.linalg.norm(q, axis=1)[:, None]


def norm(q):
    return q / np.maximum(np.linalg.norm(q, axis=-1, keepdims=True), 1e-8)


def evalclip(k, clip, pos):
    arr = np.asarray(data['clips'][clip][k])
    w = (pos % 1) * (len(arr) - 1)
    j = w.astype(int)
    f = (w - j)[:, None]
    a = arr[j]
    b = arr[np.minimum(j + 1, len(arr) - 1)].copy()
    b[:, 3:] *= np.where((a[:, 3:] * b[:, 3:]).sum(1) < 0, -1, 1)[:, None]
    ret = a * (1 - f) + b * f
    ret[:, 3:] = norm(ret[:, 3:])
    return ret


refs = data['source']
reft = data['target']
seq = ['affective0', 'cool0', 'affective1', 'cool1', 'affective0', 'affective1', 'cool1', 'cool0']
unit = u / 16
section = np.floor(unit / 2).astype(int)
cur = section % len(seq)
cross = np.clip((unit % 2 - 1.65) / .35, 0, 1)
cross = cross * cross * (3 - 2 * cross)


def source(k):
    samples = [evalclip(k, c, unit) for c in seq]
    a = np.array([samples[int(i)][j] for j, i in enumerate(cur)])
    b = np.array([samples[(int(i) + 1) % len(seq)][j] for j, i in enumerate(cur)])
    return a[:, :3] * (1 - cross[:, None]) + b[:, :3] * cross[:, None], blend(
        a[:, 3:], b[:, 3:], cross)


def angles(x=0, y=0, z=0):
    return R.from_euler('xyz',
                        np.stack(np.broadcast_arrays(x + 0 * t, y + 0 * t, z + 0 * t), axis=1),
                        degrees=True)


def gesture(k):
    sign = 1 if '_L_' in k else -1
    reach = (1 + np.sin(phase / 18 + sign * 1.85)) / 2
    if 'UpperArm' in k:
        return angles(0, sign * (66 - 24 * reach - 6 * sway * sign), sign * (7 + 21 * reach))
    if 'LowerArm' in k:
        return angles(sign * 4, -sign * (4 + 10 * reach), sign * (24 + 64 * reach + 6 * swing))
    if k.endswith('_Hand'): return angles(5 * slow, sign * 9 * phrase, sign * (-6 + 13 * reach))
    if k.endswith('Shoulder'): return angles(-3 * phrase, sign * (-4 * reach), sign * 4 * sway)
    if k.endswith('_Hips'): return angles(2 + 2 * swing, 4 * sway, 8 * slow)
    if k.endswith('_Spine'): return angles(-3 + 2 * slow, -3 * sway, -3 * slow)
    if k.endswith('_Chest'): return angles(-2 + 2 * phrase, 2 * phrase, 4 * sway)
    if k.endswith('_Neck'): return angles(1.8 * np.sin(phase / 8), 2 * slow, -4 * slow)
    if k.endswith('_Head'):
        return angles(3 + 4 * np.sin(phase / 7), 3 * phrase, 9 * np.sin(phase / 13))
    if 'UpperLeg' in k: return angles(-3 + 4 * swing * sign, sign * (-3) - 1.7 * sway, sign * 3)
    if 'LowerLeg' in k: return angles(5 - 3 * swing * sign, 0, 0)
    if '_Foot' in k: return angles(-2, sign * 2, 0)
    if any(x in k for x in ('Index', 'Little', 'Middle', 'Ring')):
        return angles(0, sign * (12 + 6 * reach), 0)
    return angles()


yaw = R.from_euler('z', 180, degrees=True)
names = [k for k in data['clips'][seq[0]] if k != 'Root']
tracks = {}
for k in names:
    sp, sl, sw = refs[k]
    tp, tl, tw = reft[k]
    sl, tl = np.array(sl), np.array(tl)
    srcpar = R.from_quat(refs[sp][2][3:])
    tarpar = R.from_quat(reft[tp][2][3:])
    srcl = R.from_quat(sl[3:])
    tarl = R.from_quat(tl[3:])
    rotmap = tarpar.inv() * yaw * srcpar
    pos, q = source(k)
    qr = (rotmap * (R.from_quat(q) * srcl.inv()) * rotmap.inv() * tarl).as_quat()
    posed = (tarpar.inv() * gesture(k) * tarpar * tarl).as_quat()
    a = amount
    if k.endswith(('_Head', '_Neck')): a = amount * .38
    outq = blend(posed, qr, a)
    outp = np.tile(tl[:3], (N, 1))
    if k.endswith('_Hips'):
        outp += rotmap.apply(pos - sl[:3]) * amount[:, None] + tarpar.inv().apply(
            np.stack((.025 * sway, .009 * phrase, .006 * swing), axis=1))
    tracks[k] = (outp, outq)
# Add delayed secondary movement on the actual custom hair and skirt chains.
for k in reft:
    if not k.startswith(('LH_Lock_', 'LH_Mantle_')): continue
    par, local, world = reft[k]
    j = int(k.rsplit('_', 1)[-1])
    p = R.from_quat(reft[par][2][3:])
    f = 1.15 if 'Lock' in k else 1.65
    movement = angles(f*np.sin(phase/4 - j*.5), f*1.4*np.sin(phase/4 - j*.7),
                      f*.55*np.sin(phase/8 + j*.4))
    if k.startswith('LH_Lock_'):
        # Model faces +Y. Bend hanging locks toward the same +X/+Y breeze as
        # the foliage, with phase delay down each chain and across the crown.
        origin = np.asarray(world[:3])
        drift = t*.79 - j*.24 - (origin[0]*.0032 + origin[1]*.0015)
        pulse = .55 + .62*np.sin(drift) + .24*np.sin(drift*1.69 + .56)
        bend = (.78 + .34*min(j,3))*pulse
        movement = angles(.36*bend, -.93*bend, .16*np.sin(drift*.88)) * movement
    q = (p.inv() * movement * p * R.from_quat(local[3:])).as_quat()
    tracks[k] = (np.tile(local[:3], (N, 1)), q)
# Solve the vertical pelvis correction against the lowest toe/heel contact.
world = {}


def fk(k):
    if k not in world:
        par, lo, ww = reft[k]
        if par not in reft:
            world[k] = (np.tile(ww[:3], (N, 1)), R.from_quat(np.tile(ww[3:], (N, 1))))
        else:
            pp, pr = fk(par)
            pos, q = tracks.get(k, (np.tile(lo[:3], (N, 1)), np.tile(lo[3:], (N, 1))))
            world[k] = (pp + pr.apply(pos * 100), pr * R.from_quat(q))
    return world[k]


# The heel, welt and toe are rigidly bound to the foot. Solve contact from the
# imported mesh rather than using the ankle or toe joint as a stand-in for a sole.
from scipy.spatial import ConvexHull

shoe_mesh = json.loads((s / 'boot_soles.json').read_text())
local_hulls = {}
reference_vertices = {}
for name, vertices in shoe_mesh.items():
    vertices = np.unique(vertices, axis=0)
    hull = vertices[ConvexHull(vertices).vertices]
    ref = reft[name][2]
    local_hulls[name] = R.from_quat(ref[3:]).inv().apply(hull - ref[:3])
    reference_vertices[name] = hull


def sole_vertices(name):
    p, r = fk(name)
    return np.einsum('fij,pj->fpi', r.as_matrix(), local_hulls[name]) + p[:, None, :]


heights = {name: sole_vertices(name)[:, :, 2].min(axis=1) for name in shoe_mesh}
lowest = np.minimum.reduce(list(heights.values()))
frame_indices = np.arange(N)
for name in shoe_mesh:
    points = sole_vertices(name)
    rest = reference_vertices[name]
    heel = points[:, rest[:, 1] < -1]
    toe = points[:, rest[:, 1] > 7]
    span = toe[frame_indices, toe[:, :, 2].argmin(1)] - heel[frame_indices, heel[:, :, 2].argmin(1)]
    support = np.clip(1 - (heights[name] - lowest) / 4, 0, 1)
    axis = np.cross([0, 0, 1], span)
    axis /= np.maximum(.01, np.linalg.norm(axis, axis=1, keepdims=True))
    inclination = np.arctan2(span[:, 2], np.linalg.norm(span[:, :2], axis=1))
    correction = R.from_rotvec(axis * (support * np.clip(inclination, -.32, .32))[:, None])
    parent_orientation = fk(reft[name][0])[1]
    p, q = tracks[name]
    tracks[name] = (p, (parent_orientation.inv() * correction * parent_orientation *
                        R.from_quat(q)).as_quat())
world.clear()
feet = {name: sole_vertices(name) for name in shoe_mesh}
lowest = np.minimum.reduce([v[:, :, 2].min(axis=1) for v in feet.values()])
# Forest floor is flat at -0.5 cm in this clearing. Seat the supporting sole
# a further 3 mm into the leaf litter, while allowing the other foot to lift.
drop = lowest + .8
parent = R.from_quat(reft[reft['J_Bip_C_Hips'][0]][2][3:])
tracks['J_Bip_C_Hips'][0][:] += parent.inv().apply(np.column_stack((0 * t, 0 * t, -drop / 100)))
contact = {}
for name, points in feet.items():
    points[:, :, 2] -= drop[:, None]
    ref = reference_vertices[name]
    fore = points[:, ref[:, 1] > 7, :2].mean(axis=1)
    rear = points[:, ref[:, 1] < -1, :2].mean(axis=1)
    center = (fore + rear) / 2
    direction = fore - rear
    yaw = np.degrees(np.unwrap(np.arctan2(-direction[:, 0], direction[:, 1])))
    gap = points[:, :, 2].min(1) + .5
    contact[name] = np.column_stack((center, yaw, gap)).round(3).tolist()
(s / 'boot_contacts.json').write_text(
    json.dumps(
        {
            'fps': fps,
            'tracks': contact,
            'local_vertices': {
                k: v.round(5).tolist()
                for k, v in local_hulls.items()
            }
        },
        separators=(',', ':')))
# Store compact, little-endian tracks for the Unreal authoring script.
with gzip.open(s / 'dance.bin.gz', 'wb', compresslevel=4) as f:
    header = json.dumps({'frames': N, 'fps': fps, 'bones': list(tracks)}).encode()
    f.write(struct.pack('<I', len(header)) + header)
    for p, q in tracks.values():
        f.write(np.asarray(np.c_[p, q], dtype='<f4').tobytes())
print(N, len(tracks), 'boot correction in cm', drop.min(), drop.max())
