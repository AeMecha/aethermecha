"""Stage the aisle walk in centimetres. Fit the captured footfalls to route distance."""
import gzip, json, math, struct
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicHermiteSpline, PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as Rot
from scipy.spatial import ConvexHull

S=Path(__file__).resolve().parents[1]/'Source'
out=S/'Arrival'
tunnel=S.parents[2]/'DreamsTunnel/Source'
ref=json.loads((tunnel/'joints.json').read_text())['ref']
sources=json.load(gzip.open(tunnel/'performance_sources.json.gz','rt'))
walk=sources['walk'];idle=sources['idle']
take=np.array(walk['frames']);take[:,:,:3]-=np.linspace(0,450,len(take))[:,None,None]*[0,1,0]
N=24*52+1
t=np.arange(N)/24
def smooth(v):
    k=np.clip(v,0,1)
    return k*k*(3-2*k)
def unit(v):return v/np.maximum(1e-9,np.linalg.norm(v,axis=-1,keepdims=True))
def tile(v):return np.tile(v,(N,1))
def ease_distance(a,b,ramp):
    # Integrate a cosine ramp at both ends, retaining a steady travelling pace.
    e=np.clip(t-a,0,b-a);T=b-a
    def ramp_in(x):return x/2-ramp*np.sin(np.pi*x/ramp)/(2*np.pi)
    return np.where(e<ramp,ramp_in(e),np.where(e>T-ramp,T-ramp-ramp_in(T-e),e-ramp/2))/(T-ramp)
def path(points,progress):
    xy=np.array(points,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
    spl=CubicHermiteSpline(d,xy,unit(np.gradient(xy,d,axis=0)))
    u=np.linspace(0,d[-1],4096);v=spl(u)
    arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(v,axis=0),axis=1))]
    q=np.interp(progress*arc[-1],arc,u)
    return spl(q),arc[-1]*progress,spl(q,1)
a,da,ha=path([(1106,-229),(1165,-211),(1282,-153),(1412,-73),(1525,24),(1592,113),(1601,168),(1598,196),(1592,208)],ease_distance(7.08,12.80,.82))
b,db,hb=path([(1592,208),(1597,194),(1598,175),(1606,153),(1640,107),(1760,34),(1905,4),(2110,3),(2230,22),(2388,104),(2525,213),(2637,343),(2712,474),(2757,547),(2784,589)],ease_distance(32.75,47.93,1.75))
after=t>=32.75
xy=np.where(after[:,None],b,a);distance=da+db
ingress=np.rad2deg(np.unwrap(np.arctan2(ha[:,1],ha[:,0])))-90
outbound=np.rad2deg(np.unwrap(np.arctan2(hb[:,1],hb[:,0])))-90
outbound+=360*round((ingress[-1]+170-outbound[0])/360)
turn=smooth((t-31.55)/2.26)
yaw=ingress+(outbound-ingress)*turn
z=1.65*(1-smooth((xy[:,0]-1870)/70))+.12
route=np.c_[xy,z,yaw]
speed=np.gradient(distance,t)
gait=smooth(speed/76)
# Isolate the entrance so the timed replies and the walk to the floor retain their performances.
entry=smooth((t-6.4)/.8)*(1.-smooth((t-12.4)/1.2))
entry_motion=entry*gait
def soften_entry(series,sigma):
    return series+(gaussian_filter1d(series,sigma,axis=0,mode='nearest')-series)*entry[:,None]
# Heel strikes advance with distance. Three short steps carry the office turn.
interior=np.where(after,np.minimum(db,db[-1]-db),np.minimum(da,da[-1]-da))
stride_length=31.+29.*smooth(interior/132)
progress=np.cumsum((speed/stride_length+abs(np.gradient(yaw,t))/61*(1-.89*gait)))/24
progress-=progress[0]
for lo,hi in [(0,31.3),(31.3,52.1)]:
    sel=(t>=lo)&(t<hi);a0,a1=progress[sel][[0,-1]]
    if lo==0:offset=0
    else:offset=steps[~sel][-1]
    if lo==0:steps=np.zeros(N)
    # Arrive on the original left/right gait phase for the office exchange.
    count=4*round((a1-a0-2)/4)+2 if lo==0 else round(a1-a0)
    steps[sel]=offset+(progress[sel]-a0)*count/(a1-a0)
