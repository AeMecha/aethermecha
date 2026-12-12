"""Animate the jaw to the performer's visor. The shoulders carry through after contact."""
from pathlib import Path
import sys,math,numpy as np
a=Path(__file__).resolve().parent;sys.path.insert(0,str(a))
from relief_breach_stage import attack,mark
env={'__file__':str(a/'relief_stalker_performance.py')};exec((a/'relief_stalker_performance.py').read_text().split('frames=list')[0],env)
parts,abc,perf,form,tube,blade_faces=(env[k] for k in ('parts','abc','performance','form','tube','blade_faces'))
frames=list(range(0,97));jaw=np.array([[-9.,62.,106.]])
def ease(f,a,b):
 x=np.clip((f-a)/(b-a),0,1);return x*x*(3-2*x)
def displacement(f):
 t=(559+f)/24;p=attack(6,t,.953)
 yaw=math.radians(p[5]);c,s=math.cos(yaw),math.sin(yaw);m=np.array([[c,-s,0],[s,c,0],[0,0,1.]])
 target=(np.array(mark(1,'eye',t))-p[:3])@m/np.array(p[6:]);target+=np.array([-1.,-3.2,2.])
 rest=perf(jaw,f,True,True)[0];retract=ease(f,32,45)*(1-ease(f,46,52));shoot=ease(f,46,53)*(1-.72*ease(f,58,73))
 return np.array([0,-14,12])*retract+(target-rest)*shoot
delta=[displacement(f) for f in frames]
def shape(pts,f,head,jaw=False):
 out=perf(pts,f,head,jaw)
 if head:return out+delta[f]
 k=ease(pts[:,1],-28,49)*ease(pts[:,2],8,92)
 return out+delta[f]*k[:,None]
for cat in ('Hide','Marrow','Alloy','Eyes','Feelers'):
 clips=[[] for f in frames];faces=[];off=0
 if cat=='Feelers':
  for f in frames:
   for j in range(4):
    p,r,_=form(j,656 if j==0 else 780);k=np.linspace(0,1,len(p))**2
    p[:,2]-=k*(8+8*math.sin(f*.12+j));p[:,0]+=k*4*math.sin(f*.092+j)
    clips[f].append(shape(tube(p,r,16)+[-9,49,113],f,True))
  faces=blade_faces(39,16)
 else:
  for (surf,part),(whole,polys) in parts.items():
   if surf!=cat:continue
   ids=sorted({i for poly in polys for i in poly});index={i:j+off for j,i in enumerate(ids)};off+=len(ids);pts=whole[ids]
   faces.extend(tuple(index[p] for p in poly) for poly in polys)
   for f in frames:clips[f].append(shape(pts,f,part!='Husk',part=='Jaw'))
 abc('GC_VisorLunge_'+cat,[np.concatenate(arr) for arr in clips],faces)
print('LUNGE TO VISOR',delta[53],flush=True)
