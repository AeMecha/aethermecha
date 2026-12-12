"""Place the licensed, textured screen prop in the same hand socket as the existing cast."""
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
D=Path(__file__).resolve().parents[1]/'Source/Relief'
o=bpy.data.objects['AKM'];mx=o.matrix_world.copy()
for v in o.data.vertices:
 x,y,z=mx@v.co;v.co=(-1.035*x,-(1.035*y+.215),1.035*z+.016)
o.matrix_world=Matrix.Identity(4)
for im in bpy.data.images:
 if im.packed_file and im.name.startswith('Material_'):
  (D/'FieldProp'/(im.name.split('.')[0]+'.png')).write_bytes(im.packed_file.data)
bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=str(D/'SM_Rail_Issued.fbx'),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',bake_anim=False,mesh_smooth_type='FACE',path_mode='STRIP')