# In the source the left heel strikes at frame 15 of its 45-frame two-stride loop.
phase=(steps/4+15/45)%1
idx=phase*(len(take)-1);i=np.floor(idx).astype(int)
donor=take[i]+(take[i+1]-take[i])*(idx-i)[:,None,None]
# The final foot plant precedes the fault. Let the captured shoulders come to rest
# as Jay stops, retaining a little breath in the pose and a release after the light returns.
idle_clock=t.copy()
held=t>=47.45
idle_clock[held]=PchipInterpolator([47.1,47.45,47.78,48.03,48.8,49.55,50.4,52.],
                                   [47.1,47.45,47.71,47.77,47.81,47.89,48.28,49.45])(t[held])
idle_take=np.array(idle['frames']);idle_phase=((idle_clock*.89+1.2)%idle['duration'])/idle['duration']*(len(idle_take)-1)
di=idle_phase.astype(int)
standing=idle_take[di]+(idle_take[di+1]-idle_take[di])*(idle_phase-di)[:,None,None]
def at(b):return donor[:,walk['names'].index(b),:3]
def still(b):return standing[:,idle['names'].index(b),:3]
def blend(a,b,k):return a+(b-a)*np.asarray(k)[:,None]
def source_rotation(clip,samples,indices,frames,b):
    j=clip['names'].index(b);a=samples[indices,j,3:];q=samples[indices+1,j,3:]
    q=q*np.where((a*q).sum(1)<0,-1,1)[:,None]
    local=Rot.from_quat(unit(a+(q-a)*(frames-indices)[:,None]))*Rot.from_quat(clip['reference'][b][3:]).inv()
    return local.as_rotvec()
def gesture(knots):
    times,values=np.array(knots).T
    return PchipInterpolator(times,values)(np.clip(t,times[0],times[-1]))
def foot_plant(side):
    # Each anchor remains fixed on the grate while Jay passes over it. Swing the
    # free boot between anchors, even when the body turns in place at the door.
    sign=1 if side=='L' else -1
    strikes=np.arange(-4 if sign==1 else -3,int(steps[-1])+6,2,dtype=float)
    un,ind=np.unique(steps,return_index=True)
    anchors=[]
    for h in strikes:
        mid=np.interp(h+.55,un,t[ind])
        if h+.55<0:mid=0.
        if h+.55>steps[-1]:mid=t[-1]
        pos=[np.interp(mid,t,v) for v in (xy[:,0],xy[:,1],yaw)]
        ang=np.deg2rad(pos[2]);lane=sign*11.65
        anchors.append([pos[0]+lane*np.cos(ang),pos[1]+lane*np.sin(ang),pos[2]])
    # At the two stops, settle both soles near the hips with a relaxed stagger.
    for stop in [0,round(30*24),N-1]:
        point=steps[stop];angle=np.deg2rad(yaw[stop]);fwd=sign*5.5
        j=np.argmin(abs(strikes+.55-point));anchors[j]=[xy[stop,0]+sign*11.65*np.cos(angle)-fwd*np.sin(angle),xy[stop,1]+sign*11.65*np.sin(angle)+fwd*np.cos(angle),yaw[stop]]
    anchors=np.array(anchors);j=np.clip(np.searchsorted(strikes,steps,side='right')-1,0,len(anchors)-2)
    swing=np.clip((steps-strikes[j]-1.04)/.96,0,1);k=smooth(swing)
    # Quintic roll-off reduces the acceleration jump at toe-off and heel contact.
    k+=entry*(swing**3*(10.+swing*(-15.+6.*swing))-k)
    w=blend(anchors[j],anchors[j+1],k)
    d=w[:,:2]-xy;ang=np.deg2rad(yaw);rel=np.c_[d[:,0]*np.cos(ang)+d[:,1]*np.sin(ang),-d[:,0]*np.sin(ang)+d[:,1]*np.cos(ang)]
    return rel,w[:,2]-yaw,np.sin(np.pi*swing)**1.55
