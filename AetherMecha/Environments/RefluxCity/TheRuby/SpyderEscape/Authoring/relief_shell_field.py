"""Measure the forward-facing sealed hull in the same centimetre space as the creature caches."""
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parents[1]/'Source/Relief'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(D/'SM_Line_SealedHull.fbx'))
ob=next(o for o in bpy.context.scene.objects if o.type=='MESH')
verts=[tuple(np.array(ob.matrix_world@v.co)*[100,-100,100]) for v in ob.data.vertices]
tree=BVHTree.FromPolygons(verts,[tuple(p.vertices) for p in ob.data.polygons])
x=np.arange(-120,121,.75);z=np.arange(130,421,.75);surf=np.full((len(x),len(z)),np.nan)
for i,xx in enumerate(x):
 for j,zz in enumerate(z):
  hit=tree.ray_cast(Vector((xx,-220,zz)),Vector((0,1,0)),330)[0]
  if hit is not None:surf[i,j]=hit.y
np.savez_compressed(D/'UnitOneExterior.npz',x=x,z=z,y=surf)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(D/'SM_Rail_Issued.fbx'))
o=next(o for o in bpy.context.scene.objects if o.type=='MESH')
v=np.array([np.array(o.matrix_world@p.co)*[100,-100,100] for p in o.data.vertices])
print('screen prop bounds',v.min(0),v.max(0))
for y in range(-20,77,4):
 sl=v[np.abs(v[:,1]-y)<2]
 if len(sl):print('profile',y,sl[:,2].min(),sl[:,2].max(),sl[:,0].min(),sl[:,0].max())
