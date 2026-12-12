"""Arrange the editable master by garment and set a front review angle for a new Blender session."""
import bpy
from mathutils import Vector, Quaternion
from math import radians


def organize():
    scene = bpy.context.scene
    group = bpy.data.collections.get('Jay • editable parts')
    if group is None:
        group = bpy.data.collections.new('Jay • editable parts')
        scene.collection.children.link(group)

    def destination(name):
        n = name.lower()
        if n in ['face', 'body', 'hair001'] or any(
                x in n for x in ['fringe •', 'forelock', 'temple •', 'nape •']):
            return 'Likeness and hair'
        if 'scarf' in n or 'beanie' in n: return 'Beanie and scarf'
        if 'hood •' in n or any(x in n for x in [
                'jacket', 'shirt', 'sleeve', 'cuff', 'lapel', 'zip', 'chest patch', 'flap',
                'pocket snap', 'waist pocket', 'shoulder attachment'
        ]):
            return 'Jacket, hood and shirt'
        if 'glove' in n or 'knuckle' in n: return 'Gloves'
        if any(x in n for x in
               ['boot', 'shaft', 'outsole', 'sole', 'welted', 'tread', 'heel', 'reinforced toe']):
            return 'Boots'
        if any(x in n for x in ['shoulder', 'plate', 'patella', 'knee']):
            return 'Guards and fittings'
        return 'Trousers, belt and pouches'

    for ob in list(scene.objects):
        if ob.type != 'MESH': continue
        name = destination(ob.name)
        c = group.children.get(name)
        if c is None:
            c = bpy.data.collections.new(name)
            group.children.link(c)
        if ob.name not in c.objects: c.objects.link(ob)
        for old in list(ob.users_collection):
            if old != c: old.objects.unlink(ob)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type != 'VIEW_3D': continue
            space = area.spaces.active
            space.overlay.show_overlays = False
            space.shading.type = 'MATERIAL'
            space.shading.studiolight_rotate_z = .35
            space.region_3d.view_distance = 2.78
            space.region_3d.view_location = (0, 0, .94)
            space.region_3d.view_rotation = Quaternion((0, 0, 1), radians(7)) @ Quaternion(
                (1, 0, 0), radians(86))
            space.region_3d.view_perspective = 'ORTHO'