def bind(b):return Rot.from_quat(ref[b][2][3:])
def replace(b,rotation):
    p=ref[b][0]
    pos,old=local(b);tracks[b]=np.c_[pos,(fk(p)[1].inv()*rotation).as_quat()];cache.clear()
def local(b):
    a=tracks.get(b)
    if a is None:a=tile(ref[b][1])
    return a[:,:3],Rot.from_quat(a[:,3:])
def fk(b):
    if b not in cache:
        p=ref[b][0]
        if p not in ref:cache[b]=(tile(ref[b][2][:3]),Rot.from_quat(tile(ref[b][2][3:])))
        else:
            pos,r=local(b);pp,pr=fk(p);cache[b]=pp+pr.apply(pos*100),pr*r
    return cache[b]
def aim(b,child,direction):
    q=bind(b)
    a=tile(unit(np.array(ref[child][2][:3])-ref[b][2][:3]));dest=unit(direction)
    delta=Rot.from_quat(unit(np.c_[np.cross(a,dest),1+(a*dest).sum(1)]))
    replace(b,delta*q)
def ik(top,mid,end,goal,pole):
    start=fk(top)[0];axis=unit(goal-start)
    l1=100*np.linalg.norm(ref[mid][1][:3]);l2=100*np.linalg.norm(ref[end][1][:3])
    d=np.clip(np.linalg.norm(goal-start,axis=1),abs(l1-l2)+.04,l1+l2-.04)
    along=(l1*l1-l2*l2+d*d)/(2*d)
    norm=unit(pole-axis*(axis*pole).sum(1)[:,None])
    joint=start+axis*along[:,None]+norm*np.sqrt(np.maximum(0,l1*l1-along*along))[:,None]
    aim(top,mid,joint-start);aim(mid,end,start+axis*d[:,None]-joint)
def rot_bone(b,angles):
    rest=Rot.from_quat(tile(ref[b][1][3:]))
    base=bind(b)
    q=rest*base.inv()*Rot.from_euler('xyz',angles,degrees=True)*base
    tracks[b]=np.c_[tile(ref[b][1][:3]),q.as_quat()];cache.clear()
tracks={};cache={}
breath=np.sin(idle_clock*1.73)
sag=(1-smooth((t-2.45)/4.65))*.9+.23*(1-smooth((t-10)/2))
sigh=np.exp(-((t-1.2)/.48)**2)
def bell(center,width):return np.exp(-((t-center)/width)**2)
def segment(a,b):
    return unit(soften_entry(blend(unit(still(b)-still(a)),unit(at(b)-at(a)),gait),1.6))
