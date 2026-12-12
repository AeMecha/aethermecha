"""Restore skin from Lhaeira's unshod VRoid donor and seat ten silver claws on the toe pads."""
import bpy, bmesh, math, json, os
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
here=Path(__file__).resolve().parent
dest=here.parent/'Source'
previous=here.parents[2]/'RefluxCity/TheRuby/SensualPrime/Authoring/handoff_sleeves.py'
prefix,export=previous.read_text().split('# Preserve the source export',1)
scope={'__file__':str(previous)}
exec(compile(prefix,str(previous),'exec'),scope)
arm=scope['arm'];body=scope['body']
for obj in list(bpy.context.scene.objects):
 if obj.name.startswith(('Leather gaiter ','Boot strap ','Boot buckle ','Boot vamp ','Boot welt ','Sole cap ','Stacked boot heel ','Toe sole ')):
  bpy.data.objects.remove(obj,do_unlink=True)
prepared=Path(os.environ.get('LHAEIRA_WORK','/tmp/lhaeira-build'))/'prepared.blend'
with bpy.data.libraries.load(str(prepared)) as (lib,take):take.objects=['Body']
donor=take.objects[0];bpy.context.collection.objects.link(donor)
# Freeze the imported object transform before reparenting to the already fitted rig.
M=body.matrix_world.copy();donor.parent=arm;donor.matrix_world=M
donor.modifiers.clear()
donor.data.materials.clear();donor.data.materials.append(bpy.data.materials['LH_Body'])
bm=bmesh.new();bm.from_mesh(donor.data)
existing={tuple(round(v,6) for v in M @ pt.co) for pt in body.data.vertices}
remove=[f for f in bm.faces if all(tuple(round(v,6) for v in M@pt.co) in existing for pt in f.verts) or min((M@pt.co).z for pt in f.verts)>.185]
bmesh.ops.delete(bm,geom=remove,context='FACES')
bm.to_mesh(donor.data);bm.free();donor.data.update()
assert len(donor.data.polygons)>100
bpy.ops.object.select_all(action='DESELECT');donor.select_set(True);body.select_set(True);bpy.context.view_layer.objects.active=body;bpy.ops.object.join()
bm=bmesh.new();bm.from_mesh(body.data)
# Weld only the original calf ring. Keep split UVs and the authored body above it.
ring=[v for v in bm.verts if .18<(M@v.co).z<.30]
bmesh.ops.remove_doubles(bm,verts=ring,dist=.000008);bm.to_mesh(body.data);bm.free()
body.data.calc_loop_triangles()
verts=[M@v.co for v in body.data.vertices];tris=[tuple(t.vertices) for t in body.data.loop_triangles]
tree=BVHTree.FromPolygons(verts,tris,all_triangles=True)
soles={}
for side,sign in [('L',1),('R',-1)]:
 foot='J_Bip_'+side+'_Foot'
 soles[foot]=[[p.x*100,-p.y*100,p.z*100] for p in verts if sign*p.x>0 and p.z<.072]
 assert len(soles[foot])>30
 for j,(xc,hw,extend) in enumerate([(2.83,.71,.79),(4.41,.57,.75),(5.60,.52,.66),(6.75,.45,.53),(7.72,.37,.43)]):
  x=sign*xc*.01
  near=[p for p in verts if abs(p.x-x)<hw*.009 and p.z<.08]
  tip=min(p.y for p in near)
  vs=[];fs=[];wg=[]
  for lane in range(15):
   t=lane/14;cy=tip+.012*(1-t)-extend*.01*t
   width=hw*.01*(.69+.31*math.sin(min(1,t*3)*math.pi/2))*(1-max(0,(t-.45)/.55)**1.45*.975)
   for k in range(11):
    u=(k-5)/5;px=x+width*u+sign*.00055*t
    hit,normal,idx,_=tree.ray_cast((px,max(cy,tip+.0032),.094),(0,0,-1),.09)
    if hit is None:hit,normal,idx,_=tree.find_nearest((px,tip+.007,.052))
    z=hit.z+.00065+.0009*(1-u*u)-max(0,tip+.0032-cy)*.29
    vs.append((px,cy,z))
    bary=barycentric_transform(hit,*[verts[v] for v in tris[idx]],Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)))
    weights={}
    for v,w in zip(tris[idx],bary):
     for g in body.data.vertices[v].groups:
      name=body.vertex_groups[g.group].name;weights[name]=weights.get(name,0)+max(0,w)*g.weight
    wg.append(weights)
    if lane and k:
     i=len(vs)-1;fs.append((i-12,i-11,i,i-1)[::-1])
  me=bpy.data.meshes.new(side+' silver toe '+str(j+1));me.from_pydata(vs,[],fs);me.materials.append(bpy.data.materials['LH_Silver']);me.update()
  ob=bpy.data.objects.new(me.name,me);bpy.context.collection.objects.link(ob);ob.parent=arm
  for i,ws in enumerate(wg):
   for group,weight in ws.items():
    (ob.vertex_groups.get(group) or ob.vertex_groups.new(name=group)).add([i],weight/max(1e-6,sum(ws.values())),'REPLACE')
  for p in me.polygons:p.use_smooth=True
  mod=ob.modifiers.new('Toe skinning','ARMATURE');mod.object=arm
(dest/'bare_soles.json').write_text(json.dumps(soles))
scope['out']=dest/'SK_Lhaeira_MoonTide.fbx'
# Do not export objects indirectly loaded as dependencies of the skin donor.
exec(compile(export[export.index('face=bpy'):],str(previous),'exec'),scope)
print('BAREFOOT_READY',[(s,len(v)) for s,v in soles.items()])
