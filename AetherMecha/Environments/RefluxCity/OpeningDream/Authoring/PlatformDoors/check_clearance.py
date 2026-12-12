"""Probe the four stair feet against the actual deck and check separation from the moving mech."""
from pathlib import Path
import gzip,json,math
import bpy,numpy as np
from mathutils import Vector,Euler
from mathutils.bvhtree import BVHTree
import sys
src=Path(__file__).resolve().parents[2]/'Source/Walker'
with gzip.open(src/'Loader_motion.json.gz','rt') as g:motion=json.load(g)
origin=np.array([-5480,9300,-2902]);mount=np.array(motion['648']['Stairs'][:3])-origin
def load(name):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(src/('SM_Lantern_'+name+'.fbx')))
    ob=next(o for o in bpy.context.scene.objects if o.type=='MESH' and not o.name.startswith('UCX_'))
    m=ob.data;m.calc_loop_triangles()
    return np.array([ob.matrix_world@v.co for v in m.vertices])*[100,-100,100],[tuple(t.vertices) for t in m.loop_triangles]
def bvh(v,f):return BVHTree.FromPolygons(v,f,all_triangles=True)
lv,lf=load('ServiceLanding');landing=bvh(lv,lf)
v,f=load('Stairs');sv=v+mount;stairs=bvh(sv,f);left=sv.min(0);right=sv.max(0)
# Floor and the soleplate bottoms are probed independently from opposite directions.
support=[]
for x in [mount[0]+(-13+8.1),mount[0]+(124.-8.1)]:
    for y in [-155-(-154+9.1),-155-(-47-9.5)]:
        y+=mount[1]
        hi=landing.ray_cast(Vector((x,y,7)),Vector((0,0,-1)),30.)[0]
        lo=stairs.ray_cast(Vector((x,y,-4)),Vector((0,0,1)),12.)[0]
        assert hi and lo,(x,y,hi,lo)
        support.append(round(lo.z-hi.z,3))
assert max(map(abs,support))<.12,support
def meshname(n):
    if n.startswith('Hose'):return 'PressureHose'
    if n.startswith('Ram'):return 'Piston'
    if n.startswith(('Hand','Foot')):return n
    return n.removesuffix('Port').removesuffix('Starboard')
parts={n:meshname(n) for n in motion['648'] if not n.startswith(('Spot','Beam')) and n not in ['Pilot','Stairs','CabLight','Telemetry']}
data={n:load(n) for n in set(parts.values())}
hits=[];broad=0;minimum=1.e10; tread_support=[];old_min=1.e10
for i in range(648,985):
    for n,m in parts.items():
        row=motion[str(i)][n];q=Euler(tuple(map(math.radians,[-row[3],-row[4],row[5]])),'XYZ')
        verts,faces=data[m];p=(verts*row[6:9])@np.array(q.to_matrix()).T+np.array(row[:3])-origin
        old_min=min(old_min,left[0]-p[:,0].max())
        p[:,0]-=185
        minimum=min(minimum,left[0]-p[:,0].max())
        if n.startswith('Foot'):
            center=p.mean(0)
            floor=landing.ray_cast(Vector((center[0],center[1],10)),Vector((0,0,-1)),25)[0]
            assert floor is not None,(i,n,'missing floor under sole')
            tread_support.append(round(floor.z,3))
        if np.any(p.max(0)<left) or np.any(p.min(0)>right):continue
        broad+=1
        if stairs.overlap(bvh(p,faces)):hits.append((i,n))
report=dict(anchored_platform_posts=len(support),post_to_deck_gap_cm=support,minimum_lateral_gap_cm=round(minimum,2),previous_lateral_gap_cm=round(old_min,2),floor_height_range_cm=[min(tread_support),max(tread_support)],mech_frames=337,checked_parts=len(parts),broad_phase_pairs=broad,intersections=hits[:15])
print('DOCK',report,flush=True)
assert not hits and minimum>135,report
if '--' in sys.argv:Path(sys.argv[sys.argv.index('--')+1]).write_text(json.dumps(report,indent=2)+'\n')
