"""Ray-test the environment beyond the camera frustum using the final exported geometry."""
from pathlib import Path
import sys, json, math, collections
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Authoring'))
from photography import lens,shots
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(root/'Source/SM_EnclosingKarst.fbx'))
obj=next(o for o in bpy.context.scene.objects if o.type=='MESH');m=obj.data
verts=[]
for v in m.vertices:
 x,y,z=obj.matrix_world@v.co;verts.append((x,-y,z))
faces=[tuple(p.vertices) for p in m.polygons]
incidence=collections.Counter(tuple(sorted((q[i-1],q[i]))) for q in faces for i in range(len(q)))
assert set(incidence.values())=={2},'The rock shell has a boundary or a non-manifold join'
tree=BVHTree.FromPolygons(verts,faces)
rays=0;maxdist=0;people_px=0
for i,(start,end,_) in enumerate(shots):
 for f in range(round(start*24),round(end*24),12):
  p,(pitch,yaw),mm,_,_=lens(i,f/24)
  pos=Vector(p)*.01;p,y=math.radians(pitch),math.radians(yaw)
  forward=Vector((math.cos(p)*math.cos(y),math.cos(p)*math.sin(y),math.sin(p)))
  side=Vector((-math.sin(y),math.cos(y),0));up=forward.cross(side)
  for u in range(-4,5):
   for v in range(-2,3):
    direction=(forward+side*(u/4*18/mm)+up*(v/2*7.5375/mm)).normalized()
    hit,normal,index,distance=tree.ray_cast(pos,direction,1000)
    assert hit is not None,(i,f,u,v)
    maxdist=max(distance,maxdist);rays+=1
  if i==4:
   # The nearest corner of the entire station waiting area bounds the largest person in view.
   for x in [-24,24]:
    for y in [49,55]:
     distance=(Vector((x,y,-44.6))-pos).dot(forward)
     people_px=max(people_px,804*mm*1.85/(15.075*distance))
assert people_px<36,people_px
last=lens(6,65)
assert all(lens(6,t)==last for t in [66,68,71,74.99])
(root/'Source/cavern_coverage.json').write_text(json.dumps(dict(closed_rock_shell=True,frustum_rays=rays,farthest_hit_metres=round(maxdist,2),station_max_person_pixels_804=round(people_px,1),camera_settled_at_s=65.),indent=2))
print('CAVERN_COVERAGE',rays,maxdist,people_px)

