"""Retarget the project's walk and performance captures onto Jay's native skeleton.

Distances are centimetres in the tunnel, with +Y forward. Solve the legs against
world contacts after the torso has moved, so singing can shift weight over a planted boot.
"""
from pathlib import Path
import gzip, json, math, struct
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import CubicSpline

source=Path(__file__).resolve().parents[1]/'Source'
j=json.loads((source/'joints.json').read_text()); ref,base=j['ref'],j['base']
with gzip.open(source/'performance_sources.json.gz','rt') as f: donors=json.load(f)
tim=json.loads((source/'timing.json').read_text())
fps=30; N=math.ceil(tim['duration']*fps)+1; t=np.arange(N)/fps
voice=gaussian_filter1d(np.interp(t,np.arange(len(tim['voice']))/24,tim['voice']),18)
beats=np.interp(t,tim['beats'],np.arange(len(tim['beats'])))
def ease(x):
    x=np.clip(x,0,1);return x*x*(3-2*x)
def window(start,end,rise,fall):
    return ease((t-start)/rise)*ease((end-t)/fall)
def unit(x):return x/np.maximum(1e-9,np.linalg.norm(x,axis=-1,keepdims=True))
def mult(v):return np.broadcast_to(v,(N,len(v))).copy()
def blend(a,b,w):return a+(b-a)*np.asarray(w)[...,None]
def angles(x=0,y=0,z=0):
    return R.from_euler('xyz',np.stack(np.broadcast_arrays(x+0*t,y+0*t,z+0*t),1),degrees=True)
def towards(a,b):
    a,b=unit(a),unit(b)
    return R.from_quat(unit(np.column_stack((np.cross(a,b),1+np.sum(a*b,axis=-1)))))
def smooth_track(v,sigma=.9):return gaussian_filter1d(v,sigma,axis=0,mode='nearest')
def series(x,rate=1):
    return CubicSpline(np.linspace(0,t[-1],len(x)),x,bc_type='natural')(t)*rate

# Preserve the stations at which the editor placed each dramatic beat. Each
# departure accelerates into a step, and each arrival decelerates onto a support.
route=[(1,15,694.2),(36,53,1588.5),(77,93,2397.2),(119,137,3335.5),
       (156,172,4160.7),(196,211,4929.2),(235,256,6080.4),(274,293,7107.6),
       (316,332,7928.8),(345,357,8341.)]
travel=np.zeros(N);walk=np.zeros(N);last=0.
for a,b,mark in route:
    stride=window(a,b,1.45,1.85)
    progression=np.cumsum(stride*(1+.07*np.sin(.89*t)+.05*np.sin(.42*t+.9)))
    travel+=(mark-last)*progression/progression[-1];last=mark;walk+=stride
from ballast import surface
route_x=28*np.sin(travel/1775.)+10*np.sin(travel/714.)
ground=np.maximum(0,surface(route_x*.01,travel*.01))
stride_scale=.40
position={'walk':travel/(450*stride_scale),'idle':t/7.56667}
for i,k in enumerate(['cool','groove','lyric']):
    position[k]=beats/(24.5+i*2.2)+.018*np.sin(t*.21)+i*.247
def sample(name):
    d=donors[name];arr=np.array(d['frames']);refworld=d['reference'];names=d['names']
    # Remove the walk's extracted translation before wrapping the two-stride clip.
    if name=='walk':
        arr[:,:,:3]-=np.linspace(0,450,len(arr))[:,None,None]*np.array([0.,1.,0.])
    halfturn=name not in ('walk','idle')
    basis=R.from_euler('z',180 if halfturn else 0,degrees=True)
    phase=position[name]%1.
    def evaluate(p):
        w=np.clip(p,0,1)*(len(arr)-1);i=w.astype(int);f=(w-i)[:,None,None]
        a=arr[i];b=arr[np.minimum(i+1,len(arr)-1)].copy()
        b[:,:,3:]*=np.where((a[:,:,3:]*b[:,:,3:]).sum(2)<0,-1.,1.)[:,:,None]
        res=a+(b-a)*f;res[:,:,3:]=unit(res[:,:,3:]);return res
    if name in ('walk','idle'):data=evaluate(phase)
    else:
        # Skip the seam by overlapping the last 0.95 seconds with the beginning.
        p=.12+.88*phase;data=evaluate(p);other=evaluate(p-.88)
        other[:,:,3:]*=np.where((data[:,:,3:]*other[:,:,3:]).sum(2)<0,-1.,1.)[:,:,None]
        data+=ease((p-.88)/.12)[:,None,None]*(other-data);data[:,:,3:]=unit(data[:,:,3:])
    out={}
    for i,k in enumerate(names):
        r0=R.from_quat(refworld[k][3:]); delta=basis*(R.from_quat(data[:,i,3:])*r0.inv())*basis.inv()
        out[k]=(basis.apply(data[:,i,:3]),delta.as_rotvec())
    return out
