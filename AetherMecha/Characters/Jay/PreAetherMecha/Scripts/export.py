"""Keep the editable parts in the master. Batch the runtime geometry by material."""
from pathlib import Path
import bpy, addon_utils, json, os

import sys
sys.dont_write_bytecode = True
root = Path(__file__).resolve().parents[1]
work = Path(os.environ.get('JAY_PRE_WORK', '/tmp/jay-pre-build'))
addon_utils.enable('bl_ext.user_default.vrm', default_set=True)
arm = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
arm.hide_set(False)
body = bpy.data.objects['Body']
face = bpy.data.objects['Face']
mobs = [o for o in bpy.context.scene.objects if o.type == 'MESH']

# Blender joins UV maps by name. Normalize each part's working UV set first,
# so the VRM single UV channel and Unreal's UV0 both receive the authored artwork.
for ob in mobs:
    layers = ob.data.uv_layers
    working = next((layer for layer in layers if layer.active_render), None) or layers.active
    assert working is not None, ob.name
    for layer in list(layers):
        if layer.name != working.name:
            layers.remove(layer)
    working.name = 'Surface'
    layers.active_index = 0
    working.active_render = True


def joint(obs, active):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = active
    bpy.ops.object.join()


bpy.context.view_layer.objects.active=body
for m in list(body.modifiers):
    if m.type=='MASK': bpy.ops.object.modifier_apply(modifier=m.name)
joint([o for o in mobs if o != face], body)
for ob in (face, body, arm):
    ob.select_set(True)
bpy.context.view_layer.objects.active = arm
thumb = root / 'Renders/Face.png'
if thumb.exists():
    img = bpy.data.images.load(str(thumb))
    img.scale(256, 214)
    img.pack()
    arm.data.vrm_addon_extension.vrm0.meta.texture = img
vrmpath = root / 'Exports/Jay_Pre_AetherMecha.vrm'
# The bitmap data is embedded from the same portable manifest as the Unreal
# materials. Avoid a second material conversion in the VRM 0 exporter.
# This hook is confined to the single export. The add-on emits a glTF-PBR
# material placeholder per slot. The portable writer below fills every slot.
from unittest.mock import patch
import importlib

writer = importlib.import_module('bl_ext.user_default.vrm.exporter.vrm0_exporter')
with patch.object(writer, 'gather_gltf2_io_material', return_value=None):
    assert bpy.ops.export_scene.vrm(filepath=str(vrmpath),
                                    use_addon_preferences=False,
                                    export_only_selections=True,
                                    export_invisibles=True,
                                    export_all_influences=False,
                                    ignore_warning=True,
                                    armature_object_name=arm.name) == {'FINISHED'}
import sys

sys.path.insert(0, str(root / 'Scripts'))
from portable_materials import embed

embed(vrmpath)

joint([body, face], face)
face.name = 'JayPreAetherMecha'
face.data.name = 'JayPreAetherMecha'
for o in (face, arm):
    o.select_set(True)
bpy.context.view_layer.objects.active = face
bpy.ops.export_scene.fbx(filepath=str(root / 'Exports/SK_Jay_Pre_AetherMecha.fbx'),
                         use_selection=True,
                         object_types={'MESH', 'ARMATURE'},
                         bake_anim=False,
                         add_leaf_bones=False,
                         use_mesh_modifiers=False,
                         mesh_smooth_type='FACE',
                         axis_forward='-Y',
                         axis_up='Z',
                         path_mode='STRIP')
print('EXPORTED', len(face.data.vertices), len(face.data.polygons), len(arm.data.bones),
      len(face.data.shape_keys.key_blocks))
