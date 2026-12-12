"""Fit two captured salsa duets and Unit 03's fire choreography to the six club rigs.
The C3D inputs include both partners. Keep each paired take on a common clock.
"""
from pathlib import Path
import json,gzip
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as R
S=Path(__file__).resolve().parents[1]/'Source';out=S/'HouseMotion'
rigs=json.loads((S/'partner_rigs.json').read_text());N=209
def unit(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-8)
def avg(*x):return np.mean(x,axis=0)
def rot_between(a,b):
    a=unit(a);b=unit(b);return R.from_quat(unit(np.column_stack((np.cross(a,b),1+(a*b).sum(1)))))
def smooth(x):return x*x*(3.-2.*x)
def canon_markers(raw):
    hips=avg(*(raw[n] for n in ['LFWT','RFWT','LBWT','RBWT']))
    left=avg(raw['LSHO']-raw['RSHO'],raw['LFWT']-raw['RFWT'],raw['LBWT']-raw['RBWT'])
    left[:,2]=0;left=unit(gaussian_filter1d(left,7,axis=0))
    front=np.cross(left,[0,0,1])
    sign=np.sign(np.median(np.sum(front*(raw['LFWT']-raw['LBWT']),axis=1)));front*=sign
    def local(p):
        return np.column_stack(((left*p).sum(1),(front*p).sum(1),p[:,2]))
    result={n:local(v-hips) for n,v in raw.items()}
    # Separate local sway from travel across the capture stage.
    result['shift']=local(hips-gaussian_filter1d(hips,18,axis=0))
    result['spine']=avg(result['LSHO'],result['RSHO'])
    result['twist']=avg(result['LFWT']-result['RFWT'],result['LBWT']-result['RBWT'])
    result['shoulders']=result['LSHO']-result['RSHO']
    result['eyes']=result['LFHD']-result['RFHD']
    for side in 'LR':
        result[side+'hand']=avg(result[side+'WRA'],result[side+'WRB'])
        result[side+'toe']=raw[side+'TOE'][:,2:3]-np.percentile(raw[side+'TOE'][:,2],4)
        result[side+'heel']=raw[side+'HEE'][:,2:3]-np.percentile(raw[side+'HEE'][:,2],4)
    return result
def loop_from_capture(name):
    import c3d
    path=out/'Captures'/(name+'.c3d')
    with path.open('rb') as f:
        reader=c3d.Reader(f);labels=[s.strip() for s in reader.point_labels]
        pts=np.stack([p[:,:4].copy() for _,p,_ in reader.read_frames()])
    keep=np.arange(len(pts))
    def perform(who):
        raw={}
        for j,label in enumerate(labels):
            if not label.startswith(who+':'):continue
            p=pts[:,j];valid=(p[:,3]>=0)&(np.abs(p[:,:3]).sum(1)>0)
            if valid.sum()<10:continue
            raw[label.split(':')[1]]=gaussian_filter1d(np.column_stack([np.interp(keep,keep[valid],p[valid,k]) for k in range(3)]),2.2,axis=0)/10
        return canon_markers(raw)
    pair=[perform(who) for who in ['dancermale','dancerfemale']]
    features=np.column_stack([v[n] for v in pair for n in ['Lhand','Rhand','LELB','RELB','LANK','RANK','spine']])
    # Minimize pose and velocity mismatch across a two-phrase loop for BOTH partners.
    opts=[];delta=6
    for length in range(410,650,3):
        for start in range(50,len(pts)-length-60,5):
            e=start+length
            cost=np.mean((features[start]-features[e])**2)+.65*np.mean(((features[e+delta]-features[e-delta])-(features[start+delta]-features[start-delta]))**2)
            opts.append((cost,start,length))
    _,start,length=min(opts)
    def seam(x):
        frames=start+np.linspace(0,length,N)
        def sample(fr):return np.column_stack([np.interp(fr,keep,row) for row in x.T])
        overlap=26.
        k=smooth(np.clip((frames-frames[-1]+overlap)/overlap,0,1))[:,None]
        return sample(frames)*(1-k)+sample(frames-length)*k
    return [{k:seam(v) for k,v in take.items()} for take in pair],(start,length)
def fire_source():
    d=json.load(gzip.open(S/'Unit03_motion.json.gz','rt'))['tracks']
    pos={n:np.array(rows)[:,:3]*[-1,-1,1] for n,rows in d.items()};hip=pos['J_Bip_C_Hips']
    def use(n):return pos[n]-hip
    r={'shift':hip-np.median(hip,axis=0),'spine':use('J_Bip_C_Neck')}
    for s in 'LR':
        base='J_Bip_'+s+'_'
        for a,b in [('ELB','LowerArm'),('hand','Hand'),('FIN','Middle1'),('ANK','Foot'),('KNE','LowerLeg'),('SHO','UpperArm')]:r[s+a]=use(base+b)
        sole=pos[base+'Foot'][:,2:3];r[s+'heel']=sole-np.percentile(sole,5);r[s+'toe']=r[s+'heel']*.65
    r['shoulders']=r['LSHO']-r['RSHO'];r['eyes']=r['shoulders'];r['twist']=pos['J_Bip_L_UpperLeg']-pos['J_Bip_R_UpperLeg']
    def sample(v):
        # Circularly filter the recorded seam and retain a duplicate terminal pose.
        m=len(v)-1
        v=gaussian_filter1d(v[:-1],1.2,axis=0,mode='wrap')
        return np.column_stack([np.interp(np.linspace(0,m,N),np.arange(m+1),np.r_[c,c[0]]) for c in v.T])
    return {n:sample(v) for n,v in r.items()}