poses={k:sample(k) for k in donors}
# Allow the performance to build from a quiet verse into a more expansive chorus.
chorus=np.maximum.reduce([window(a,b,4,4) for a,b in [(55,109),(176,215),(267,308)]])
rng=np.random.default_rng(943)
centres=np.arange(0,t[-1]+20,13.9)
phrase_mix=np.stack([np.interp(t,centres,rng.uniform(.04,1,len(centres))) for _ in range(3)],1)
phrase_mix[:,2]*=.7+.7*chorus
phrase_mix=gaussian_filter1d(phrase_mix,26,axis=0);phrase_mix/=phrase_mix.sum(1,keepdims=True)
def capture(values,walk_part,express):
    moving=blend(values['idle'],values['walk'],walk_part)
    sung=sum(values[k]*phrase_mix[:,i,None] for i,k in enumerate(('cool','groove','lyric')))
    return blend(moving,sung,express)
body_factor=(.49+.27*chorus+.13*voice)*(1-.71*walk)
arm_factor=(.58+.26*chorus+.12*voice)*(1-.75*walk)
def segment(start,end,w=arm_factor):
    coords={k:unit(data[end][0]-data[start][0]) for k,data in poses.items()}
    return unit(smooth_track(capture(coords,walk,w)))
def delta(bone):
    return smooth_track(capture({k:d[bone][1] for k,d in poses.items()},walk,body_factor),1.4)
def hip_offset(k):
    data=poses[k]['hips'][0]
    return data-np.mean(data,axis=0)
shift=capture({k:hip_offset(k) for k in poses},walk,body_factor)
# A held thought changes his support leg, followed by his ribs and shoulders.
shift[:,0]+=series(rng.uniform(-3.4,3.4,91))*(1-walk)
breath=.58*np.sin(2*np.pi*(t/3.7+.095*np.sin(t*.48)))+.30*np.sin(t*1.02)
shift[:,2]=shift[:,2]*(.48+.15*walk)-4.8+.59*breath
shift[:,1]*=.64
shift[:,2]+=smooth_track(ground,4)
def phrase(a,b):return window(a,b,(b-a)*.29,(b-a)*.42)
look=series(rng.uniform(-11,11,104))
gaze=look+19*phrase(40,47)-24*phrase(132,146)+14*phrase(187,197)-19*phrase(237,246)+22*phrase(342,358)
pitch=series(rng.uniform(-5,5,106))+6*phrase(117,128)-7*phrase(242,250)
bodyturn=series(rng.uniform(-8,8,70))+.21*gaze
tracks={};world={}
def fk(k):
    if k not in world:
        par=ref[k][0]
        if par not in ref:
            world[k]=(mult(ref[k][2][:3]),R.from_quat(mult(ref[k][2][3:])))
        else:
            pp,pr=fk(par);p,q=tracks.get(k,(mult(base[k][:3]),mult(base[k][3:])))
            world[k]=(pp+pr.apply(p*100),pr*R.from_quat(q))
    return world[k]
def refrot(k):return R.from_quat(ref[k][2][3:])
def set_world(k,w,p=None):
    par=ref[k][0];lp=mult(base[k][:3]) if p is None else p
    tracks[k]=(lp,(fk(par)[1].inv()*w).as_quat());world.pop(k,None)
def direct(k,child,target):
    par=ref[k][0];neutral=fk(par)[1]*R.from_quat(mult(base[k][3:]))
    v=neutral.apply(mult(ref[child][1][:3]));set_world(k,towards(v,target)*neutral)
h='J_Bip_C_Hips';par=ref[h][0]
hiprot=angles(0,0,bodyturn*.26)*R.from_rotvec(delta('hips')*.84)*refrot(h)
set_world(h,hiprot,mult(base[h][:3])+fk(par)[1].inv().apply(shift*.01))
for name,src,amount in [('Spine','spine',.77),('Chest','chest',.84),('UpperChest','chest',1),('Neck','neck',1),('Head','head',1)]:
    k='J_Bip_C_'+name; head=name in ('Head','Neck');d=delta(src)
    depth={'Spine':.34,'Chest':.64,'UpperChest':1.,'Neck':1.,'Head':1.}[name]
    by=bodyturn*depth if not head else gaze*(1 if name=='Head' else .60)
    add=angles(pitch*(1 if name=='Head' else .48) if head else breath*1.36*depth,
               series([0,1,-2,3,-1,2,0],.75)*depth,by)
    set_world(k,add*R.from_rotvec(d*amount)*refrot(k))

