"""Bake damped strand follow-through against the posed chest in head space."""
from pathlib import Path
import json,sys,subprocess
import numpy as np
src=Path(__file__).resolve().parents[1]/'Source'
data=np.load(sys.argv[1]);writer=sys.argv[2]
points=data['points'];width=data['width'];kind=data['kind'];basis=data['basis'].astype('f')
escape='--escape' in sys.argv
follow='--backtrack' in sys.argv or escape
prefix='Recognition' if escape else 'Backtrack' if follow else 'Search'
joints=np.load(src/(prefix+'HeadChest.npy')).astype('f');route=np.array(json.loads((src/(prefix+'Route.json')).read_text()))[:,:3]*.01
world=route*np.array([1,-1,1]);world=world.astype('f')
def apply(m,p):return p@m[:3,:3].T+m[:3,3]
def convert(p):return np.ascontiguousarray(p@basis[:3]+basis[3],dtype='<f4')
rng=np.random.default_rng(744)
n,k=points.shape[:2];fibre=np.linspace(0,1,k,dtype='f')[None,:]
length=np.linalg.norm(np.diff(points,axis=1),axis=2).sum(1)
rate=np.choose(kind,[.09,1.,.18,.32,.05]).astype('f')[:,None]
flex=(np.clip(length/.35,.15,1.12)[:,None]*rate*fibre**1.55).astype('f')
phase=(5*points[:,0,0]+4*points[:,0,1]+rng.normal(0,.17,n)).astype('f')[:,None]
beard=kind==3;long=kind==1
gx,gz,surface=(data[q] for q in ('gx','gz','front'));worst=1.;ncontact=0
def coat_y(p):
    x=np.clip((p[...,0]-gx[0])/(gx[1]-gx[0]),0,len(gx)-1.001);z=np.clip((p[...,2]-gz[0])/(gz[1]-gz[0]),0,len(gz)-1.001)
    i=x.astype(int);j=z.astype(int);a=x-i;b=z-j
    return (1-b)*((1-a)*surface[j,i]+a*surface[j,i+1])+b*((1-a)*surface[j+1,i]+a*surface[j+1,i+1])
mustache=kind==4
# Build a continuous motion history across the cuts. Two delayed positions
# follow the jaw through the walk and turn. A long lock responds later at
# the tip than at the middle; adjacent locks share the same air current.
def beard_history():
    origins=[]
    rotations=[]
    offset=0
    anchor=np.array([0.,-.15,1.37,1.])
    for name in ('Search','Backtrack','Recognition'):
        pose=np.load(src/(name+'HeadChest.npy'))[:,0]
        path=np.array(json.loads((src/(name+'Route.json')).read_text()))
        if name!=prefix:
            pose=pose[:-1];path=path[:-1]
        angle=-np.deg2rad(path[:,3]) if path.shape[1]>3 else np.zeros(len(path))
        r=np.tile(np.eye(3),(len(path),1,1))
        r[:,0,0]=r[:,1,1]=np.cos(angle)
        r[:,0,1]=-np.sin(angle);r[:,1,0]=np.sin(angle)
        centres=np.einsum('nij,nj->ni',r,(pose@anchor)[:,:3])+path[:,:3]*[.01,-.01,.01]
        origins.extend(centres);rotations.extend(r@pose[:,:3,:3])
        if name==prefix:break
        offset+=len(path)
    origins=np.asarray(origins);axes=np.asarray(rotations)
    def delayed(tau):
        a,b=origins[0].copy(),origins[0].copy()
        gain=1.-np.exp(-1./(24.*tau))
        out=[]
        for origin,rotation in zip(origins,axes):
            a+=gain*(origin-a)
            b+=gain*(a-b)
            # Limit the drag during steady forward travel.
            out.append(.047*np.tanh((rotation.T@(b-origin))/.064))
        return np.asarray(out[offset:],dtype='f')
    return delayed(.059),delayed(.139),offset
fast_drag,slow_drag,beard_start=beard_history()
locks=points[beard].copy()
segments=np.linalg.norm(np.diff(locks,axis=1),axis=-1)
total_length=segments.sum(1,keepdims=True)
arc=np.cumsum(np.pad(segments,((0,0),(1,0))),axis=1)/np.maximum(total_length,.0001)
softness=np.clip((total_length-.019)/.227,0.,1.15)
lock_phase=locks[:,0,0:1]*10.+(locks[:,0,2:3]-1.52)*7.+rng.normal(0.,.11,(len(locks),1))
def flowing_beard(frame):
    t=(frame+beard_start)/24.
    delay=arc*1.62+lock_phase
    wave=np.sin(1.92*t-delay)+.35*np.sin(3.08*t-.77*delay+.8)
    drag=fast_drag[frame]+(slow_drag[frame]-fast_drag[frame])*arc[:,:,None]
    move=drag*arc[:,:,None]**1.30
    move[:,:,0]+=arc**1.38*(.021*wave+.0030*np.sin(3.87*t+2.*lock_phase-2.8*arc))
    move[:,:,1]+=arc**1.55*(-.007+.010*np.sin(1.61*t+.5*lock_phase-1.6*arc))
    move[:,:,2]+=arc**1.60*(.003*np.sin(2.30*t+lock_phase-2.0*arc))
    moved=locks+move*softness[:,:,None]
    # Bend the individual hairs while preserving each combed segment's length.
    for j in range(1,k):
        d=moved[:,j]-moved[:,j-1]
        moved[:,j]=moved[:,j-1]+d*(segments[:,j-1]/np.maximum(1.e-8,np.linalg.norm(d,axis=1)))[:,None]
    return moved
