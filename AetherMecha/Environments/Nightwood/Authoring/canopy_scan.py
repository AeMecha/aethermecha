"""Prepare a lighter midground version of the Poly Haven island tree and its authored UV layout."""
import bpy
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from woodland import W, export

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(W / 'island_tree_01/island_tree_01.gltf'))
tree = next(o for o in bpy.context.selected_objects if o.type == 'MESH')
materials = {'island_tree_01': 'IslandTrunk', 'island_tree_01_leaves': 'IslandLeaf',
             'island_tree_01_branches': 'IslandBranch'}
for slot in tree.material_slots:
    slot.material.name = materials[slot.material.name]
# Decimate trunk, branch and leaf surfaces independently so the foliage UV islands survive.
bpy.context.view_layer.objects.active = tree
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.separate(type='MATERIAL')
bpy.ops.object.mode_set(mode='OBJECT')
parts = [o for o in bpy.context.scene.objects if o.type == 'MESH']
for o in parts:
    m = o.data.materials[o.data.polygons[0].material_index].name
    mod = o.modifiers.new('Midground detail', 'DECIMATE')
    mod.ratio = {'IslandTrunk': .32, 'IslandBranch': .065, 'IslandLeaf': .10}[m]
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=mod.name)
    print('CROWN', m, len(o.data.polygons), flush=True)
bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = tree
bpy.ops.object.join()
export(tree, 'SM_GladeBroadleaf')