# Arm phrases are reaches with a beginning, a hold and a recovery. Solve the
# elbow from the reach and the captured elbow plane, keeping native bone lengths.
events={'L':[(21,25.7,'open'),(57,63.2,'heart'),(88,95,'offer'),(111,115,'open'),(135,144,'glass'),
             (174,183,'heart'),(208,215,'offer'),(239,246,'open'),(270,279,'glass'),(302,308,'heart'),(335,341,'offer')],
        'R':[(29,34,'heart'),(65,71,'offer'),(96,103,'open'),(126,131,'open'),(149,156,'heart'),
             (186,193,'glass'),(219,227,'open'),(253,260,'heart'),(285,293,'offer'),(315,322,'open'),(347,355,'heart')]}
def bend_point(origin,end,pole,upper,lower):
    delta=end-origin;direc=unit(delta);dist=np.clip(np.linalg.norm(delta,axis=1),abs(upper-lower)+.05,upper+lower-.11)
    along=(upper*upper-lower*lower+dist*dist)/(2*dist)
    normal=unit(pole-direc*np.sum(direc*pole,axis=1,keepdims=True))
    return origin+direc*along[:,None]+normal*np.sqrt(np.maximum(0,upper*upper-along*along))[:,None], origin+direc*dist[:,None]
for side,sign in [('L',1),('R',-1)]:
    prefix='J_Bip_'+side+'_'
    clav,arm,elbow,hand=[prefix+n for n in ('Shoulder','UpperArm','LowerArm','Hand')]
    # Drive the clavicle only part way from its bind pose, then let the arm move independently.
    shoulder_dir=segment(side+'shoulder',side+'arm',body_factor)
    neutral=fk(ref[clav][0])[1]*R.from_quat(mult(base[clav][3:]))
    direct(clav,arm,unit(blend(unit(neutral.apply(mult(ref[arm][1][:3]))),shoulder_dir,.58)))
    origin=fk(arm)[0]
    l1=np.linalg.norm(ref[elbow][1][:3])*100;l2=np.linalg.norm(ref[hand][1][:3])*100
    upper=segment(side+'arm',side+'elbow');lower=segment(side+'elbow',side+'hand')
    dest=origin+upper*l1+lower*l2
    amount=np.zeros(N)
    locations={'heart':(sign*5,19,132),'open':(sign*40,22,104),'offer':(sign*28,37,121),'glass':(sign*28,32,143)}
    for a,b,n in events[side]:
        w=phrase(a,b)*(.85 if n=='heart' else .74)
        target=mult(locations[n])+shift;dest=blend(dest,target,w);amount+=w
    dest[:,0]=sign*np.maximum(5.2+10*ease((115-dest[:,2])/15),dest[:,0]*sign)
    # A relaxed elbow sits just outside the ribs.
    pole=upper+mult([sign*.20,-.13,-.16])
    joint,end=bend_point(origin,dest,pole,l1,l2)
    direct(arm,elbow,joint-origin);direct(elbow,hand,end-joint)
    wrist_dir=segment(side+'hand',side+'knuckle')
    # Preserve the glove's natural palm orientation while allowing follow-through at the wrist.
    child=prefix+'Middle1';parq=fk(elbow)[1]*R.from_quat(mult(base[hand][3:]))
    wrist_rest=unit(parq.apply(mult(ref[child][1][:3])))
    direct(hand,child,unit(blend(wrist_rest,wrist_dir,.35)))
    for finger,fold in [('Index',.68),('Middle',.80),('Ring',.91),('Little',1.)]:
        for ii in (1,2,3):
            k=prefix+finger+str(ii)
            if k not in ref:continue
            # Curl in the relaxed palm plane, lessening as the hand opens.
            rest=R.from_quat(mult(base[k][3:]))
            plane_world=angles(y=sign*(6+3*ii)*fold*(1-.93*amount)+sign*1.8*np.sin(t*.8+ii))
            bindpar=refrot(ref[k][0]);q=(rest*(bindpar.inv()*plane_world*bindpar)).as_quat()
            tracks[k]=(mult(base[k][:3]),q)

