"""Check the skinned LOD0 arms and hands against the cabin and controls at four samples per picture frame.
Run sample_operator_contact.py in Unreal, then pass its output folder and an optional report path
after -- on Blender's command line.
"""
from pathlib import Path
import gzip,json,math,sys
import bpy,numpy as np
from mathutils import Quaternion,Vector,Euler
from mathutils.bvhtree import BVHTree

args=sys.argv[sys.argv.index('--')+1:]
scratch=Path(args[0]);source=Path(__file__).resolve().parents[1]/'Source/Walker'
with gzip.open(scratch/'Hands.json.gz','rt') as f:data=json.load(f)
with gzip.open(source/'Loader_motion.json.gz','rt') as f:motion=json.load(f)
def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(path))
    obj=next(o for o in bpy.context.scene.objects if o.type=='MESH');mesh=obj.data
    mesh.calc_loop_triangles()
    points=np.array([obj.matrix_world@v.co for v in mesh.vertices])*[100,-100,100]
    return obj,points,[tuple(t.vertices) for t in mesh.loop_triangles]
def linear(row):
    x,y,z,w=row[3:7]
    return np.asarray(Quaternion((w,x,y,z)).to_matrix())@np.diag(row[7:10])
def bvh(verts,faces):return BVHTree.FromPolygons(verts,faces,all_triangles=True)
body,bind_points,faces=load(scratch/'Operator.fbx')
arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
for b in arm.data.bones:
    name=b.name.replace(' ','-')
    if name in data['bind']:
        pos=np.asarray(arm.matrix_world@b.head_local)*[100,-100,100]
        assert np.linalg.norm(pos-data['bind'][name][:3])<.002,(name,pos)
bones=data['bones'];indices={b:i for i,b in enumerate(bones)}
influences=[[] for _ in bones];keep={}
def arm_weight(v):
    return sum(g.weight for g in v.groups
               if body.vertex_groups[g.group].name.replace(' ','-').endswith(('UpperArm','Forearm','Hand'))
               or 'Finger' in body.vertex_groups[g.group].name)
selected={v.index for v in body.data.vertices if arm_weight(v)>.10}
faces=[tri for tri in faces if any(j in selected for j in tri)]
patch={j for tri in faces for j in tri}
for v in body.data.vertices:
    if v.index not in patch:continue
    weights=[(body.vertex_groups[g.group].name.replace(' ','-'),g.weight) for g in v.groups if g.weight>0.]
    idx=len(keep);keep[v.index]=idx
    for n,weight in weights:
        assert n in indices,(v.index,n)
        influences[indices[n]].append((idx,v.index,weight))
faces=[tuple(keep[j] for j in tri) for tri in faces if all(j in keep for j in tri)]
parts=[]
for name,group in zip(bones,influences):
    if not group:parts.append(None);continue
    ix,vertices,wt=np.array(group).T
    rest=data['bind'][name]
    local=(bind_points[vertices.astype(int)]-rest[:3])@np.linalg.inv(linear(rest)).T
    parts.append((ix.astype(int),wt[:,None],local))
def geo(name):
    _,v,f=load(source/('SM_Lantern_'+name+'.fbx'))
    return v,f
def seat_position(part,frame):
    sample=motion[str(frame)];base=sample['Carriage']
    rot=Euler(tuple(math.radians(i) for i in (-base[3],-base[4],base[5])),'XYZ').to_matrix()
    return np.asarray(rot.transposed())@(np.array(sample[part][:3])-base[:3])
sv,sf=geo('ControlSticks');hv,hf=geo('SwitchHousing');cv,cf=geo('CloseSwitch')
stick=bvh(sv,sf);housing=bvh(hv+seat_position('SwitchHousing',648),hf)
car,car_v,car_f=load(source/'SM_Lantern_Carriage.fbx')
side_faces=[]
for tri,face in zip(car.data.loop_triangles,car_f):
    pos=car_v[list(face)];center=pos.mean(axis=0)
    if (car.data.materials[tri.material_index].name=='TrainLivery' and abs(center[0])>33.
            and center[1]<-4. and 19.<center[2]<=78.1):
        side_faces.append(face)
assert side_faces
cheeks=bvh(car_v,side_faces);fixed_cab=[('carriage',bvh(car_v,car_f)),('shin guard',bvh(*geo('ShinGuard')))]
moving={}
for unit,labels in [('Canopy',['Canopy']),('HatchRod',['HatchRodPort','HatchRodStarboard']),
                    ('HatchCylinder',['HatchCylinderPort','HatchCylinderStarboard'])]:
    for name in labels:moving[name]=geo(unit)
def rotation(row):
    return Euler(tuple(math.radians(i) for i in (-row[3],-row[4],row[5])),'XYZ').to_quaternion()
def relative_pose(name,f):
    row=motion[str(f)]
    return rotation(row['Carriage']).inverted()@rotation(row[name]),seat_position(name,f)
last_geometry={};min_side_gap=1.e6
down=[];up=[];times=data['poses']
for i,pose in enumerate(times):
    frame=648+i/4.;lo=int(frame);fraction=frame-lo
    verts=np.zeros((len(keep),3))
    for row,part in zip(pose,parts):
        if part:
            ix,weight,local=part
            verts[ix]+=(local@linear(row).T+row[:3])*weight
    # The seat faces down the landing, half a turn from skeleton space.
    surface=verts*[-1.,-1.,1.]+seat_position('Pilot',lo)
    skin=bvh(surface,faces)
    for label,hardware in fixed_cab:
        assert not skin.overlap(hardware),(frame,label,'intersects pilot arms')
    for name,(v,f) in moving.items():
        q,a=relative_pose(name,lo);qq,b=relative_pose(name,min(984,lo+1))
        xyz=a+(b-a)*fraction;r=np.array(q.slerp(qq,fraction).to_matrix())
        signature=tuple(np.round(np.r_[xyz,r.ravel()],5))
        if name not in last_geometry or last_geometry[name][0]!=signature:
            last_geometry[name]=(signature,bvh(v@r.T+xyz,f))
        assert not skin.overlap(last_geometry[name][1]),(frame,name,'intersects pilot arms')
    if i%16==0:
        min_side_gap=min(min_side_gap,min(cheeks.find_nearest(Vector(v))[3] for v in surface))
    cap=cv+seat_position('CloseSwitch',lo)*(1.-fraction)+seat_position('CloseSwitch',min(984,lo+1))*fraction
    button=bvh(cap,cf)
    for label,object_tree in [('grips',stick),('collar',housing),('button',button)]:
        assert not skin.overlap(object_tree),(frame,label,'intersects pilot skin')
    if 764<=frame<=768 or frame==696:
        top=cap[cap[:,2]>=cap[:,2].max()-.21]
        gap=10*min(skin.find_nearest(Vector(pt))[3] for pt in top)
        (up if frame==696 else down).append(gap)
assert max(down)<1.6 and min(up)>3.,(up,down)
assert min_side_gap>3.,min_side_gap
result=dict(min_sampled_arm_vertex_to_cheek_cm=round(min_side_gap,2),poses=len(times),sample_rate_hz=96,mesh_intersections=0,
            pressed_pad_gap_mm=[round(min(down),2),round(max(down),2)],released_pad_gap_mm=round(up[0],2))
if len(args)>1:Path(args[1]).write_text(json.dumps(result,indent=2)+'\n')
print('VERIFIED_OPERATOR_CONTACT',result)
