"""Build bark-fitted vascular conduits, terrain runners and a two-shell ember in Blender."""
from pathlib import Path
import sys
import math
import json
import random
from math import pi, sin, cos
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from woodland import Geometry, oak, pine, height
from pond_layout import bed as basin_height

bpy.ops.wm.read_factory_settings(use_empty=True)
UP = Vector((0, 0, 1))


def jewel(mesh, center, radius, height_scale, material):
    rings = []
    for level in range(7):
        angle = pi * (level + .005) / 6.01
        ring = []
        for index in range(10):
            azimuth = index * 2 * pi / 10
            ring.append(len(mesh.v))
            mesh.v.append(
                tuple(center + radius * Vector((cos(azimuth) * sin(angle), sin(azimuth) *
                                                sin(angle), height_scale * cos(angle)))))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for j in range(10):
            k = (j + 1) % 10
            mesh.polygon((a[j], b[j], b[k], a[k]), material, [(0, 0), (0, 1), (1, 1), (1, 0)])


def filament(mesh, path, normals, radius, seed, main=True):
    rng = random.Random(seed)
    count = len(path)
    taper = [radius * (.17 + .83 * (1 - i / (count - 1))**.57) for i in range(count)]
    # New growth pinches down to a tip where a runner first emerges from the loam.
    if all(n.z > .999 for n in normals) and main:
        taper = [r * (.08 + .92 * min(1., i / 10)**.8) for i, r in enumerate(taper)]
    centers = [p + n * r * .43 for p, n, r in zip(path, normals, taper)]
    mesh.tube(centers, taper, 'Sheath', sides=8, phase=rng.random() * 6)
    rails = [[], []]
    for i, (p, n, r) in enumerate(zip(centers, normals, taper)):
        tangent = (centers[min(count - 1, i + 1)] - centers[max(0, i - 1)]).normalized()
        side = tangent.cross(n).normalized()
        for strand in range(2):
            ang = .58 * sin(i * .31 + seed) + (-.68 if strand else .68)
            rails[strand].append(p + r * (cos(ang) * n + sin(ang) * side))
        if main and i % 12 == 4 and i + 2 < count:
            # Spaced ferrules and a small light on each junction give the organic
            # branches a manufactured structure in the ground-level shots.
            section = centers[i:i + 2]
            mesh.tube(section, [r * 1.18, r * 1.15], 'Junction', sides=9)
            jewel(mesh, p + n * r * 1.12, r * .41, .77, 'Node')
    mesh.tube(rails[0], [max(.0013, r * .23) for r in taper], 'Iris', sides=6)
    if main:
        mesh.tube(rails[1], [max(.0012, r * .18) for r in taper], 'Ultraviolet', sides=5)


def trunk_growth(original, sides, rings, variant, name):
    mesh = Geometry()
    rng = random.Random(1301 + variant)
    bark = [list(map(Vector, original.v[i * sides:(i + 1) * sides])) for i in range(rings)]
    mid = [sum(ring, Vector((0, 0, 0))) / sides for ring in bark]

    def surface(level, angle):
        g = min(rings - 1.001, max(0, level))
        r = int(g)
        h = g - r
        p = (angle / (2 * pi) * sides) % sides
        j = int(p)
        k = (j + 1) % sides
        v = bark[r][j].lerp(bark[r][k], p - j).lerp(bark[r + 1][j].lerp(bark[r + 1][k], p - j), h)
        return v, (v - mid[r].lerp(mid[r + 1], h)).normalized()

    landmarks = []
    for stem in range(5 if rings > 7 else 3):
        start = 2 * pi * stem / (5 if rings > 7 else 3) + rng.uniform(-.35, .35)
        twist = rng.uniform(1.8, 3.9) * (-1 if stem % 3 == 1 else 1)
        peak = rng.uniform(.43, .91) * (rings - 1)
        count = 95

        def trace(t):
            return start + twist * t + .31 * sin(t * 8 + stem) - .18 * cos(t * 17 + variant)

        path = [
            surface(.012 + peak * i / (count - 1), trace(i / (count - 1))) for i in range(count)
        ]
        filament(mesh, *zip(*path), rng.uniform(.025, .043), stem + variant * 10)
        for p, n in path[4::12]:
            landmarks.append([[100 * p.x, -100 * p.y, 100 * p.z], [n.x, -n.y, n.z]])
        for shoot in range(5):
            at = rng.uniform(.10, .83)
            sign = -1 if shoot % 2 else 1
            turn = rng.uniform(.54, 1.75) * sign
            gain = rng.uniform(.22, .98)
            small = [
                surface(.012 + peak * at + gain * t / 28,
                        trace(at) + turn * (t / 28) + .11 * sin(pi * t / 28 * 2)) for t in range(29)
            ]
            filament(mesh, *zip(*small), .012, stem * 10 + shoot, False)
    mesh.write(name)
    if name.endswith('OldCanopy1'):
        (Path(__file__).resolve().parents[1] / 'Source/vine_nodes.json').write_text(
            json.dumps(landmarks))


