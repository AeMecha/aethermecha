"""Test the complete seated character against the moving laminate, including the knee clearance."""
import bpy,numpy as np,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
s=bpy.context.scene;obs=bpy.data.objects;car=obs['Carriage'];can=obs['Canopy']
rig=next(o for o in s.objects if o.type=='ARMATURE')
body=next(o for o in rig.children if o.type=='MESH')
glass=can.data
faces=[f.vertices[:] for f in glass.polygons if glass.materials[f.material_index].name in ('Windshield','GlassInner')]
pane=BVHTree.FromPolygons([v.co[:] for v in glass.vertices],faces)
dg=bpy.context.evaluated_depsgraph_get();b=body.evaluated_get(dg).data;bf=[p.vertices[:] for p in b.polygons]
knees=[];hits=[];size=len(b.vertices);vertices=np.empty((size,3),np.float32)
for fr in range(648,985):
    s.frame_set(fr);m=body.evaluated_get(dg).data;m.vertices.foreach_get('co',vertices.ravel())
    tf=np.asarray(can.matrix_world.inverted()@body.matrix_world)
    xyz=vertices@tf[:3,:3].T+tf[:3,3]
    if pane.overlap(BVHTree.FromPolygons(xyz,bf)):hits.append(fr)
    if fr in (812,820,847,878,910,950,980):
        cab=np.asarray(car.matrix_world.inverted()@body.matrix_world)
        loc=vertices@cab[:3,:3].T+cab[:3,3]
        group=(loc[:,2]>.50)&(loc[:,2]<.71)&(loc[:,1]>.39)
        pts=xyz[group];assert len(pts)>60
        knees.append(min(pane.find_nearest(Vector(p))[3] for p in pts[::5]))
out={'poses':337,'pilot_intersections':len(hits),'knee_to_glazing_cm':round(min(knees)*100,2)}
print('EX47 OPERATOR',out)
assert not hits and min(knees)>.035
(Path(__file__).resolve().parents[2]/'Source/EX47E_Industrial/OperatorClearance.json').write_text(json.dumps(out,indent=2)+'\n')