if escape or not follow:
    from scipy.spatial import cKDTree
    performance=json.loads((src/(prefix+'Visemes.json')).read_text())
    assert performance['targets']==list('AIUEO')
    mouth=np.array(performance['weights'],dtype='f')
    surface_motion=np.load(src/'RecognitionBeardSkin.npz')
    tree=cKDTree(surface_motion['rest'])
    def follow_skin(anchors):
        distance,ids=tree.query(anchors,k=6)
        weight=1./np.maximum(.0012,distance)**2
        weight/=weight.sum(axis=-1,keepdims=True)
        return np.einsum('v...kj,...k->v...j',surface_motion['delta'][:,ids],weight).astype('f')
    beard_motion=follow_skin(points[beard,0,:])
    mustache_motion=follow_skin(points[mustache])
with subprocess.Popen([writer,str(Path(sys.argv[4]) if follow else Path(sys.argv[3]) if len(sys.argv)>3 else src/'GR_Spyder_Surveyor.abc'),str(src/('Spyder_RecognitionFollow.abc' if escape else 'Spyder_BacktrackFollow.abc' if follow else 'Spyder_SearchFollow.abc'))],stdin=subprocess.PIPE) as proc:
    def send(p):proc.stdin.write(p.tobytes())
    send(np.array([n,k,len(joints[::2])],dtype='<i4'));send(convert(points));send(width.astype('<f4'))
    for frame in range(0,len(joints),2):
        head,chest=joints[frame];back=max(0,frame-5)
        past=joints[back,0].copy();past[:3,3]+=.38*(world[back]-world[frame])
        lag=apply(np.linalg.inv(head)@past,points)-points
        mag=np.linalg.norm(lag,axis=2,keepdims=True);lag*=.041*np.tanh(mag/.041)/np.maximum(mag,1.e-8)
        t=frame/24+(25 if escape else 0);wave=np.sin(t*1.34+phase-fibre*1.76)+.36*np.sin(t*2.02+phase*.64-fibre*2.48)
        p=points.copy()+lag*flex[...,None]*.86
        p[:,:,0]+=flex*(.023*wave+.005*np.sin(t*.73+phase+fibre))
        p[:,:,1]+=flex*(.006+.009*np.sin(1.12*t+phase+.4-1.5*fibre))
        p[:,:,2]+=flex*.0065*np.cos(1.22*t+phase*.7-fibre*1.2)
        p[beard]=flowing_beard(frame)
        if escape or not follow:
            weights=mouth[frame]
            chin=np.einsum('v,vnj->nj',weights,beard_motion)
            p[beard]+=chin[:,None,:]*(1.-.38*fibre[:,:,None])
            p[mustache]+=np.einsum('v,vnkj->nkj',weights,mustache_motion)
        # Constrain the lower beard against the actual collar/pocket surface,
        # separately from the head. Keep a few millimetres of breathing room.
        rel=np.linalg.inv(chest)@head;coat=apply(rel,p[beard]);front=coat_y(coat)
        affected=(coat[:,:,2]<1.503)&(front<.24)
        desired=front-.008
        lift=np.maximum(0,coat[:,:,1]-desired)*affected
        coat[:,:,1]-=lift
        ncontact+=np.count_nonzero(lift>.0001)
        if np.any(affected):worst=min(worst,np.min((front-coat[:,:,1])[affected]))
        p[beard]=apply(np.linalg.inv(rel),coat)
        # Let the nape clear the rising back of the coat as he leans forward.
        back_hair=apply(rel,p[long]);z=back_hair[:,:,2];y=back_hair[:,:,1]
        weight=np.clip((1.505-z)/.13,0,1)*np.clip((y+.006)/.085,0,1)
        back_hair[:,:,1]+=weight*np.maximum(0,.148-y)
        p[long]=apply(np.linalg.inv(rel),back_hair)
        send(convert(p))
    proc.stdin.close();assert proc.wait()==0
assert worst>=.0079,worst
print('GROOM',n,k,'frames',len(joints[::2]),'beard to coat minimum mm',round(worst*1000,2),'contact adjustments',ncontact)

