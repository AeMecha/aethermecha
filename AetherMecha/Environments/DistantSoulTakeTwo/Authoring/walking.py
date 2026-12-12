"""Retarget the project's unarmed walk as one continuous, planted performance."""
from pathlib import Path
import gzip,json,struct,sys
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d as gaussian
from scipy.spatial.transform import Rotation as R
from scipy.spatial import ConvexHull

base=Path(__file__).resolve().parents[1];src=base/'Source';sets=base.parent
sys.path.insert(0,str(sets/'DistantSoulPhosphor/Authoring'))
import stride as prev
norm=prev.normalize
def smooth(t):return prev.smooth(t)
def read(p):return json.loads(p.read_text())
def write(p,v):p.write_text(json.dumps(v,separators=(',',':')))
def delta_rotation(a,b):return R.from_quat(norm(np.c_[np.cross(a,b),1.+(a*b).sum(1)]))
def angles(x,y,z):return R.from_euler('xyz',np.stack(np.broadcast_arrays(x,y,z),axis=1),degrees=True)
def frames(path):
    with gzip.open(path,'rb') as f:
        h=json.loads(f.read(struct.unpack('<I',f.read(4))[0]))
        return h['frames'],h['bones']
def build(who):
    forest=who=='Lhaeira';speed=prev.native['speed'][who]
    ref=read(prev.woods/'cast_motion.json')['target'] if forest else read(prev.tunnel/'joints.json')['ref']
    count,bones=frames(prev.crowd/(who+'.motion.gz'))
    t=np.arange(count)/30/speed;dt=t[1]
    old=np.array(read(prev.src/(who+'.json')));display=np.arange(len(old))/24.
    role=np.zeros(len(t))
    for a,b in [(6,39),(47,64),(79,85),(97,157),(174,198),(206,222)]:
        role=np.maximum(role,smooth((t-a+1.)/2)*smooth((b+1-t)/2))
    if not forest:role=1-role
    foot_visible=np.zeros(len(t))
    for a,b,kind in prev.native['Forest' if forest else 'Tunnel']:
        if kind in ('wide','path','groove','full','shoes','tracking','rear'):
            foot_visible=np.maximum(foot_visible,smooth((t-a/24+1.0)/2)*smooth((b/24+1-t)/2))
    # Spend the most distance on the shots which actually show the footfalls.
    v=(.11+role*(.39+.80*foot_visible))*(1+.08*np.sin(.35*t)+.035*np.sin(.79*t+.5))
    d=np.cumsum(v)*dt;d-=d[0];d*=np.interp(222,display,old[:,1])/np.interp(222,t,d)
    y=np.where(t<222,d,np.interp(t,display,old[:,1]))
    x=55*np.sin(y/410)+32*np.sin(y/257) if forest else 28*np.sin(y/1775)+10*np.sin(y/714)
    yaw=-np.rad2deg(np.arctan(np.gradient(x,t)/np.maximum(.05,np.gradient(y,t))))
    z=prev.terrain(forest,x,y)+.5 if forest else 0*y
    heading=R.from_euler('z',yaw[:,None],degrees=True)
    # The walk sample has two left heel strikes per loop, at frames 15 and 37.5.
    # Track a half-time pulse with small tempo drift over each breathing phrase.
    beat=np.interp(t,prev.beats,np.arange(len(prev.beats)))
    travel_speed=gaussian(np.gradient(y,t),14)
    rate=np.clip(.47+.0037*travel_speed,.48,.88)
    pulse=gaussian(np.gradient(beat,t),18)
    cycle=np.cumsum(rate*(.92+.08*pulse/2.5)*(1.+.055*np.sin(t*.71+forest)))*dt
    cycle+=.14 if forest else .62
    c=(15.+cycle*22.5)%45
    step=prev.take.copy()
    # The endpoints describe the same pose after the capture's root is removed.
    step[-1]=step[0]
    P={};D={}
    for j,key in enumerate(prev.walk['names']):
        P[key]=CubicSpline(np.arange(46),step[:,j,:3],bc_type='periodic')(c)
        rot=(R.from_quat(step[:,j,3:])*R.from_quat(prev.walk['reference'][key][3:]).inv()).as_rotvec()
        rot[-1]=rot[0];D[key]=CubicSpline(np.arange(46),rot,bc_type='periodic')(c)
    rows={};fk_cache={}
    def bind(k):return R.from_quat(ref[k][2][3:])
    def row(k):
        if k not in rows:rows[k]=np.tile(np.asarray(ref[k][1],float),(count,1))
        return rows[k]
    def fk(k):
        if k not in fk_cache:
            parent,rest,world=ref[k]
            if parent not in ref:fk_cache[k]=(np.tile(world[:3],(count,1)),R.from_quat(np.tile(world[3:],(count,1))))
            else:
                p,q=fk(parent);r=row(k);fk_cache[k]=(p+q.apply(r[:,:3]*100),q*R.from_quat(r[:,3:]))
        return fk_cache[k]
    def absolute(k,rotation):
        row(k)[:,3:]=(fk(ref[k][0])[1].inv()*rotation).as_quat();fk_cache.clear()
    def aim(k,child,v):
        neutral=fk(ref[k][0])[1]*R.from_quat(ref[k][1][3:])
        initial=norm(neutral.apply(np.tile(ref[child][1][:3],(count,1))))
        absolute(k,delta_rotation(initial,norm(v))*neutral)
    hip='J_Bip_C_Hips'
    breath=np.sin(2*np.pi*(t/(3.9 if forest else 4.3)+.045*np.sin(.57*t)))
    gain=np.clip(.36+.008*travel_speed,.4,.84)
    rng=np.random.default_rng(378 if forest else 921);times=np.arange(-4,t[-1]+8,4.6)
    gaze=gaussian(np.interp(t,times,rng.uniform(-9,9,len(times))),14)
    chin=gaussian(np.interp(t,times,rng.uniform(-3.8,4.8,len(times))),13)
    rel=P['hips']-np.mean(step[:-1,prev.walk['names'].index('hips'),:3],axis=0)
    shift=np.c_[rel[:,0]*.55+1.20*np.sin(2*np.pi*cycle),rel[:,1]*.24,-4.8+rel[:,2]*gain*.43+.17*breath]
    row(hip)[:,:3]+=fk(ref[hip][0])[1].inv().apply(shift/100.)
    absolute(hip,R.from_rotvec(D['hips']*gain[:,None])*bind(hip))
    for short,donor,amp,look in [('Spine','spine',.59,.10),('Chest','chest',.73,.19),('UpperChest','chest',.88,.26),('Neck','neck',.53,.59),('Head','head',.53,1.)]:
        k='J_Bip_C_'+short;chest=short in ('Chest','UpperChest')
        rot=R.from_rotvec(D[donor]*(amp*gain[:,None]))
        absolute(k,angles(chin*look+(.8 if chest else .16)*breath,np.zeros(count),gaze*look)*rot*bind(k))
    hull={}
    if forest:hull={k:np.array(v) for k,v in read(prev.woods/'boot_contacts.json')['local_vertices'].items()}
    else:
        for s,p in read(prev.tunnel/'boot_geometry.json').items():
            k='J_Bip_'+s+'_Foot';p=np.unique(p,axis=0);hull[k]=bind(k).inv().apply(p[ConvexHull(p).vertices]-ref[k][2][:3])
    for side,sg in [('L',1),('R',-1)]:
        pre='J_Bip_'+side+'_';arm,elbow,hand,knuckle=[pre+n for n in ('UpperArm','LowerArm','Hand','Middle1')]
        for bone,child,a,b in [(pre+'Shoulder',arm,'shoulder','arm'),(arm,elbow,'arm','elbow'),(elbow,hand,'elbow','hand'),(hand,knuckle,'hand','knuckle')]:
            vec=P[side+b]-P[side+a];idx1=prev.walk['names'].index(side+a);idx2=prev.walk['names'].index(side+b)
            neutral=(step[:-1,idx2,:3]-step[:-1,idx1,:3]).mean(0)
            # Relax the marathon-sized arm swing to the speed of these steps.
            amp=np.clip((.52+.010*travel_speed),.53,.88)
            vec=neutral+(vec-neutral)*amp[:,None]
            if bone==arm:vec[:,0]+=(1.9 if forest else 2.7)*sg
            if bone==elbow:vec[:,0]+=1.5*sg
            aim(bone,child,vec)
        for finger,fold in [('Index',.74),('Middle',.86),('Ring',.94),('Little',1.)]:
            for j in (1,2,3):
                k=pre+finger+str(j)
                if k not in bones:continue
                pr=bind(ref[k][0]);turn=angles(t*0,sg*fold*((9+3*j)+2*np.sin(2*np.pi*cycle+.16*j)),t*0)
                row(k)[:,3:]=(pr.inv()*turn*pr*R.from_quat(ref[k][1][3:])).as_quat()
        upper,knee,foot=[pre+n for n in ('UpperLeg','LowerLeg','Foot')]
        phase=cycle+(0 if side=='L' else .5);which=np.floor(phase);u=phase-which
        # A boot has one terrain-relative anchor per stance; it travels only
        # between toe-off and the next heel strike. Follow the curve of the path.
        offset=0 if side=='L' else .5
        def anchor(n):
            stamp=np.interp(n-offset+.26,cycle,t)
            ay=np.interp(stamp,t,y);ax=np.interp(stamp,t,x)
            h=np.deg2rad(np.interp(stamp,t,yaw));lane=sg*((9.0 if forest else 10.5)+.65*np.sin(n*1.17+sg))
            return np.c_[ax+lane*np.cos(h),ay+lane*np.sin(h)]
        swing=np.clip((u-.575)/.425,0,1);blend=swing**3*(10-15*swing+6*swing*swing)
        a,b=anchor(which),anchor(which+1);ground=a+(b-a)*blend[:,None]
        # Outside arc leaves room for the passing boot.
        ground[:,0]+=sg*.85*np.sin(np.pi*swing)**2
        target=heading.inv().apply(np.c_[ground[:,0]-x,ground[:,1]-y,t*0])
        rot=R.from_rotvec(D[side+'foot']*(.27+.0032*travel_speed[:,None]))*bind(foot)
        sole=np.einsum('nij,pj->npi',(heading*rot).as_matrix(),hull[foot])
        tz=(prev.terrain(forest,ground[:,0,None]+sole[:,:,0],ground[:,1,None]+sole[:,:,1])-z[:,None]-sole[:,:,2]).max(1)
        target[:,2]=tz-.14+(2.4+.055*travel_speed)*np.sin(np.pi*swing)**1.65
        start=fk(upper)[0];direction=norm(target-start)
        l1=np.linalg.norm(ref[knee][1][:3])*100;l2=np.linalg.norm(ref[foot][1][:3])*100
        length=np.clip(np.linalg.norm(target-start,axis=1),abs(l1-l2)+.01,l1+l2-.06)
        along=(l1*l1-l2*l2+length*length)/(2*length)
        pole=np.tile([sg*.072,1,0.],(count,1));bend=norm(pole-direction*(pole*direction).sum(1)[:,None])
        joint=direction*along[:,None]+bend*np.sqrt(np.maximum(0,l1*l1-along*along))[:,None]
        aim(upper,knee,joint);aim(knee,foot,direction*length[:,None]-joint);absolute(foot,rot)
        if pre+'ToeBase' in bones:row(pre+'ToeBase')
    def clearance(k):
        p,r=fk(k);verts=np.einsum('nij,pj->npi',(heading*r).as_matrix(),hull[k])+heading.apply(p)[:,None,:]
        return (z[:,None]+verts[:,:,2]-prev.terrain(forest,x[:,None]+verts[:,:,0],y[:,None]+verts[:,:,1])).min(1)
    gap=np.minimum.reduce([clearance(k) for k in hull])
    row(hip)[:,:3]+=fk(ref[hip][0])[1].inv().apply(np.c_[0*t,0*t,-gap-.14])*.01;fk_cache.clear()
    used=(t>3)&(t<221.9)
    assert np.max(np.abs(np.minimum.reduce([clearance(k) for k in hull])[used]+.14))<.01
    for part in ('LowerLeg','Foot','ToeBase'):
        width=(fk('J_Bip_L_'+part)[0]-fk('J_Bip_R_'+part)[0])[:,0]
        assert width[used].min()>7,(who,part,width[used].min())
    # A little inertia in the camera leaves the performer's natural head motion visible.
    head,q=fk('J_Bip_C_Head');camera_head=gaussian(head,.40/dt,axis=0)
    if forest:
        quat=(q*bind('J_Bip_C_Head').inv()).as_quat();quat*=np.where(quat[:,3]<0,-1,1)[:,None]
        (src/'head.f32').write_bytes(quat.astype('<f4').tobytes())
    route=prev.interp(display,np.c_[x,y,z,yaw,camera_head],t)
    write(src/(who+'.json'),route.round(4).tolist())
    save={k:rows[k] for k in bones if k in rows and k!=ref[hip][0]}
    # Replace supplemental body tracks from the prior dance with bind-pose values.
    for k in bones:
        if k.startswith('J_Bip_') and k not in save:save[k]=row(k)
    with gzip.open(src/(who+'.gz'),'wb',compresslevel=3) as f:
        hdr=json.dumps(dict(frames=count,bones=list(save))).encode();f.write(struct.pack('<I',len(hdr))+hdr)
        for r in save.values():f.write(r.astype('<f4').tobytes())
    region=used&(role>.85)&(foot_visible>.85)
    print(who,'steps/min during wide shots',round(np.median(120*rate[region])),'speed cm/s',round(np.median(travel_speed[region])), 'keys',len(save),flush=True)
if __name__=='__main__':
    for who in ('Jay','Lhaeira'):build(who)
