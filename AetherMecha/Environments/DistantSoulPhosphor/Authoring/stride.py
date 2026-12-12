"""Fit captured steps to the two routes and retain the duet's recorded upper-body motion."""
from pathlib import Path
import gzip,json,math,struct,sys
import numpy as np
from scipy.spatial.transform import Rotation as Rot
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import ConvexHull
src=Path(__file__).resolve().parents[1]/'Source'
env=src.parents[1]
crowd=env/'DistantSoulCounterpoint/Source'
woods=env/'Nightwood/Source'
tunnel=env/'RefluxCity/DreamsTunnel/Source'
sys.path.insert(0,str(tunnel.parent/'Authoring'));from ballast import surface
def data(p):return json.loads(p.read_text())
def normalize(a):return a/np.maximum(1e-9,np.linalg.norm(a,axis=-1,keepdims=True))
def smooth(a):
    a=np.clip(a,0,1);return a*a*(3-2*a)
def interp(c,v,p):return np.column_stack([np.interp(c,p,col) for col in v.T])
native=data(crowd/'cut.json');trail=np.array(data(env/'DistantSoulUndergrowth/Source/trail.json'));jay=data(tunnel/'journey.json')
beats=np.array(data(env/'DistantSoulUndergrowth/Source/timing.json')['beats'])
with gzip.open(tunnel/'performance_sources.json.gz','rt') as fd:walk=json.load(fd)['walk']
take=np.asarray(walk['frames'],float)
take[:,:,:3]-=np.linspace(0,450,len(take))[:,None,None]*[0,1,0]
def terrain(is_forest,x,y):
    if not is_forest:return np.maximum(-.05,surface(x*.01,y*.01))
    x=x*.01;y=-y*.01
    return 100*np.clip((np.hypot(x,y)-2.2)/5,0,1)*(.26*np.sin(.53*x+.27*y)+.21*np.cos(.48*y-.17*x)+.09*np.sin(1.13*x-.32*y))-.5