for i in range(3):
    trunk_growth(oak(811 + i), 17, 10, i, 'SM_NW_Vines_OldCanopy' + str(i + 1))
for i in range(2):
    trunk_growth(pine(118 + i), 12, 6, i + 3, 'SM_NW_Vines_BlackFir' + str(i + 1))

# Routes given in Unreal ground coordinates in metres. The FBX importer reflects Y.
routes = [[(-.70, .40), (-1.15, .76), (-2.23, .54), (-3.05, .01), (-3.28, -1.12), (-3.80, -1.90)],
          [(1.43, 2.95), (1.69, 1.81), (1.28, .96), (.70, .52), (.82, -.24), (1.58, -1.20),
           (3.33, -1.63), (4.70, -2.85)],
          [(-5.9, 3.0), (-4.70, 2.40), (-3.72, 1.52), (-2.70, 1.34), (-2.23, .54)],
          [(-3.8, -1.9), (-2.48, -2.88), (-1.21, -2.18), (-.18, -1.72), (.52, -1.92),
           (1.58, -1.20)],
          [(4.70, -2.85), (4.36, -3.76), (3.38, -4.53), (3.69, -5.8), (2.75, -7.13), (1.55, -8.8)],
          [(-3.8, -1.9), (-4.67, -3.35), (-5.72, -3.91), (-5.47, -5.38), (-4.14, -6.27),
           (-3.6, -7.8)], [(5.80, 2.70), (4.72, 1.69), (3.49, .88), (3.08, -.42), (3.33, -1.63)],
          [(-3.6, -7.8), (-2.16, -7.5), (-.85, -8.42), (1.55, -8.8)],
          [(4.7, -2.85), (6.22, -3.77), (6.5, -5.43), (7.41, -6.61), (8.1, -8.5)],
          [(-.78, 3.95), (-1.27, 3.19), (-2.31, 2.68), (-2.09, 1.69), (-2.23, .54)]]


def catmull(points):
    coords = [Vector((x, -y, 0)) for x, y in points]
    result = []
    for i in range(len(coords) - 1):
        a, b, c, d = coords[max(0, i - 1)], coords[i], coords[i + 1], coords[min(
            i + 2,
            len(coords) - 1)]
        n = max(4, math.ceil((b - c).length / .085))
        for j in range(n):
            t = j / n
            result.append(.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t +
                                (-a + 3 * b - 3 * c + d) * t**3))
    return result + [coords[-1]]


# Sample the same grid as the FBX floor so the strands follow its faceted surface.
def ground(p):
    x, y = p.x, p.y
    x0 = math.floor(x / .8) * .8
    y0 = math.floor(y / .8) * .8
    fx = (x - x0) / .8
    fy = (y - y0) / .8
    z0 = height(x0, y0)
    z1 = height(x0 + .8, y0)
    z2 = height(x0 + .8, y0 + .8)
    z3 = height(x0, y0 + .8)
    z = (z0 * (1 - fx) + z1 * (fx - fy) + z2 * fy) if fx >= fy else (z0 * (1 - fy) + z2 * fx + z3 *
                                                                     (fy - fx))
    return Vector((x, y, basin_height(x*100, -y*100, 100*z)/100 + .002))


network = Geometry()
for i, route in enumerate(routes):
    rng = random.Random(935 + i)
    guide = catmull(route)
    path = []
    for k, p in enumerate(guide):
        tangent = (guide[min(k + 1, len(guide) - 1)] - guide[max(0, k - 1)]).normalized()
        side = Vector((-tangent.y, tangent.x, 0))
        drift = .042 * sin(k * .41 + i) + .027 * sin(k * .61 - i)
        path.append(ground(p + side * drift * min(1., k / 3, (len(guide) - k - 1) / 3)))
    filament(network, path, [UP] * len(path), rng.uniform(.022, .044), i, True)
    for j in range(6, len(path) - 3, rng.randrange(9, 15)):
        p = path[j]
        heading = (path[j + 1] - path[j - 1]).normalized()
        side = Vector((-heading.y, heading.x, 0)) * (1 if j % 3 else -1)
        length = rng.uniform(.27, .92)
        branch = []
        for k in range(13):
            t = k / 12
            branch.append(
                ground(p + length * ((.38 * t + .12 * sin(t * 3)) * heading +
                                     (t + .085 * sin(t * 7)) * side)))
        filament(network, branch, [UP] * len(branch), rng.uniform(.008, .015), i + j, False)
network.write('SM_NW_ForestRunners')
ember = Geometry()
jewel(ember, Vector((0, 0, 0)), .095, 1.24, 'Ember')
jewel(ember, Vector((0, 0, 0)), .50, 1.0, 'Halo')
ember.write('SM_NW_Ember')
