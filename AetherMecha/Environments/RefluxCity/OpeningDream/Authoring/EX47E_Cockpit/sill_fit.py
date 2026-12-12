"""Check the pressure pane and ram envelope using the actual assembled geometry."""
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import defaultdict
scene=bpy.context.scene;obj=bpy.data.objects;can=obj['Canopy'];cab=obj['Carriage']
def geometry(o,slots=None):
    m=o.data
    return [v.co.copy() for v in m.vertices],[p.vertices[:] for p in m.polygons if slots is None or m.materials[p.material_index].name in slots]
def bvh(shape,matrix=None):
    vertices,faces=shape
    return BVHTree.FromPolygons([matrix@v for v in vertices] if matrix else vertices,faces)
def corners(shape):
    v,f=shape
    return np.array([v[i][:] for i in set(i for p in f for i in p)])
front=corners(geometry(can,{'Windshield'}));bottom=front[front[:,2]<front[:,2].min()+.00001];width=np.ptp(bottom[:,0])
assert len(bottom)>=38 and width>.695 and np.ptp(bottom[:,1])<.00001
# Parallel lower glazing, sampled from exported vertices at each full-width station.
low=front[front[:,2]<front[:,2].min()+.23]
slope,bias=np.polyfit(low[:,2],low[:,1],1)
assert max(abs(low[:,1]-(low[:,2]*slope+bias)))<.00002
inner=corners(geometry(can,{'GlassInner'}))
lower=inner[inner[:,2]<inner[:,2].min()+.23]
depth=abs(lower[:,1]-(lower[:,2]*slope+bias))
# The exposed edge joins the two skins. Its outer vertices lie on the front plane.
assert np.all((depth<.00002)|(abs(depth-.012)<.00002)) and np.count_nonzero(depth>.011)>100
parts=['Lamp','Gimbal','UpperArm','Gauntlet'];geo={};trees={}
for side in ('Port','Starboard'):
    for part in parts+['HatchCylinder','HatchRod']:
        k=part+side;geo[k]=geometry(obj[k])
geo['Circuit']=geometry(cab,{'Coolant','Sleeve'})
hits=defaultdict(list);ranges=[]
for fr in range(648,985):
    scene.frame_set(fr)
    for side in ('Port','Starboard'):
        for part in parts+['HatchCylinder','HatchRod']:
            k=part+side;trees[k]=bvh(geo[k],obj[k].matrix_world)
        if side=='Port':trees['Circuit']=bvh(geo['Circuit'],cab.matrix_world)
        a,b=[obj[k+side] for k in ('HatchCylinder','HatchRod')]
        span=(a.matrix_world.translation-b.matrix_world.translation).length;ranges.append(span)
        for rod in (a,b):
            for other in [k+side for k in parts]+['Circuit']:
                if trees[rod.name].overlap(trees[other]):hits[(rod.name,other)].append(fr)
print('Straight sill width cm',round(width*100,1),'depth range mm',np.ptp(bottom[:,1])*1000,'hydraulic span cm',100*min(ranges),100*max(ranges),'intersections',[(k,len(v)) for k,v in hits.items()],flush=True)
assert not hits