listen=gesture([(12.,0),(14.4,1.6),(17.6,-1.8),(19.6,-2.9),(22.,1.3),(25.7,2.4),(29.1,-.6),(32.,0)])
turnlead=np.interp(t+.28,t,yaw)-yaw
seek=gesture([(42.,0),(45.65,-3),(47.38,-17),(47.68,-26),(47.99,-43),(48.20,-45),(49.6,-45),(50.9,-47),(52.,-46)])
hip='J_Bip_C_Hips';idle_hip=still('hips')-np.mean(idle_take[:,0,:3],axis=0)
walk_shift=at('hips')-np.median(take[:,0,:3],axis=0)
shift=blend(idle_hip,walk_shift,gait)*[.72,.19,.66]
roll_phase=np.pi*steps
shift[:,0]+=.9*entry_motion*np.sin(roll_phase-.28)
shift[:,2]*=1.-.38*entry_motion
shift=soften_entry(shift,1.6)
shift+=np.c_[listen-.8*sag,1.4*sag+.38*breath,-4.1-1.7*sag+.46*breath]
tracks[hip]=np.c_[tile(ref[hip][1][:3])+fk('Root')[1].inv().apply(shift)*.01,tile(ref[hip][1][3:])]
cache.clear()
# Use each joint's absolute captured orientation, preventing a second copy of
# the pelvis twist from propagating into the chest and wrists.
for source,bone,pitch,roll,heading in [
    ('hips','Hips',-1.4*sag,listen*.48,.08*turnlead),
    ('spine','Spine',-3.5*sag+.48*breath,listen*.7,-.7*listen+.20*turnlead),
    ('chest','Chest',-7*sag+.85*breath-1.4*sigh,listen+1.8*sag,-1.3*listen+.46*turnlead+.20*seek),
    ('neck','Neck',-11*sag+.5*breath,1.1*listen+2*sag,.75*turnlead+.51*seek),
    ('head','Head',-17*sag+3*bell(14,.6)-4*bell(19.62,.24)-3*bell(30.38,.31)+4*smooth((t-47)/3),1.7*listen+3.1*sag+.6*np.sin(t*.82),.95*turnlead+seek+2.5*np.sin(t*.65))]:
    run=source_rotation(walk,take,i,idx,source);rest=source_rotation(idle,idle_take,di,idle_phase,source)
    rv=soften_entry(blend(rest,run,gait),1.65)*[.59,.80,.79]
    if bone in ('Hips','Chest','Head'):
        counter={'Hips':2.6,'Chest':-2.0,'Head':-.55}[bone]
        heading=heading+counter*entry_motion*np.sin(roll_phase-.20)
        if bone=='Head':heading=heading-.28*turnlead*entry_motion
    # He picks up Al over his near shoulder before his feet finish the turn.
    door_look=gesture([(9.9,0.),(11.2,0.),(11.85,1.),(12.35,.88),(13.05,0.)])
    heading=heading+{'Head':11.,'Neck':7.,'Chest':3.}.get(bone,0.)*door_look
    name='J_Bip_C_'+bone
    replace(name,Rot.from_euler('xyz',np.column_stack((pitch,roll,heading)),degrees=True)*Rot.from_rotvec(rv)*bind(name))
boots=json.loads((tunnel/'boot_geometry.json').read_text())
feet_data={}
for side,sg in [('L',1),('R',-1)]:
    pre='J_Bip_'+side+'_';top,mid,foot=[pre+j for j in ('UpperLeg','LowerLeg','Foot')]
    ankle=at(side+'foot');toe=at(side+'toe')
    qref=Rot.from_quat(walk['reference'][side+'foot'][3:])
    qs=take[:,walk['names'].index(side+'foot'),3:]
    # Sample the captured boot rotation by shortest quaternion path.
    q0=qs[i];q1=qs[i+1]*np.where((qs[i]*qs[i+1]).sum(1)<0,-1,1)[:,None]
    delta=Rot.from_quat(unit(q0+(q1-q0)*(idx-i)[:,None]))*qref.inv()
    lane,foot_yaw,lift=foot_plant(side)
    r=Rot.from_euler('z',foot_yaw[:,None],degrees=True)*Rot.from_rotvec(delta.as_rotvec()*[.54,.32,.23]*gait[:,None])*bind(foot)
    hull=np.unique(boots[side],axis=0);hull=bind(foot).inv().apply(hull[ConvexHull(hull).vertices]-ref[foot][2][:3])
    low=(np.einsum('nij,pj->npi',r.as_matrix(),hull)[:,:,2]).min(1)
    target=np.c_[lane,-low+lift*(3.4+5.5*gait-2.8*entry_motion)]
    feet_data[side]=(target,r)