def fit(key,role,style,source,phrase=None):
    source={n:gaussian_filter1d(v[:-1],1.45,axis=0,mode='wrap')[np.arange(N)%(N-1)] for n,v in source.items()}
    bones=rigs[key]['bones'];house=key=='House';basis=np.array([1,1,1]) if house else np.array([-1,-1,1])
    def name(side,part):
        if not house:return 'J_Bip_'+side+'_'+part
        return 'Bip01-'+('' if side=='C' else side+'-')+{'Hips':'Pelvis','Chest':'Spine2','UpperLeg':'Thigh','LowerLeg':'Calf','LowerArm':'Forearm','Middle1':'Finger2','ToeBase':'Toe0'}.get(part,part)
    hip=name('C','Hips');head=name('C','Head');chest=name('C','Chest');spine=name('C','Spine');neck=name('C','Neck')
    def rest(n):return np.array(bones[n][2][:3])
    def worldref(n):return R.from_quat(bones[n][2][3:7])
    def tile(v):return np.tile(v,(N,1))
    shift=source['shift'].copy()
    height=rest(head)[2]/150;gain=height*(.97 if style=='FireSway' else .92)
    shift[:,:2]=gain*np.tanh(shift[:,:2]/[8,7])*[7.5,5.7]
    shift[:,2]=-3.8+gain*4.5*np.tanh((shift[:,2]-np.median(shift[:,2]))/5.)
    if phrase is not None:shift=phrase.shift.copy()
    def twist(n):return np.rad2deg(np.arctan2(source[n][:,1],source[n][:,0]))
    lean=source['spine'];tilt=np.degrees(np.arctan2(lean[:,:2],np.maximum(1,lean[:,2:3])))
    angs={hip:np.c_[.25*tilt[:,1],.42*tilt[:,0],.53*twist('twist')],spine:np.c_[-.40*tilt[:,1],.32*tilt[:,0],-.24*twist('twist')],
          chest:np.c_[-.35*tilt[:,1],.35*tilt[:,0],.74*twist('shoulders')],neck:np.c_[.15*tilt[:,1],-.22*tilt[:,0],.34*twist('eyes')],head:np.c_[.10*tilt[:,1],-.17*tilt[:,0],.22*twist('eyes')]}
    if phrase is not None:phrase.torso(angs,hip,spine,chest,neck,head)
    loc={};q={};cache={}
    for n,(parent,local,_) in bones.items():loc[n]=tile(local[:3]);q[n]=R.from_quat(tile(local[3:7]))
    def fk(n):
        if n not in cache:
            p=bones[n][0]
            if p not in bones:cache[n]=(loc[n],q[n])
            else:
                pp,pq=fk(p);cache[n]=(pp+pq.apply(loc[n]*np.array(bones[p][2][7:10])),pq*q[n])
        return cache[n]
    def set_world(n,rotation):
        q[n]=fk(bones[n][0])[1].inv()*rotation;cache.clear()
    root_parent=bones[hip][0]
    loc[hip]+=fk(root_parent)[1].inv().apply(shift*basis)/np.array(bones[root_parent][2][7:10]);cache.clear()
    for n,angles in angs.items():
        w=worldref(n);q[n]=q[n]*w.inv()*R.from_euler('xyz',np.clip(angles,-24,24)*basis,degrees=True)*w;cache.clear()
    def limb(top,mid,end,target,pole):
        origin=fk(top)[0];vec=unit(target-origin)
        a=np.linalg.norm(rest(mid)-rest(top));b=np.linalg.norm(rest(end)-rest(mid))
        length=np.clip(np.linalg.norm(target-origin,axis=1),abs(a-b)+.05,a+b-.05)
        side=unit(pole-(pole*vec).sum(1)[:,None]*vec)
        along=(a*a-b*b+length**2)/(2*length)
        joint=origin+vec*along[:,None]+side*np.sqrt(np.maximum(.001,a*a-along**2))[:,None]
        for n,child,desired in ((top,mid,joint-origin),(mid,end,origin+length[:,None]*vec-joint)):
            set_world(n,rot_between(tile(rest(child)-rest(n)),desired)*worldref(n))
    for s,sign in [('L',1),('R',-1)]:
        thigh,knee,foot,up,el,hand,middle=[name(s,n) for n in ['UpperLeg','LowerLeg','Foot','UpperArm','LowerArm','Hand','Middle1']]
        ankle=source[s+'ANK'];lift=np.maximum(0,np.minimum(source[s+'toe'][:,0],source[s+'heel'][:,0]))
        # Keep the original shoe flat through stance; transfer the captured heel roll on release.
        neutral=rest(foot)*basis
        ax=sign*(5.7+14.*(.5+.5*np.tanh((sign*ankle[:,0]-9.)/11.)))
        ay=13.5*np.tanh((ankle[:,1]+.35*shift[:,1])/16.)
        goal=np.c_[ax,ay,neutral[2]+np.minimum(10,lift*.87)]
        pitch=np.clip((source[s+'toe'][:,0]-source[s+'heel'][:,0])*.9,-19,15)
        if phrase is not None:
            goal[:,:2]=phrase.feet[s]
            lift=phrase.lifts[s]/.87
            pitch=phrase.rolls[s]
        shoe=R.from_rotvec(np.c_[np.radians(pitch)*basis[0],np.zeros((N,2))])*worldref(foot)
        # Rotate the heel and toe around their own sole before solving the ankle.
        roll=shoe*worldref(foot).inv()
        toe=rest(name(s,'ToeBase'))-rest(foot);toe[2]=-neutral[2]
        heel=np.array([0.,-4.*basis[1],-neutral[2]])
        goal[:,2]=np.minimum(10,lift*.87)-np.minimum(roll.apply(tile(toe))[:,2],roll.apply(tile(heel))[:,2])
        limb(thigh,knee,foot,goal*basis,tile(np.array([sign*.15,1.,0])*basis))
        set_world(foot,shoe)
        wrist=source[s+'hand']*gain
        wx=sign*(9.+35.*(.5+.5*np.tanh((sign*wrist[:,0]-20.)/19.)))
        wy=4.+27.*np.tanh(wrist[:,1]/28.);wz=50.*np.tanh(wrist[:,2]/49.)
        goal=rest(hip)+(np.c_[wx,wy,wz]+.62*shift)*basis
        if phrase is not None:goal=rest(hip)+phrase.wrist(s,sign,(goal-rest(hip))*basis)*basis
        pole=tile(np.array([sign*.96,-.82,-.23])*basis)+.46*unit((source[s+'ELB']-source[s+'SHO'])*basis)
        limb(up,el,hand,goal,pole)
        handdir=unit((source[s+'FIN']-source[s+'hand'])*basis)
        fore=unit(fk(hand)[0]-fk(el)[0]);desired=unit(.63*fore+.37*handdir)
        native=fk(hand)[1];ray=native.apply(tile(bones[middle][1][:3]))
        set_world(hand,rot_between(ray,desired)*native)
        for n in bones:
            if not (n.startswith('J_Bip_'+s+'_') and any(k in n for k in ('Index','Middle','Ring','Little','Thumb')) or n.startswith('Bip01-'+s+'-Finger')) or n.endswith('end'):continue
            curl=(7 if 'Thumb' in n or 'Finger0' in n else 15)+(3.6*np.sin(np.linspace(0,4*np.pi,N)+sign))
            w=worldref(n);q[n]=q[n]*w.inv()*R.from_rotvec(np.c_[np.zeros(N),np.radians(curl)*basis[1]*sign,np.zeros(N)])*w
    cache.clear();radius=front=seam=step=0.;outtracks={}
    for n,(_,v,_) in bones.items():
        if any(k in n for k in ('Hand','Finger','Middle','Index','Thumb','Little','Ring','Foot','Toe','Forearm','LowerArm','Head','Calf','LowerLeg')):
            xyz=fk(n)[0]*basis;radius=max(radius,np.linalg.norm(xyz[:,:2],axis=1).max());front=max(front,xyz[:,1].max());seam=max(seam,np.linalg.norm(xyz[0]-xyz[-1]));step=max(step,np.max(np.linalg.norm(np.diff(xyz,axis=0),axis=1)))
        quat=q[n].as_quat();quat*=np.r_[1,np.cumprod(np.where((quat[:-1]*quat[1:]).sum(1)<0,-1,1))][:,None]
        arr=np.c_[loc[n],quat,tile(v[7:10])];outtracks[n]=(arr[:1] if np.abs(arr-arr[0]).max()<1e-6 else arr).round(8).tolist()
    label=f'A_HouseMix_{style}_{key}_{role}'
    with gzip.open(out/(label+'.json.gz'),'wt') as f:json.dump(dict(N=N,sk=rigs[key]['sk'],tracks=outtracks),f,separators=(',',':'))
    return label,dict(front=round(front+1,2),radius=round(radius+3,2),seam_cm=round(seam,3),max_step_cm=round(step,2))
if __name__=='__main__':
    fire=fire_source();manifest={};selected={}
    for style,data in [('SalsaClose','60_04'),('SalsaTurn','60_10'),('FireSway',None)]:
        if data:pair,selected[data]=loop_from_capture(data)
        else:pair=[fire,{n:np.roll(v[:-1],-38,axis=0)[np.arange(N)%(N-1)] for n,v in fire.items()}]
        for k in rigs:
            if k=='Lhaeira':continue
            for role,perf in zip(['Call','Echo'],pair):
                n,m=fit(k,role,style,perf);manifest[n]=m
    (out/'loops.json').write_text(json.dumps(manifest,indent=2));print(selected,[(k,max(v[k] for v in manifest.values())) for k in next(iter(manifest.values()))])
