"""Evaluate independent meshes across the recorded track in native rig coordinates."""
import sys,json,gzip,math
from pathlib import Path
from collections import defaultdict
from tempfile import gettempdir
import fcl,numpy as np
from scipy.spatial.transform import Rotation
here=Path(__file__).resolve().parent
motion=json.load(gzip.open(here.parents[1]/'Source/EX47E_Industrial/Articulation.json.gz','rt'))
geo=np.load(Path(gettempdir())/'ex47i/parts.npz');objects={}
def make(name,mesh,scale=(1,1,1),filter=None):
    vertices=geo[mesh]*np.array(scale)
    faces=geo[mesh+'_tri'];faces=faces if filter is None else faces[filter]
    model=fcl.BVHModel();model.beginModel(len(vertices),len(faces))
    model.addSubModel(vertices,faces);model.endModel();obj=fcl.CollisionObject(model);objects[name]=obj
    return obj
def rotate(row):
    return Rotation.from_euler('xyz',[-row[3],-row[4],row[5]],degrees=True).as_matrix()
def place(obj,r,t):obj.setTransform(fcl.Transform(r,t))
def tf(row):return rotate(row),np.array(row[:3])*.01
def collision(a,b):
    return fcl.collide(objects[a],objects[b],fcl.CollisionRequest(),fcl.CollisionResult())>0
def gap(a,b):
    return fcl.distance(objects[a],objects[b],fcl.DistanceRequest(),fcl.DistanceResult())
first=motion['648'];sides=['Port','Starboard'];bad=defaultdict(list);worst={};ground=[];stance=[]
def check(a,b,tag):
    if collision(a,b):bad[(a,b)].append(tag)
def monitor_min(a,b):
    worst[(a,b)]=min(worst.get((a,b),100),gap(a,b))
for n in ('Carriage','ShinGuard','Canopy','Monitor'):make(n,n)
make('Cab hard surfaces','Carriage',filter=~geo['cab_rubber'])
for side in sides:
    for key in ('Lamp','Gimbal','Hand','UpperArm','Gauntlet','Foot','Thigh','Shin'):
        n=key+side;mesh=key+'Port' if key in ('Lamp','Gimbal') else n
        make(n,mesh,first[n][6:])
def local_points(side):
    return np.concatenate([geo['Foot'+side]]+[geo['Toe'+str(i)]+[(i-1)*.182,-.248,.004] for i in range(3)])
points={s:local_points(s) for s in sides}
for frame,rig in motion.items():
    floor=[]
    car,origin=tf(rig['Carriage'])
    for n,obj in objects.items():
        if n in rig:place(obj,*tf(rig[n]))
    check('Canopy','ShinGuard',frame)
    place(objects['Monitor'],car,origin+car@np.array([.39251,-.54394,1.11163]))
    for side in sides:
        for part in ('Lamp','Gimbal'):
            n=part+side
            for other in ('Carriage','Canopy','UpperArm'+side,'Gauntlet'+side):
                check(n,other,frame)
        for part in ('Gauntlet','Hand'):
            for other in ('Carriage','Canopy','Thigh'+side):check(part+side,other,frame)
        r,t=tf(rig['Foot'+side]);roll=np.radians(-rig['Foot'+side][3])
        height=t[2]*100+2902-14*np.cos(roll)+min(-64*np.sin(roll),34*np.sin(roll))
        h=np.clip((height-5.)/14.,0,1)
        samples=[geo['Foot'+side]]
        for i in range(3):
            deg=(5.6-.9*abs(i-1))*h**2*(3-2*h)
            samples.append(Rotation.from_euler('x',deg,degrees=True).apply(geo['Toe'+str(i)])+[(i-1)*.182,-.248,.004])
        floor.append((np.concatenate(samples)@r[2]+t[2]).min()+29.02)
        if rig['Foot'+side][3:5]==[0,0] and abs(t[2]+28.88)<.001:stance.append(floor[-1])
    ground.append(min(floor))
print('Cycle intersection frame counts',[(p,len(f),f[:2]) for p,f in bad.items()])
print('Ground range on supporting shoe, cm',min(ground)*100,max(ground)*100,'standing',min(stance)*100,max(stance)*100)
# Validate hard surfaces separately from the perimeter pressure seal.
identity=np.eye(3);zero=np.zeros(3);place(objects['Cab hard surfaces'],identity,zero)
car_r,car_t=tf(first['Carriage']);fair_r,fair_t=tf(first['ShinGuard'])
place(objects['ShinGuard'],car_r.T@fair_r,car_r.T@(fair_t-car_t))
for angle in np.arange(0,97.01,.5):
    place(objects['Canopy'],Rotation.from_euler('x',-angle,degrees=True).as_matrix(),[0,-.36,1.64])
    check('Canopy','Cab hard surfaces',angle)
    check('Canopy','ShinGuard',angle)
# Independent override sweep, including the closest arm posture and the open canopy.
for f in (696,860,895,950):
    rig=motion[str(f)];car,origin=tf(rig['Carriage'])
    place(objects['Carriage'],car,origin);place(objects['Canopy'],*tf(rig['Canopy']))
    for side in sides:
        place(objects['UpperArm'+side],*tf(rig['UpperArm'+side]))
        _,lightpos=tf(rig['Lamp'+side])
        for pan in range(-35,36,5):
            for tilt in range(-50,21,5):
                yoke=car@Rotation.from_euler('z',pan,degrees=True).as_matrix()
                lamp=yoke@Rotation.from_euler('x',-tilt,degrees=True).as_matrix()
                place(objects['Lamp'+side],lamp,lightpos);place(objects['Gimbal'+side],yoke,lightpos)
                for a in ('Lamp','Gimbal'):
                    for b in ('Carriage','Canopy','UpperArm'+side):check(a+side,b,(f,pan,tilt))
print('All tests',[(p,len(v),v[:3]) for p,v in bad.items()],flush=True)
assert not bad and min(ground)>-.00005 and max(ground)<.006