# Lower the pelvis before solving when a stride requires deeper knee flexion.
# This lets the stance foot stay on its actual world anchor through the turn.
lower=np.zeros(N)
for side,(target,_) in feet_data.items():
    pre='J_Bip_'+side+'_';delta=fk(pre+'UpperLeg')[0]-target
    length=100*sum(np.linalg.norm(ref[pre+b][1][:3]) for b in ('LowerLeg','Foot'))-.55
    lower=np.maximum(lower,delta[:,2]-np.sqrt(np.maximum(0,length*length-(delta[:,:2]**2).sum(1))))
tracks[hip][:,:3]+=fk('Root')[1].inv().apply(np.c_[0*t,0*t,-np.maximum(lower,gaussian_filter1d(lower,2))])*.01
cache.clear()
foot_z=[]
for side,sg in [('L',1),('R',-1)]:
    pre='J_Bip_'+side+'_';top,mid,foot=[pre+j for j in ('UpperLeg','LowerLeg','Foot')]
    target,r=feet_data[side]
    _,_,lift=foot_plant(side)
    low=-target[:,2]+lift*(3.4+5.5*gait-2.8*entry_motion)
    ik(top,mid,foot,target,tile([sg*.095,1,0]));replace(foot,r)
    foot_z.append(fk(foot)[0][:,2]+low)
    clav,arm,elbow,hand=[pre+k for k in ('Shoulder','UpperArm','LowerArm','Hand')]
    aim(clav,arm,unit(blend(tile(unit(np.array(ref[arm][2][:3])-ref[clav][2][:3])),segment(side+'shoulder',side+'arm'),.51+.14*gait)))
    upper=segment(side+'arm',side+'elbow');fore=segment(side+'elbow',side+'hand')
    dest=fk(arm)[0]+22*upper+24.8*fore
    # Keep the weight of the tired arms close to his coat on the approach.
    # The free wrist trails the stride; the two hands settle at different times.
    landing=entry_motion*gesture([(9.,0.),(9.75,.55),(11.2,.83),(12.25,1.),(13.,0.)])
    wrist=fk(arm)[0]+np.c_[sg*(3.8+.75*np.cos(roll_phase)),4.+sg*6.*np.sin(roll_phase-.48),-44.+1.5*np.cos(roll_phase)]
    dest=blend(dest,wrist,landing*(.68 if side=='L' else .54))
    # One hand drops away from his temple before his first step. His replies
    # have separate, asymmetrical gestures with time to follow through.
    if side=='L':
        reach=gesture([(0,.85),(.7,.96),(1.55,.95),(2.10,.73),(2.68,.27),(3.21,0)])
        dest=blend(dest,fk('J_Bip_C_Head')[0]+tile([13.,8.,8.5]),reach)
        amount=reach
    else:
        rest=gesture([(12,0),(14.5,.58),(17.85,.54),(18.66,.16),(19.05,0),(21.4,.30),(24,.43),(27,.35),(29.,.05),(30.8,0)])
        dest=blend(dest,tile([-17.,12.,96.5])+shift,rest)
        offer=gesture([(18.6,0),(19.26,.22),(19.72,.65),(20.15,.53),(20.85,.12),(21.48,0),(27.53,0),(28.27,.36),(28.93,.31),(30.06,.76),(30.47,.85),(31.13,.34),(32.07,0)])
        dest=blend(dest,tile([-29.,36.,119.])+shift,offer);amount=offer
    # The near glove is in silhouette against the desk in the wide shot.
    # Let the forearm lead; the palm and individual fingers catch up to it.
    office=gesture([(12.65,0),(13.50,1),(30.98,1),(31.50,0)])
    if side=='L':
        phrasing=[(12.65,0),(13.60,.15),(14.66,.88),(15.37,.75),(16.72,.25),
                  (17.56,.49),(18.45,.31),(19.48,.63),(20.59,.16),(22.0,0),
                  (25.0,.13),(27.66,.03),(29.35,.47),(30.44,.31),(31.50,0)]
    else:
        phrasing=[(12.65,0),(14.87,.22),(16.14,.05),(17.58,.30),
                  (18.57,.08),(19.68,.91),(20.13,.72),(21.17,.10),(22.43,.21),
                  (25.52,.06),(27.55,.12),(28.53,.62),(29.12,.41),
                  (30.15,1.0),(30.51,.85),(31.50,0)]
    def following(delay):
        return gesture([(time+delay,value) for time,value in phrasing])*office
    lead=following(0)
    dest+=office[:,None]*[sg*1.7,1.8,1.2]+lead[:,None]*[sg*1.8,5.4,7.8]
    pole=upper+tile([sg*.29,-.38,-.27])+lead[:,None]*[sg*.075,-.025,.025]
    if side=='L':pole=blend(pole,tile([.32,.86,-.70]),reach)
    ik(arm,elbow,hand,dest,pole)
    child=pre+'Middle1';native=fk(hand)[1];kn=unit(native.apply(tile(ref[child][1][:3])))
    measured=segment(side+'hand',side+'knuckle');desired=unit(blend(kn,measured,.52*(1-amount)))
    q=Rot.from_quat(unit(np.c_[np.cross(kn,desired),1+(kn*desired).sum(1)]))
    axis=unit(fk(hand)[0]-fk(elbow)[0])
    roll=sg*(3.5*office+12.5*following(.10))
    palm=Rot.from_rotvec(axis*np.deg2rad(roll)[:,None])*q*native
    replace(hand,palm)
    speak=amount
    for digit in ['Thumb','Index','Middle','Ring','Little']:
        for n in range(1,4):
            name=pre+digit+str(n)
            if name in ref:
                curl=(9 if digit=='Thumb' else 14+(digit in ('Ring','Little'))*7)+1.4*breath-3*speak
                # In the bind pose the fingers point across X and curl toward -Z.
                # Oppose the thumb toward the index around Z as the palm settles.
                index=('Thumb','Index','Middle','Ring','Little').index(digit)
                release=following(.08+.045*index+.022*(n-1))
                resting=(8.,12.,18.,22.,24.)[index]
                curl+=(resting*office-(5.,15.,17.,14.,12.)[index]*release)*(1.,1.12,.70)[n-1]
                fan=(-19.,1.8,0.,-1.5,-3.)[index]*(office-.35*release) if n==1 else 0*t
                rot_bone(name,np.c_[0*t,curl*sg,fan*sg])
