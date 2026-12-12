"""Reuse the chase sculpt topology for a planted lunge, pin, tug, and listening hold."""
from pathlib import Path
import sys,math,numpy as np
a=Path(__file__).resolve().parent;library=a/'pursuit_caches.py'
env={'__file__':str(library)};exec(library.read_text().split("for surface in ('Hide'")[0],env)
abc=env['abc'];deform=env['deform'];parts=env['parts'];raw=env['orig'];env['src']=a.parent/'Source/Relief'
sys.path.insert(0,str(raw.parent/'Authoring'))
from crimstalker_fangs import form,tube,faces as blade_faces
def ease(v):
 x=np.clip(v,0,1);return x*x*(3-2*x)
def performance(v,f,head=False,jaw=False):
 # Frame twelve makes shoulder contact. The forefeet take the weight as the jaw descends.
 q=min(f/26,.67);base=deform(v,q+.19,head,jaw);spring=math.sin(math.pi*ease(f/21))
 low=ease((f-15)/27);tug=ease((f-36)/11)*sum(math.exp(-((f-c)/5.)**2) for c in (48,67,105,144,185))
 scent=low*(2.0*math.sin(f*.13)+1.2*math.sin(f*.071))
 def skull(points):
  pivot=np.array([-9,49,113]);p=points-pivot
  ang=-.73*low+.14*tug-.06*spring;c=math.cos(ang);s=math.sin(ang)
  p=p@np.array([[1,0,0],[0,c,s],[0,-s,c]])
  return p+pivot+[2.4*tug,13*spring+8*low-8*tug,19*spring-60*low+6*tug+scent]
 if head:
  out=skull(base)
  if jaw:out+=np.array([0,-2,-3])*(.2+.65*tug+.23*low*(1+math.sin(f*.19)))
  return out
 z=base[:,2];front=ease((v[:,1]+30)/83);upper=ease((z-13)/78)
 out=base.copy();out[:,2]+=19*spring*upper-low*upper*(13+44*front)+upper*front*(6*tug+scent)
 out[:,1]+=upper*(spring*13+low*(3+5*front)-8*tug*front)
 # Let the forward claws reach and settle on either side of the body while the back toes stay on the ground.
 paws=ease((v[:,1]-15)/55)*(1-upper);out[:,1]+=paws*low*13;out[:,2]-=paws*low*5
 return out
frames=list(range(0,202,3))
for surf in ('Hide','Marrow','Alloy','Eyes','Feelers'):
 clips=[[] for _ in frames];faces=[];off=0
 if surf=='Feelers':
  for it,f in enumerate(frames):
   out=[];lock=ease((f-12)/29)
   for j in range(4):
    p,r,_=form(j,656 if j==0 else 780);v=np.linspace(0,1,len(p));sg=1 if j%2 else -1
    p[:,0]+=v*v*(sg*8+5*math.sin(f*.13+j));p[:,2]-=v*v*(13*lock-3*np.sin(f*.13-v*3))
    p[:,1]+=v*v*(5+5*np.sin(f*.15+j-v*2))
    out.append(performance(tube(p,r,16)+[-9,49,113],f,True))
   clips[it]=out
  faces=blade_faces(39,16)
 else:
  for (cat,part),(whole,polys) in parts.items():
   if cat!=surf:continue
   ids=sorted({j for pp in polys for j in pp});table={v:i+off for i,v in enumerate(ids)};off+=len(ids);pts=whole[ids]
   faces.extend(tuple(table[j] for j in pp) for pp in polys)
   for i,f in enumerate(frames):clips[i].append(performance(pts,f,part!='Husk',part=='Jaw'))
 abc('GC_Breach_'+surf,[np.concatenate(sl) for sl in clips],faces,step=3)
print('BREACH CACHES COMPLETE')

