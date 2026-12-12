"""An asymmetric, planted attack against the actual exterior of the sealed Unit Two canopy."""
from pathlib import Path
import numpy as np,math,sys,json
a=Path(__file__).resolve().parent;D=a.parent/'Source/Relief'
lib=a/'pursuit_caches.py';env={'__file__':str(lib)}
exec(lib.read_text().split("for surface in ('Hide'")[0],env);env['src']=D
parts=env['parts'];limbs=env['limbs'];align=env['align'];unit=env['unit'];abc=env['abc']
sys.path.insert(0,str(env['orig'].parent/'Authoring'));from crimstalker_fangs import form,tube,faces as blade_faces
def sat(x):return max(0,min(1,x))
def ease(x):x=sat(x);return x*x*(3-2*x)
def between(f,a,b):return ease((f-a)/(b-a))
points=np.array(json.loads((D/'CanopyContact.json').read_text()))
yaw=-.29;rot=np.array([[math.cos(yaw),-math.sin(yaw),0],[math.sin(yaw),math.cos(yaw),0],[0,0,1.]])
origin=np.array([-40.,-151.,218.]);size=.84
def world(v):return v@rot.T*size+origin
def local(p):return (p-origin)@rot/size
vertices=next(v for (cat,p),(v,_) in parts.items() if p=='Husk')
wrist=limbs[1][1][2];subset=vertices[(np.linalg.norm(vertices-wrist,axis=1)<39)&(vertices[:,0]>33)&(vertices[:,2]<52)]
tip=subset[np.argmax(subset[:,1])]
print('Leading claw rest',tip,'wrist',wrist,flush=True)
def lift(f):
 # Brace with the rear legs, throw the shoulders, then absorb the blow while the claw stays against the pane.
 load1=between(f,57,79)*(1-between(f,80,85));hit1=between(f,79,85)*(1-between(f,86,94))
 load2=between(f,87,98)*(1-between(f,99,103));hit2=between(f,98,103)*(1-between(f,105,122))
 return np.array([-9*load1-10*load2+7*hit1+8*hit2,-26*load1-33*load2+17*hit1+24*hit2,1.5*math.sin(f*.087)+9*load1+12*load2-5*hit1-7*hit2])
def target(j,f):
 # The left hand levers against the side jamb, both hind feet bear against metal.
 if j!=1:
  p=np.array([[-74.,-82.,276.],points[0],[-77.,-77.,206.],[-10.,-87.,219.]][j])
  return local(p)-np.array([0,9,-3])
 pre=points[0]+[-13,-8,-26];cock=points[0]+[-16,-63,13]
 p=pre+(cock-pre)*between(f,56,79)
 p+=(points[0]-[0,1.0,0]-cock)*between(f,80,85)
 p+=np.array([-4,-46,13])*between(f,87,97)
 second=points[1]+[0,10.,-2]
 p+=(second-(points[0]-[0,1,0]+[-4,-46,13]))*between(f,99,103)
 p+=np.array([1,-2,-7])*between(f,119,148)
 return local(p)-(tip-wrist)
frames=range(0,177)
def weights(v):
 dist=[np.minimum(seg(v,[-5,-24,52],[-4,8,87]),seg(v,[-4,8,87],[-9,49,113]))*.70]
 for name,(a,b,c),phase in limbs:dist.extend([seg(v,a,b),seg(v,b,c),seg(v,c,c+[0,20,-7])*.65])
 d=np.stack(dist);w=np.exp(-np.clip((d-d.min(0))/(2*7.1**2),0,60));return w/w.sum(0)
def seg(v,a,b):
 a=np.array(a);b=np.array(b);d=b-a;u=np.clip((v-a)@d/(d@d),0,1);return ((v-a-u[:,None]*d)**2).sum(1)
def body(v,w,f):
 shift=lift(f);defs=[v+shift]
 for j,(name,(a,b,c),_) in enumerate(limbs):
  shoulder=a+shift;goal=target(j,f);direction=unit(goal-shoulder);l=np.linalg.norm(b-a);m=np.linalg.norm(c-b)
  dist=np.clip(np.linalg.norm(goal-shoulder),abs(l-m)+.1,l+m-.11)
  along=(l*l-m*m+dist*dist)/(2*dist);pole=b-a;pole=unit(pole-direction*np.dot(direction,pole))
  knee=shoulder+direction*along+pole*math.sqrt(max(.01,l*l-along*along));end=shoulder+direction*dist
  defs.extend([(v-a)@align(b-a,knee-shoulder).T+shoulder,(v-b)@align(c-b,end-knee).T+knee,v-c+end])
 return np.einsum('ij,ijk->jk',w,np.stack(defs))
def head(v,f,jaw):
 shift=lift(f);turn=.08*math.sin(f*.078)+.095*between(f,62,85);q=v-[-9,49,113];c,s=math.cos(turn),math.sin(turn)
 return q@np.array([[c,-s,0],[s,c,0],[0,0,1]])+[-9,49,113]+shift+[0,1.4,-(3.5+3.8*math.sin(f*.17)) if jaw else 0]
for category in ('Hide','Marrow','Alloy','Eyes','Feelers'):
 polys=[];clips=[[] for f in frames];offset=0
 if category=='Feelers':
  for it,f in enumerate(frames):
   for j in range(4):
    p,r,_=form(j,656 if j==0 else 780);k=np.linspace(0,1,len(p))**1.5
    p[:,0]+=k*(4.4*math.sin(f*.12+j));p[:,1]-=k*(17.+5*math.sin(f*.085+j));p[:,2]+=k*(-5+6*np.sin(f*.11+j-2*k))
    # The feelers follow the face and fold along the outside of the screen.
    pos=world(head(tube(p,r,16)+[-9,49,113],f,False));pos[:,1]=np.minimum(pos[:,1],-110+np.maximum(0,abs(pos[:,0])-30)*.15)
    clips[it].append(pos)
  polys=blade_faces(39,16)
 else:
  for (cat,part),(whole,fs) in parts.items():
   if cat!=category:continue
   ids=sorted({i for face in fs for i in face});v=whole[ids];m={j:i+offset for i,j in enumerate(ids)};offset+=len(ids)
   polys.extend(tuple(m[k] for k in pp) for pp in fs);w=weights(v) if part=='Husk' else None
   for it,f in enumerate(frames):clips[it].append(world(body(v,w,f) if part=='Husk' else head(v,f,part=='Jaw')))
 abc('GC_UnitTwo_Rake'+category,[np.concatenate(p) for p in clips],polys,step=1)
for f in (85,103):
 shoulder=limbs[1][1][0]+lift(f);goal=target(1,f);a,b,c=limbs[1][1];distance=np.linalg.norm(goal-shoulder);reach=np.linalg.norm(b-a)+np.linalg.norm(c-b)
 print('REACH margin and projected tip',f,reach-distance,world(shoulder+unit(goal-shoulder)*min(reach-.11,distance)+tip-wrist),flush=True)
print('PERFORMANCE READY')