min_floor=np.min(foot_z,axis=0)
# Seat the planted boot on the local floor after the leg solve.
tracks[hip][:,:3]+=fk('Root')[1].inv().apply(np.c_[0*t,0*t,-min_floor])*.01
cache.clear()
# Both pupils pick up the same off-axis image, leading the turn by a few frames.
ocular_yaw=gesture([(47.38,0),(47.57,0),(47.70,-9),(47.84,-8.6),(48.12,-2),(49.56,-2),(49.74,-.8),(51.6,0)])
ocular_lift=gesture([(47.45,0),(47.58,0),(47.72,4.5),(47.96,4.),(48.2,2.),(50.4,1.8),(52,1.)])
for side in ('L','R'):
    rot_bone('J_Adj_'+side+'_FaceEye',np.c_[ocular_lift,0*t,ocular_yaw])
# Give the last reply a quiet hold until the picture has faded. Retime the
# solved walk and its world route together so the planted feet keep their spacing.
# Advance the unseen turn during the office dip. By the first readable
# corridor frame he is walking. Rejoin his original door crossing on the beat.
edit_range=(t>31.50)&(t<39.5)
source_time=PchipInterpolator([31.2,31.5,31.82,32.06,32.34,32.62,33.18,34.8,37.15,39.5,40.0],
                              [31.2,31.5,31.55,31.72,33.70,34.40,34.98,36.16,37.79,39.5,40.0])(t[edit_range])
source_frame=source_time*24
j=source_frame.astype(int);frac=(source_frame-j)[:,None]
for values in tracks.values():
    first=values[j];second=values[j+1]
    qa,qb=first[:,3:],second[:,3:]
    qb=qb*np.where((qa*qb).sum(1)<0,-1,1)[:,None]
    values[edit_range]=np.c_[first[:,:3]+(second[:,:3]-first[:,:3])*frac,unit(qa+(qb-qa)*frac)]
