"""Expose the actual salon guides in the editable file on the head bone. The performance uses the Alembic cache."""
import bpy,numpy as np
from pathlib import Path
from mathutils import Matrix
D=Path(__file__).resolve().parents[1];path=D/'KiKi.blend'
bpy.ops.wm.open_mainfile(filepath=str(path))
old=bpy.data.objects.get('Sapphire | strand guides')
if old:bpy.data.objects.remove(old,do_unlink=True)
with np.load(D/'Exports/KiKi_Strand_Rest.npz') as data:
    xyz=data['points'][::3].copy();xyz*=np.array([.01,-.01,.01])
    widths=data['widths'][::3].copy()
curve=bpy.data.curves.new('Sapphire service cut','CURVE');curve.dimensions='3D';curve.resolution_u=1;curve.bevel_depth=.00022;curve.bevel_resolution=0
for strand,ws in zip(xyz,widths):
    sp=curve.splines.new('POLY');sp.points.add(len(strand)-1);coords=np.column_stack([strand,np.ones(len(strand))]).astype('f')
    sp.points.foreach_set('co',coords.ravel());sp.points.foreach_set('radius',(ws/.042).astype('f'))
for name,col in [('Sapphire ink',(.011,.039,.116,1)),('Cobalt silk',(.019,.095,.31,1)),('Lapis highlights',(.041,.18,.48,1))]:
    m=bpy.data.materials.new(name);m.diffuse_color=col;m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=col;bs.inputs['Roughness'].default_value=.41;curve.materials.append(m)
for i,sp in enumerate(curve.splines):sp.material_index=0 if i%5<=2 else (2 if i%7==0 else 1)
hair=bpy.data.objects.new('Sapphire | strand guides',curve);bpy.context.collection.objects.link(hair)
arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');hair.parent=arm;hair.parent_type='BONE';hair.parent_bone='J_Bip_C_Head'
bpy.context.view_layer.update();hair.matrix_world=Matrix.Identity(4);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(path))
