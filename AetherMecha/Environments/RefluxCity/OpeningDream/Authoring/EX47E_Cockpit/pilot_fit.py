"""Check the authored Jay mesh, pressure glazing, open passage and control rig."""
import bpy,numpy as np,math,json
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
from pathlib import Path
s=bpy.context.scene;cab=bpy.data.objects['Carriage'];door=bpy.data.objects['Canopy'];helmet=bpy.data.objects['Helmet'];arm=next(o for o in s.objects if o.type=='ARMATURE')
body=next(o for o in arm.children if o.type=='MESH');pedal=.07779
def mesh(o):
    return o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
def geometry(o,material=None):
    m=mesh(o);return [v.co.copy() for v in m.vertices],[list(f.vertices) for f in m.polygons if material is None or m.materials[f.material_index].name==material]
cv,cf=geometry(cab);tree=BVHTree.FromPolygons(cv,cf)
gv,gf=geometry(door,'Windshield');glass=BVHTree.FromPolygons(gv,gf)
hv,hf=geometry(helmet);mv,mf=geometry(bpy.data.objects['Monitor'],'Display')
controls=bpy.data.objects['ControlSticks'];sv,sf=geometry(controls);sticks=BVHTree.FromPolygons(sv,sf)
soles=list({i for f in body.data.polygons if body.data.materials[f.material_index].name.endswith('Sole') for i in f.vertices})
skin=mesh(body);n=len(skin.vertices);verts=np.empty(n*3,dtype=np.float32)
eyes=[];knees=[];boots=[];roof=[];front=[];intersections=[];grip=[];entry=[]
def to_cab(o):return cab.matrix_world.inverted()@o.matrix_world
for frame in range(648,985):
 s.frame_set(frame);bpy.context.view_layer.update();hd=to_cab(helmet);a=to_cab(arm)
 htree=BVHTree.FromPolygons([hd@p for p in hv],hf)
 if htree.overlap(tree):intersections.append(('cab',frame))
 hat=cab.matrix_world.inverted()@door.matrix_world
 if frame==820:
  z=[(hat@gv[i]).z for i in {j for poly in gf for j in poly}];sill,header=min(z),max(z)
 pane=BVHTree.FromPolygons([hat@p for p in gv],gf)
 if htree.overlap(pane):intersections.append(('glass',frame))
 eye=sum((a@arm.pose.bones['J_Adj_'+side+'_FaceEye'].head for side in 'LR'),V())*.5
 eyes.append(eye.z);knees.append(abs((a@(arm.pose.bones['J_Bip_L_LowerLeg'].head-arm.pose.bones['J_Bip_R_LowerLeg'].head)).x-a.translation.x))
 if frame%4==0:
  # Headroom measured vertically from the highest point on the fitted helmet to the interior roof.
  crown=max([hd@p for p in hv],key=lambda pt:pt.z);hit=tree.ray_cast(crown,V((0,0,1)),1.)
  if hit[0] is not None:roof.append(hit[3])
  if frame>806:front.append(min(pane.find_nearest(hd@p)[3] for p in hv[::25]))
  skin=mesh(body);skin.vertices.foreach_get('co',verts);xf=np.asarray(to_cab(body));pts=verts.reshape((-1,3))[soles]@xf[:3,:3].T+xf[:3,3]
  for sign in (-1,1):
   sole=pts[sign*pts[:,0]>0];low=sole[sole[:,2]<sole[:,2].min()+.006]
   boots.append((sole[:,2].min()-pedal,np.max(abs(low[:,0]-sign*.15)),low[:,1].min(),low[:,1].max()))
  if frame<730 or frame>810:
   for side in 'LR':
    ctrl=controls.matrix_world.inverted()@arm.matrix_world
    ds=[sticks.find_nearest(ctrl@arm.pose.bones['J_Bip_'+side+'_'+bone].head)[3] for bone in ('Thumb3','Index3','Middle3','Ring3')]
    grip.append(min(ds))
 if frame==735:
  # Move an upright crouched-adult shoulder envelope through the open centreline at seat height.
  for z in (.87,1.10,1.31):
   for x in (-.225,.225):
    for surf in (tree,pane):
     h=surf.ray_cast(V((x,1.55,z)),V((0,-1,0)),.98)
     if h[0] is not None:entry.append((z,x,h[3]))
print('Eye height cm',min(eyes)*100,max(eyes)*100,'fraction from bottom',[(e-sill)/(header-sill) for e in (min(eyes),max(eyes))])
print('Knee spacing cm',min(knees)*100,max(knees)*100,'boot gap and contact bounds',np.min(boots,0),np.max(boots,0))
print('Crown clearance cm',min(roof)*100,'glazing margin cm',min(front)*100,'helmet intersections',intersections[:3])
print('Grip, nearest distal finger joint to grip surface cm',min(grip)*100,max(grip)*100,'entry envelope contacts',entry)
assert min(eyes)>1.18 and max(eyes)<1.53 and max(knees)<.305 and not intersections and min(roof)>.030
assert min(b[0] for b in boots)>=0 and max(b[0] for b in boots)<.009 and max(b[1] for b in boots)<.09
assert not entry and max(grip)<.034