route[edit_range]=route[j]+(route[j+1]-route[j])*frac
distance[edit_range]=np.interp(source_time,t,distance)
# Move the longer part of the approach into the existing doorway ellipsis.
# Retime the solved footsteps and their world path together. At the desk
# the clock is back on the recorded performance.
entrance=(t>6.)&(t<13.)
clock=PchipInterpolator([5.,6.,7.4,9.,10.,11.3,12.3,12.8,13.,14.],
                        [5.,6.,8.05,10.37,11.12,11.90,12.50,12.80,13.,14.])(t[entrance])*24
a=clock.astype(int);b=a+1;frac=(clock-a)[:,None]
for values in tracks.values():
    left,right=values[a],values[b]
    qa,qb=left[:,3:],right[:,3:]
    qb=qb*np.where((qa*qb).sum(1)<0,-1,1)[:,None]
    values[entrance]=np.c_[left[:,:3]+(right[:,:3]-left[:,:3])*frac,unit(qa+(qb-qa)*frac)]
route[entrance]=route[a]+(route[b]-route[a])*frac
distance[entrance]=np.interp(clock,t*24,distance)
cache.clear()
eye=(fk('J_Adj_L_FaceEye')[0]+fk('J_Adj_R_FaceEye')[0])*.5
(out/'route.json').write_text(json.dumps(dict(rows=np.c_[route,eye,distance].round(4).tolist(),fps=24,dialogue=13,end=52),separators=(',',':')))
curves={}
for label,offset in [('CheckIn',2.5),('Yeah',19.),('Check',13+14.64)]:
    for suffix,(ts,vs) in json.loads((out/label/'face_curves.json').read_text()).items():
        keys=curves.setdefault(suffix,{0.:0.,52.:0.})
        keys.update({offset-.04:0.,**{offset+k:v*.94 for k,v in zip(ts,vs)},offset+ts[-1]+.06:0.})
eyeclose=np.clip(.25*sag+sum(np.exp(-.5*((t-c)/np.where(t<c,.047,.085))**2) for c in [1.25,3.6,7.41,11.84,15.5,18.63,21.3,24.9,27.13,30.52,34.6,38.9,42.12,46.23,48.8]),0,1)
# A single heavier blink reads in the close-up before he commits to the line.
eyeclose=np.maximum(eyeclose,.93*np.exp(-.5*((t-2.08)/np.where(t<2.08,.075,.145))**2))
curves['Fcl_EYE_Close']=dict(zip(t,eyeclose))
# Let the eyes register the restored image, then let the brows and jaw catch up.
for suffix,knots in {
    'Fcl_EYE_Surprised':[(0,0),(47.55,0),(47.82,.095),(48.16,.12),(48.7,.08),(49.58,.08),(49.87,.25),(50.4,.19),(52,.14)],
    'Fcl_BRW_Surprised':[(0,0),(18.55,0),(18.93,.12),(19.55,0),(47.7,0),(48.03,.10),(49.3,.08),(49.92,.21),(50.6,.16),(52,.14)],
    'Fcl_MTH_Surprised':[(0,0),(49.7,0),(50.17,.09),(50.74,.05),(52,.03)]
}.items():
    curves[suffix]=dict(zip(t,gesture(knots)))
with gzip.open(out/'Arrival.motion.gz','wb') as f:
    hdr=json.dumps(dict(frames=N,bones=list(tracks),curves={k:sorted(v.items()) for k,v in curves.items()})).encode()
    f.write(struct.pack('<I',len(hdr))+hdr)
    for arr in tracks.values():f.write(arr.astype('<f4').tobytes())
print('ROUTE metres',da[-1]/100,db[-1]/100,'eye height',eye[:,2].min(),eye[:,2].max(),'feet',np.min(foot_z),np.max(min_floor))
