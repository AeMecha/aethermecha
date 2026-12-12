"""A rider steadies herself on the upright as she catches the newscast."""
from pathlib import Path
import numpy as np,json,gzip,struct
from scipy.spatial.transform import Rotation as Rot
from scipy.interpolate import PchipInterpolator
from stanchion import WRIST,wrap_hand
base=Path(__file__).resolve().parents[1];data=json.loads((base/'Source/Neoma_Transit_bind.json').read_text())
ref={n:[p,loc[:7],world[:7]] for n,(p,loc,world) in data.items()};N=721;t=np.arange(N)/24
def unit(v):return v/np.maximum(1.e-8,np.linalg.norm(v,axis=-1,keepdims=True))
def tile(v):return np.tile(v,(N,1))
shared=(base.parent/'TheRuby/AlOffice/Authoring/arrival_motion.py').read_text()
exec(shared[shared.index('def bind(b):'):shared.index('breath=np.sin(idle_clock')])
def curve(vals):
    x,y=np.array(vals).T;return PchipInterpolator(x,y)(np.clip(t,x[0],x[-1]))
def orient(b,x,y,z):rot_bone(b,np.column_stack([v+t*0 for v in (x,y,z)]))
breath=np.sin(t*1.28);sway=np.sin(.71*t+.5)
notice=curve([(0,-4),(4,-5),(6,-3),(8,-7),(9.3,-16),(10.9,-19),(12.3,-17),(16,0),(18,11),(20,16),(22,10),(24,-2),(30,-6)])
hip='J_Bip_C_Hips';p,q=local(hip);shift=np.column_stack((.48*sway,.29*np.sin(t*.56),-.44+0*t))
tracks[hip]=np.c_[p+fk(ref[hip][0])[1].inv().apply(shift)*.01,q.as_quat()];cache.clear()
orient('J_Bip_C_Spine',1.7+.4*breath,.62*sway,notice*.12);orient('J_Bip_C_Chest',.7+.33*breath,.48*sway,notice*.16)
orient('J_Bip_C_Neck',.65*np.sin(.67*t)+.3*breath,-1.7,notice*.28);orient('J_Bip_C_Head',.95*np.sin(.45*t)-1.,1.3+.4*sway,notice*.49)
for sd,sg in [('L',1),('R',-1)]:
    n='J_Bip_'+sd+'_';foot=np.array(ref[n+'Foot'][2][:3]);foot[0]+=2.3*sg;foot[1]+=3*sg
    ik(n+'UpperLeg',n+'LowerLeg',n+'Foot',tile(foot),tile([.065*sg,1,0]))
    replace(n+'Foot',Rot.from_quat(tile(ref[n+'Foot'][2][3:])))
    if sd=='R':
        target=tile(WRIST);pole=tile([-.62,-.64,-.67]);handvec=[0,1,.025];cross=[.015,-.025,1.]
    else:
        target=tile([19.4,6.5,81.2]);target[:,0]+=.40*sway;target[:,1]+=.68*sway;target[:,2]+=.45*breath
        pole=tile([.54,-.78,-.13]);handvec=[.05,.19,-.99];cross=[-.12,-.98,-.17]
    ik(n+'UpperArm',n+'LowerArm',n+'Hand',target,pole)
    wrist=np.array(ref[n+'Hand'][2][:3]);i=np.array(ref[n+'Index1'][2][:3]);l=np.array(ref[n+'Little1'][2][:3])
    def frame(a,b):
        a=unit(np.array(a));c=unit(np.cross(a,b));return np.column_stack([a,np.cross(c,a),c])
    rotate=Rot.from_matrix(frame(handvec,cross)@frame((i+l)/2-wrist,i-l).T)
    replace(n+'Hand',Rot.from_quat(tile((rotate*bind(n+'Hand')).as_quat())))
    for fi,num in [('Index',15),('Middle',21),('Ring',25),('Little',29),('Thumb',10)]:
        for j in range(1,4):
            b=n+fi+str(j)
            if sd=='L' and b in ref:
                orient(b,0,sg*((23 if sd=='R' else num)+.9*np.sin(t*1.11+j*.18)),0)
    if sd=='R':wrap_hand(ref,fk,replace,tile,unit)
    orient('J_Adj_'+sd+'_FaceEye',.3,0,notice*.1+1.4*np.sin(.61*t+.18))
blink=np.maximum.reduce([np.exp(-((t-at)/.095)**2) for at in (1.35,4.89,7.92,10.39,13.8,18.62,21.46,25.8,29.56)])
keys=[(round(float(t0),4),round(float(v),4)) for t0,v in zip(t,blink)]
with gzip.open(base/'Source/Neoma_Transit.motion.gz','wb') as fd:
    h=json.dumps({'bones':list(tracks),'frames':N,'blink':keys}).encode();fd.write(struct.pack('<I',len(h)));fd.write(h)
    for v in tracks.values():fd.write(v.astype('<f4').tobytes())

