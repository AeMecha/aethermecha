"""Sample both exported hatch linkages in Blender. An optional path after -- saves the report."""
from pathlib import Path
import sys,json,math
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
a=Path(__file__).resolve().parent
sys.path.insert(0,str(a))
from walker_hatch import PIVOT,upper_pin,lower_pin
source=a.parents[0]/'Source/Walker'
def geometry(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(source/('SM_Lantern_'+name+'.fbx')))
    ob=next(o for o in bpy.context.selected_objects if o.type=='MESH')
    mesh=ob.data;mesh.calc_loop_triangles();pts=[]
    for v in mesh.vertices:
        x,y,z=ob.matrix_world@v.co;pts.append(Vector((x,-y,z)))
    faces=[tuple(t.vertices) for t in mesh.loop_triangles]
    return pts,faces
def tree(v,f):return BVHTree.FromPolygons(v,f,all_triangles=True)
def posed(geo,mat,trans):
    vs,fs=geo
    return tree([mat@x+trans for x in vs],fs)
def moving(name):
    vs,fs=geometry(name)
    # Allow only the journal at the bolt itself to seat in its clevis.
    return vs,[f for f in fs if max(vs[i].z for i in f)<-.069]
fixed=[(name,tree(*geometry(name))) for name in ('Carriage','ShinGuard')]
glass=geometry('Canopy');barrel=moving('HatchCylinder');rod=moving('HatchRod')
collisions=[];spans=[]
for step in range(195):
    r=Matrix.Rotation(math.radians(-step*.5),3,'X');shell=posed(glass,r,Vector(PIVOT))
    for side in (-1,1):
        base=Vector(lower_pin(side));tip=Vector(PIVOT)+r@Vector(upper_pin(side));d=tip-base;spans.append(d.length)
        for name,geom,trans,direction in [('barrel',barrel,base,d),('rod',rod,tip,-d)]:
            act=posed(geom,Matrix.Rotation(math.atan2(direction.y,-direction.z),3,'X'),trans)
            for other,bvh in [*fixed,('Canopy',shell)]:
                pairs=act.overlap(bvh)
                if pairs:collisions.append([step,side,name,other,len(pairs)])
print('COLLISION SWEEP',len(collisions),collisions[:12], 'SPAN',min(spans),max(spans),flush=True)
report={'samples':195,'tested_side_count':2,'intersections':len(collisions),'minimum_rod_engagement_mm':round(1000*(.685+.688-max(spans)),1),'range_mm':[round(1000*min(spans),1),round(1000*max(spans),1)]}
if '--' in sys.argv:
    Path(sys.argv[sys.argv.index('--')+1]).write_text(json.dumps(report,indent=2)+'\n')
assert min(spans)>.685 and report['minimum_rod_engagement_mm']>55,report
if collisions:raise AssertionError(collisions[:12])
