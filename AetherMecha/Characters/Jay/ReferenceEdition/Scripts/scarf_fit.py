"""Measure a skinned jaw and scarf in their evaluated pose using the two actual triangle surfaces."""
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def _positions(ob, evaluated):
    mesh = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()) if evaluated else ob
    array = np.empty(3 * len(mesh.data.vertices), dtype='f')
    mesh.data.vertices.foreach_get('co', array)
    matrix = np.asarray(mesh.matrix_world)
    return array.reshape(-1, 3) @ matrix[:3, :3].T + matrix[:3, 3]


class Surface:

    def __init__(self, ob, material, keep):
        rest = _positions(ob, False)
        faces = [
            tuple(poly.vertices) for poly in ob.data.polygons
            if ob.material_slots[poly.material_index].name == material
            and keep(rest[list(poly.vertices), 2])
        ]
        self.ids = sorted({i for poly in faces for i in poly})
        lookup = {v: i for i, v in enumerate(self.ids)}
        self.triangles = [tuple(lookup[v] for v in poly) for poly in faces]
        self.ob = ob

    def evaluate(self):
        points = [Vector(v) for v in _positions(self.ob, True)[self.ids]]
        return points, BVHTree.FromPolygons(points, self.triangles)


class ScarfFit:

    def __init__(self, face, body):
        self.jaw = Surface(face, 'JayRef_Face', lambda z: min(z) < 1.57)
        self.wrap = Surface(body, 'JayRef_Scarf', lambda z: max(z) > 1.375)

    def clearance(self):
        bpy.context.view_layer.update()
        jaw, skin = self.jaw.evaluate()
        wool, wrap = self.wrap.evaluate()
        if skin.overlap(wrap):
            raise ValueError('Jay’s jaw intersects the scarf in this pose.')
        # Test both surfaces. Distances are vertex-to-triangle samples while
        # the intersection check above operates directly on triangles.
        forward = min(wrap.find_nearest(v)[3] for v in jaw)
        reverse = min(skin.find_nearest(v)[3] for v in wool)
        return round(min(forward, reverse) * 1000, 2)