def role(name):
    forest=name=='Lhaeira';speed=native['speed'][name]
    ref=data(woods/'cast_motion.json')['target'] if forest else data(tunnel/'joints.json')['ref']
    with gzip.open(crowd/(name+'.motion.gz'),'rb') as fd:
        h=json.loads(fd.read(struct.unpack('<I',fd.read(4))[0]));N=h['frames']
        original={b:np.frombuffer(fd.read(N*28),'<f4').reshape(N,7) for b in h['bones']}
    t=np.arange(N)/30/speed
    old=np.interp(t,np.arange(len(trail))/24,trail[:,1]) if forest else np.interp(t,np.arange(len(jay['y']))/24/speed,jay['y'])
    # The singer in view takes longer steps. Both keep walking between appearances.
    active=np.zeros(N)
    for a,b in ((10,27),(50,62),(99,159),(176,199),(209,229.42)):
        active=np.maximum(active,smooth((t-a+1.2)/2.4)*smooth((b+1.2-t)/2.4))
    if not forest:active=1-active
    pace=(.32+.68*active)*(1.+.08*np.sin(t*.27)+.035*np.cos(t*.88))
    integral=np.cumsum(pace)-pace[0];end=5506/24
    dist=integral*np.interp(end,t,old)/np.interp(end,t,integral)
    # The edit rejoins the approved performance at the end of the first chorus.
    u=smooth((t-end)/2);y=(1-u)*dist+u*old
    x=(55*np.sin(y/410)+32*np.sin(y/257)) if forest else 28*np.sin(y/1775)+10*np.sin(y/714)
    yaw=-np.rad2deg(np.arctan(55/410*np.cos(y/410)+32/257*np.cos(y/257))) if forest else 0*y
    z=terrain(forest,x,y)+.5 if forest else 0*y
    stride=86. if forest else 123.
    phase=(y/stride+(.19 if forest else 0))%1
    f=phase*(len(take)-1);a=f.astype(int);w=(f-a)[:,None,None]
    one=take[a];two=take[a+1].copy()
    two[:,:,3:]*=np.where((one[:,:,3:]*two[:,:,3:]).sum(2)<0,-1,1)[:,:,None]
    donor=one+(two-one)*w
    if forest:
        hull={b:np.array(p) for b,p in data(woods/'boot_contacts.json')['local_vertices'].items()}
        template=(t>15.7)&(t<22.1);travel=151.+151.*((phase-.19)%1.)
    else:
        hull={}
        for s,p in data(tunnel/'boot_geometry.json').items():
            b='J_Bip_'+s+'_Foot';p=np.unique(p,axis=0)
            hull[b]=Rot.from_quat(ref[b][2][3:]).inv().apply(p[ConvexHull(p).vertices]-ref[b][2][:3])
        template=(t>3.0)&(t<9.1);travel=180.+phase*180.
    def bind(b):return Rot.from_quat(ref[b][2][3:])
    hip='J_Bip_C_Hips';loc={};world={}
    hh=interp(travel,original[hip][template],old[template]);hh[:,3:]=normalize(hh[:,3:])
    loc[hip]=hh
    def fk(b):
        if b not in world:
            parent,rest,base=ref[b]
            if parent not in ref:world[b]=(np.tile(base[:3],(N,1)),Rot.from_quat(np.tile(base[3:],(N,1))))
            else:
                pp,r=fk(parent);v=loc.get(b,original.get(b))
                if v is None:v=np.tile(rest,(N,1))
                world[b]=(pp+r.apply(v[:,:3]*100),r*Rot.from_quat(v[:,3:]))
        return world[b]
    def set_world(b,r):
        a=original[b].astype(float).copy();a[:,3:]=(fk(ref[b][0])[1].inv()*r).as_quat();loc[b]=a;world.clear()
    def direct(b,child,vec):
        rest=fk(ref[b][0])[1]*Rot.from_quat(ref[b][1][3:])
        v=normalize(rest.apply(np.tile(ref[child][1][:3],(N,1))));end=normalize(vec)
        set_world(b,Rot.from_quat(normalize(np.c_[np.cross(v,end),1+(v*end).sum(1)]))*rest)
    heading=Rot.from_euler('z',yaw[:,None],degrees=True)
    for side in ('L','R'):
        thigh,knee,foot=['J_Bip_'+side+'_'+n for n in ('UpperLeg','LowerLeg','Foot')]
        # The two VRMs face +Y. Read laterality from each skeleton instead of
        # assuming that camera-left and the performer's left are the same.
        hip_offset=ref[thigh][2][0]-ref[hip][2][0]
        outward=np.sign(hip_offset)
        ankle=donor[:,walk['names'].index(side+'foot')];toe=donor[:,walk['names'].index(side+'toe')]
        rot=Rot.from_quat(ankle[:,3:])*Rot.from_quat(walk['reference'][side+'foot'][3:]).inv()
        angle=Rot.from_rotvec(rot.as_rotvec()*[.62,.46,.44])*bind(foot)
        ankle_track=take[:,walk['names'].index(side+'foot'),0]
        lane=hip_offset+outward*(.8 if forest else 1.5)
        target=np.c_[lane+.47*(ankle[:,0]-ankle_track.mean()),ankle[:,1]*stride/450+outward*2.2,0*t]
        oriented=heading.apply(target)
        offsets=np.einsum('nij,pj->npi',(heading*angle).as_matrix(),hull[foot])
        tz=(terrain(forest,x[:,None]+oriented[:,0,None]+offsets[:,:,0],y[:,None]+oriented[:,1,None]+offsets[:,:,1])-z[:,None]-offsets[:,:,2]).max(1)
        target[:,2]=tz+.48*np.maximum(0,np.minimum(ankle[:,2]-7.5,toe[:,2]-.65))-.15
        start=fk(thigh)[0];direction=normalize(target-start)
        l1=100*np.linalg.norm(ref[knee][1][:3]);l2=100*np.linalg.norm(ref[foot][1][:3])
        distance=np.clip(np.linalg.norm(target-start,axis=1),abs(l1-l2)+.05,l1+l2-.08)
        along=(l1*l1-l2*l2+distance*distance)/(2*distance)
        pole=np.tile([outward*.09,1.,0],(N,1));normal=normalize(pole-direction*(pole*direction).sum(1)[:,None])
        joint=start+direction*along[:,None]+normal*np.sqrt(np.maximum(0,l1*l1-along*along))[:,None]
        direct(thigh,knee,joint-start);direct(knee,foot,start+direction*distance[:,None]-joint);set_world(foot,angle)
    def clearance(b):
        p,r=fk(b);pts=np.einsum('nij,pj->npi',(heading*r).as_matrix(),hull[b])+heading.apply(p)[:,None,:]
        return (pts[:,:,2]+z[:,None]-terrain(forest,x[:,None]+pts[:,:,0],y[:,None]+pts[:,:,1])).min(1)
    gap=np.minimum.reduce([clearance(b) for b in hull])
    loc[hip][:,:3]+=fk(ref[hip][0])[1].inv().apply(np.c_[t*0,t*0,-gap-.16])*.01;world.clear()
    # Return smoothly to the existing skeleton tracks after the splice.
    for b,row in loc.items():
        a=original[b];row[:,3:]*=np.where((row[:,3:]*a[:,3:]).sum(1)<0,-1,1)[:,None]
        row[:]=row+(a-row)*u[:,None];row[:,3:]=normalize(row[:,3:])
    world.clear();head,rot=fk('J_Bip_C_Head')
    if forest:
        q=(rot*bind('J_Bip_C_Head').inv()).as_quat();q*=np.where(q[:,3]<0,-1,1)[:,None]
        (src/'head.f32').write_bytes(q.astype('<f4').tobytes())
    ft=np.arange(5508)/24
    route=interp(ft,np.c_[x,y,z,yaw,head],t)
    assert np.diff(route[:5506,1]).min()>.02
    assert np.max(abs(np.minimum.reduce([clearance(b) for b in hull])[t<end]+.16))<.01
    # Check the solved poses, not only the IK targets. Both knees and both
    # boots must stay on their anatomical side throughout the travelling cut.
    used=t<end
    pelvis=fk(hip)[0][:,0]
    for side in ('L','R'):
        prefix='J_Bip_'+side+'_'
        outward=np.sign(ref[prefix+'UpperLeg'][2][0]-ref[hip][2][0])
        for part in ('LowerLeg','Foot','ToeBase'):
            key=prefix+part
            lateral=(fk(key)[0][:,0]-pelvis)*outward
            assert lateral[used].min()>2.,(name,key,lateral[used].min())
    boot_gap=fk('J_Bip_L_Foot')[0][:,0]-fk('J_Bip_R_Foot')[0][:,0]
    knee_gap=fk('J_Bip_L_LowerLeg')[0][:,0]-fk('J_Bip_R_LowerLeg')[0][:,0]
    print(name,'minimum ankle and knee separation (cm)',round(boot_gap[used].min(),1),round(knee_gap[used].min(),1),flush=True)
    (src/(name+'.json')).write_text(json.dumps(route.round(4).tolist(),separators=(',',':')))
    with gzip.open(src/(name+'.gz'),'wb',compresslevel=3) as out:
        header=json.dumps(dict(frames=N,bones=list(loc))).encode();out.write(struct.pack('<I',len(header))+header)
        for a in loc.values():out.write(a.astype('<f4').tobytes())
    print(name,'route metres',round(route[5505,1]/100,2),'minimum forward speed cm/s',round(np.diff(route[:5506,1]).min()*24,2),flush=True)
if __name__=='__main__':
    for name in ('Lhaeira','Jay'):role(name)