# Native walk contains heel strike, toe-off, hip drop and arm opposition. Keep
# its planted foot fixed in the tunnel when mapping its 4.5 m capture to Jay's stride.
boot_bounds=json.loads((source/'boot_geometry.json').read_text())
walkpose=poses['walk']
for side,sign in [('L',1),('R',-1)]:
    prefix='J_Bip_'+side+'_';thigh,knee,foot,toe=[prefix+n for n in ('UpperLeg','LowerLeg','Foot','ToeBase')]
    cap=walkpose[side+'foot'][0]; bind=ref[foot][2]
    delta_rot=walkpose[side+'foot'][1]*walk[:,None]*np.array([.60,.42,.38])
    ankle_rot=R.from_rotvec(delta_rot)*refrot(foot)
    target=np.column_stack((sign*12.7+(cap[:,0]-sign*3.5)*.53,cap[:,1]*stride_scale+sign*3.6,np.zeros(N)))
    # Transform the hull of the actual boot sole, including its toe cap and heel.
    # Fit its lowest point to the local ballast under that point.
    clearance_z=np.full(N,-1.e5)
    for point in refrot(foot).inv().apply(np.asarray(boot_bounds[side])-bind[:3]):
        offset=ankle_rot.apply(mult(point))
        pavement=np.maximum(-.05,surface((route_x+target[:,0]+offset[:,0])*.01,(travel+target[:,1]+offset[:,1])*.01))
        clearance_z=np.maximum(clearance_z,pavement-offset[:,2])
    captoe=walkpose[side+'toe'][0]
    clearance=np.maximum(0,np.minimum(cap[:,2]-7.5,captoe[:,2]-.65))
    target[:,2]=clearance_z+.51*clearance*walk-.12
    hip=fk(thigh)[0]
    len1=np.linalg.norm(ref[knee][1][:3])*100;len2=np.linalg.norm(ref[foot][1][:3])*100
    pole=unit(blend(mult([sign*.105,1.,0]),segment(side+'thigh',side+'knee',np.zeros(N)),.18))
    joint,end=bend_point(hip,target,pole,len1,len2)
    direct(thigh,knee,joint-hip);direct(knee,foot,end-joint);set_world(foot,ankle_rot)
    err=np.linalg.norm(end-target,axis=1);print(side,'ankle IK residual cm',np.percentile(err,[50,99,100]))
# Short eye movements lead deliberate head turns and then settle on a fixation.
head_joint='J_Bip_C_Head';eye_rng=np.random.default_rng(207)
gaze_x=np.zeros(N);gaze_z=np.zeros(N);at=.38;previous=np.zeros(2)
while at<t[-1]:
    target=eye_rng.uniform([-3.7,-1.8],[3.7,2.3])
    arrival=ease((t-at)/.16)
    gaze_x+=(target[0]-previous[0])*arrival;gaze_z+=(target[1]-previous[1])*arrival
    previous=target;at+=eye_rng.uniform(1.5,4.3)
ahead=np.interp(t+.25,t,gaze)-gaze
for side in 'LR':
    eye_joint='J_Adj_'+side+'_FaceEye'
    relative=refrot(head_joint).inv()*angles(gaze_z,0,gaze_x+ahead*.82)*refrot(head_joint)
    q=relative*R.from_quat(mult(base[eye_joint][3:]))
    tracks[eye_joint]=(mult(base[eye_joint][:3]),q.as_quat())
head=fk('J_Bip_C_Head')[0].copy();eye=fk('J_Adj_L_FaceEye')[0];head[:,2]=(eye[:,2]+head[:,2])*.5
display=np.arange(math.ceil(tim['duration']*24)+1)/24
def at24(v):return np.interp(display,t,v)
(source/'journey.json').write_text(json.dumps(dict(y=at24(travel).round(3).tolist(),walk=at24(walk).round(3).tolist(),head=np.stack([at24(col) for col in head.T],1).round(3).tolist()),separators=(',',':')))
with gzip.open(source/'performance.bin.gz','wb',compresslevel=4) as f:
    header=json.dumps(dict(frames=N,fps=fps,bones=list(tracks))).encode()
    f.write(struct.pack('<I',len(header))+header)
    for p,q in tracks.values():
        assert np.isfinite(p).all() and np.isfinite(q).all()
        f.write(np.asarray(np.c_[p,q],dtype='<f4').tobytes())
for bone in ['J_Bip_C_Hips','J_Bip_C_Head','J_Bip_L_Hand','J_Bip_R_Hand']:
    print('Pose extents',bone,np.percentile(fk(bone)[0],[1,99],axis=0).round(2))
