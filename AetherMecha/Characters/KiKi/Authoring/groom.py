"""Comb the side part, long shoulder layers and fringe. Bake a damped response from KiKi's actual head motion."""
from pathlib import Path
import gzip,json,subprocess,tempfile
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.ndimage import gaussian_filter1d
D=Path(__file__).resolve().parents[1];ruby=D.parents[1]/'Environments/RefluxCity/TheRuby';S=D/'Exports'
rng=np.random.default_rng(408);K=15552;P=25
u=np.linspace(0,1,P)[None,:]
def smooth(a,b,x):
    v=np.clip((x-a)/(b-a),0,1);return v*v*(3-2*v)
def mix(a,b,x):return a*(1-x)+b*x
def rand(a,b):return rng.uniform(a,b,(K,1))
# Fine families share a combing path; neighboring strands still separate at the lower curls.
cluster=rng.integers(0,162,(K,1));seeds=np.random.default_rng(826)
theta=(np.pi*2*(cluster+.5)/162 + rand(-.031,.031)+np.pi)%(np.pi*2)-np.pi
side=np.where(theta<0,-1,1);mag=abs(theta);fringe=mag<.88;temple=smooth(.90,1.22,mag)*(1-smooth(1.72,2.12,mag))
phase=seeds.uniform(-np.pi,np.pi,162)[cluster];fine=rand(-np.pi,np.pi);layer=rand(0,1)
height=np.where(fringe,mix(159.6,155.9,mag/.90)+rand(-1.5,1.7),mix(103,108,mag/np.pi)+11*layer+rand(-3.3,3.1))
theta=theta+side*.15*(1-u)**2;root=rand(.045,.43)
arc=np.where(fringe,u,np.minimum(u/.385,1));phi=np.where(fringe,root+(np.arccos(np.clip((height-155.24)/12.42,-1,1))-root)*arc,root+(1.52-root)*arc)
crest=(1.2-layer*.95)+.29*np.sin(phase+u*2.7)
x=(10.02+crest)*np.sin(phi)*np.sin(theta)-1.45*(1-arc)**2
y=.63-(10.63+crest)*np.sin(phi)*np.cos(theta)
z=155.24+(12.42+crest)*np.cos(phi)
w=np.clip((u-.385)/.615,0,1);s=smooth(0,.6,w);val=(np.sin(w*6.8+phase)*1.08+np.sin(w*11.7+fine)*.27)*w
lower_x=(11.0+3.3*temple+1.3*np.sin(mag))*np.sin(theta)
lower_y=13.0*(-np.cos(theta))+.9+2.6*(1-temple)
# Over-shoulder lengths skirt the collarbone, with a clear opening for the ruby badge.
lower_y=mix(lower_y,-9.9,temple*.92)
x=np.where(fringe,x,x*(1-s)+lower_x*s+side*(2.7*temple*np.sin(w*np.pi)+1.4*w)+val+side*layer*.50)
y=np.where(fringe,y,y*(1-s)+lower_y*s+1.25*np.sin(w*np.pi+.62*phase)*w+layer*1.0)
z=np.where(fringe,z,z*(1-w)+height*w)
# Sweep the front part across the brow; keep the eyes exposed.
x+=np.where(fringe,.75*np.sin(u*np.pi*.89)*(.4+mag/.90),0);y-=np.where(fringe,.42*np.sin(np.pi*u),0)
# Short temple layers traverse the junction between fringe and mantle and conceal the scalp seam.
fills=np.arange(K)[:,None]>=12960
af=side*(rand(.33,1.06)+.65*u+.12*np.sin(np.pi*u))
ph=rand(.06,.37)+(rand(1.36,1.74)-.19)*u
fx=(10.87+.31*layer)*np.sin(ph)*np.sin(af)-1.15*(1-u)**2
fy=.63-(11.15+.32*layer)*np.sin(ph)*np.cos(af);fz=155.24+(13.18+.35*layer)*np.cos(ph)
x=np.where(fills,fx,x);y=np.where(fills,fy,y);z=np.where(fills,fz,z);fringe=fringe|fills
p=np.stack((-x,y,z),axis=-1).astype('f');widths=(rand(.027,.049)*(.72+.28*smooth(0,.08,u))*(1-.87*smooth(.72,1,u))).astype('f')
weights=(smooth(.11,.94,u)**1.36)*np.where(fringe,.20,1.)
length=np.linalg.norm(np.diff(p,axis=1),axis=2);skeleton=json.loads((ruby/'SensualPrime/Source/partner_rigs.json').read_text())['Sample3']['bones']
take=json.load(gzip.open(ruby/'RyderBar/Source/Bartender.json.gz','rt'));N=take['N'];q={};pos={}
for name,(par,rest,wrest,*_) in skeleton.items():
    local=np.broadcast_to(take['tracks'].get(name,[rest]),(N,10));rq=Rotation.from_quat(local[:,3:7])
    if par in q:q[name]=q[par]*rq;pos[name]=pos[par]+q[par].apply(local[:,:3]*skeleton[par][2][7:])
    else:q[name]=rq;pos[name]=local[:,:3]
head='J_Bip_C_Head';pivot=np.asarray(skeleton[head][2][:3]);turn=q[head]*Rotation.from_quat(skeleton[head][2][3:7]).inv();hp=pos[head];t=np.arange(N)/24
lag=gaussian_filter1d(turn.as_rotvec(),2.6,axis=0,mode='nearest')[np.maximum(0,np.arange(N)-4)]-turn.as_rotvec()
shift=(gaussian_filter1d(hp,2.8,axis=0,mode='nearest')[np.maximum(0,np.arange(N)-4)]-hp)*.75
# The Blender file uses the same rest guides as the native groom.
np.savez_compressed(S/'KiKi_Strand_Rest.npz',points=p,widths=widths)
with tempfile.TemporaryDirectory(prefix='kiki-curves-') as tmp:
    exe=Path(tmp)/'writer'
    subprocess.run(['bash',str(ruby.parents[0]/'OpeningDream/Authoring/Grooms/build_writer.sh'),str(D/'Authoring/strand_writer.cpp'),str(exe)],check=True)
    with subprocess.Popen([str(exe),str(S/'GR_KiKi_Sapphire.abc'),str(S/'KiKi_AtTheRail.abc')],stdin=subprocess.PIPE) as proc:
        def write(arr):proc.stdin.write(np.ascontiguousarray(arr).tobytes())
        write(np.array([K,P,N],'<i4'));write(widths);write(p)
        for f,sec in enumerate(t):
            wv=np.stack([1.65*np.sin(1.05*sec-3.4*u+.24*phase)+.49*np.sin(1.75*sec-4.2*u+phase)+.12*np.sin(2.25*sec+fine+7*u),
                         .77*np.sin(.91*sec-2.8*u+.27*phase)+.24*np.sin(1.89*sec+phase-2*u),.28*np.sin(1.17*sec-4*u+.24*phase)],axis=-1)
            # Rotate free lengths about the moving head, then enforce strand arc length.
            off=np.cross(np.broadcast_to(lag[f],p.shape),p-pivot)+shift[f]+wv
            goal=p+off*weights[:,:,None];direction=np.diff(goal,axis=1);direction*= (length/np.maximum(.00001,np.linalg.norm(direction,axis=2)))[:,:,None]
            solved=np.concatenate([p[:,:1],p[:,:1]+np.cumsum(direction,axis=1)],axis=1).astype('f');write(solved)
        proc.stdin.close();assert proc.wait()==0
print('Sapphire lengths',K,'strands',N,'samples')
