"""Continuous leaking main and low sheets of water, photographed against the dark exchange."""
from pathlib import Path
import math,sys,random,numpy as np
here=Path(__file__).resolve().parent;source=here.parent/'Source/Relief'
e={'__file__':str(here/'pursuit_caches.py')};exec((here/'pursuit_caches.py').read_text().split('limbs=')[0],e);e['src']=source;abc=e['abc'];rng=np.random.default_rng(1169)
def strip(rows,sides,closed=True):
 return [(k*sides+i,k*sides+(i+1)%sides,(k+1)*sides+(i+1)%sides,(k+1)*sides+i) for k in range(rows-1) for i in range(sides if closed else sides-1)]
def surface(path,radii,n=8,flat=1):
 t=np.gradient(path,axis=0);t/=np.maximum(np.linalg.norm(t,axis=1)[:,None],1e-8)
 b=np.cross(t,np.tile([0.,1.,0.],(len(t),1)));b/=np.maximum(1.e-5,np.linalg.norm(b,axis=1)[:,None]);c=np.cross(t,b)
 ph=np.arange(n)*math.tau/n
 return (path[:,None,:]+radii[:,None,None]*(b[:,None,:]*np.cos(ph)[None,:,None]+flat*c[:,None,:]*np.sin(ph)[None,:,None])).reshape(-1,3)
def jet(k,t):
 s=np.linspace(0,1,71);phase=k*1.78;t=t*math.tau;wav=np.sin(2*t-s*15+phase);small=np.sin(4*t-31*s+k*.61)
 x=113*s+(2.1*k-7)*s**.65+(2.8*wav+1.5*small)*s
 y=(k-3.7)*2.1+s*(9*np.sin(phase+2*s)+2.6*wav)
 z=263-12*s-248*s*s+2*s*small
 r=(1.7+2.5*(k==3)+1.6*(k==4))*(1.13-.35*s)*(1+.18*wav+.21*small)
 return surface(np.stack((x,y,z),1),r,8,1.2)
def spray(i,t):
 phase,rate,ang,mag,height=params[i];u=(phase+t*rate)%1.;c=np.array([112+math.cos(ang)*mag*u,(i%7-3)*2.3+math.sin(ang)*mag*u,4+4*height*u*(1-u)])
 v=np.array([math.cos(ang)*mag,math.sin(ang)*mag,4*height*(1-2*u)]);v/=max(.001,np.linalg.norm(v));w=np.cross(v,[0,1,0]);w/=max(.001,np.linalg.norm(w));b=np.cross(v,w)
 radius=(.45+1.03*(i%4==0))*(.10+.90*np.sin(np.pi*u)**.28);return np.array([c-v*radius*2.9,c+w*radius,c+b*radius,c-w*radius,c-b*radius,c+v*radius*2.9])
params=[(rng.random(),rng.integers(1,4),rng.uniform(0,math.tau),rng.uniform(16,86),rng.uniform(5,62)) for i in range(120)]
octa=[(0,1,2),(0,2,3),(0,3,4),(0,4,1),(5,2,1),(5,3,2),(5,4,3),(5,1,4)]
for cat in ['Curtain','Drops','Rings']:
 frames=[];faces=[]
 for f in range(49):
  t=f/48;arr=[];off=0
  for j in range({'Curtain':8,'Drops':120,'Rings':8}[cat]):
   if cat=='Curtain':v=jet(j,t);ind=strip(71,8)
   elif cat=='Drops':v=spray(j,t);ind=octa
   else:
    u=(t+j/8)%1.;ang=np.arange(49)*math.tau/48
    r=3.+u*86;co=np.cos(ang);si=np.sin(ang);sz=.20+.94*np.sin(math.pi*u)**1.5
    path=np.stack((112+co*(r+1.3*np.sin(3*ang+j)),-2+si*.77*r,5.1+.14*np.sin(4*ang+j)),1)
    v=np.empty((49,2,3));v[:,0,:]=path-np.stack((co,si,0*si),1)*sz;v[:,1,:]=path+np.stack((co,si,0*si),1)*sz
    v=v.reshape(-1,3);ind=strip(49,2,False)
   arr.append(v)
   if not f:faces.extend(tuple(off+p for p in pp) for pp in ind)
   off+=len(v)
  frames.append(np.concatenate(arr))
 abc('GC_BurstMain_'+cat,frames,faces)
# A soft-edged, twisting liquid-metal filament fires through the broken laminate.
def ease(f,a,b):
 q=np.clip((f-a)/(b-a),0,1);return q*q*(3.-2*q)
vframes=[];s=np.linspace(0,1,72);faces=strip(72,12)
for f in range(90):
 start=np.array([-30,-127,312]);eye=np.array([18.,-104.,303.]);chest=np.array([9.,-13.,303.])
 grow=ease(f,28,37);breach=.91*ease(f,37,45)+.09*ease(f,45,47);reaction=ease(f,46,58);ret=ease(f,64,86)
 reach=.17+.51*grow+.32*breach-.30*ret
 u=s*reach;path=[]
 for j,h in enumerate(u):
  if h<=.68:
   k=h/.68;p=start+(eye-start)*k+np.array([1.8,-11,9*np.sin(math.pi*k+f*.09)])*math.sin(math.pi*k)
  else:
   k=(h-.68)/.32;p=eye+(chest-eye)*k+np.array([2*np.sin(f*.19),0.,-4.-2*reaction])*math.sin(math.pi*k)
  path.append(p)
 r=(3.45*(1-s)**.58+.065)*(1+.14*np.sin(s*42-f*.25))
 vframes.append(surface(np.array(path),r,12,.74))
abc('GC_UnitTwo_ThroughGlass',vframes,faces)
print('FLOOD AND STRIKE READY')
