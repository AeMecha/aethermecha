"""Shot-space spray, a second flexible sensor and one expanding pressure ripple, in centimetres."""
from pathlib import Path
import numpy as np,math
here=Path(__file__).resolve().parent
exec((here/'relief_flood_caches.py').read_text().split('def jet(')[0])
def sat(x):return np.clip(x,0.,1.)
def ease(x):v=sat(x);return v*v*(3-2*v)
rng=np.random.default_rng(1058)
streaks=[(rng.uniform(-1,1),rng.uniform(-.4,.4),rng.uniform(0,1),rng.uniform(.75,1.4)) for i in range(14)]
drops=[(rng.uniform(-15,46),rng.uniform(-6,15),rng.uniform(-4,29),rng.uniform(.05,.43),rng.uniform(.12,.60)) for i in range(196)]
octa=[(0,1,2),(0,2,3),(0,3,4),(0,4,1),(5,2,1),(5,3,2),(5,4,3),(5,1,4)]
lat=np.linspace(-np.pi/2+.015,np.pi/2-.015,8);az=np.arange(12)*np.pi/6
sphere=np.array([[np.cos(h)*np.cos(b),np.cos(h)*np.sin(b),np.sin(h)] for h in lat for b in az])
sphere_faces=strip(8,12);frames=[];faces=[]
for f in range(29):
 t=f/24;parts=[];off=0
 for j,(a,b,phase,sz) in enumerate(streaks):
  q=np.linspace(0,1,23);head=ease((t-.09*phase)/(.17+.05*phase));tail=ease((t-.19-.06*phase)/.28)
  d=tail+(head-tail)*q;x=(10+a*19)*d;y=(4+b*16)*d+np.sin(d*8+phase)*1.7*d;z=(6+phase*14)*d-13*d*d-45*t*t*d
  rad=(.025+sz*1.05*np.maximum(.001,np.sin(np.pi*q))**.73*(.67+.33*np.sin(8.3*q+phase+d*2)))*max(.008,(head-tail))*(1+.18*np.sin(q*15+phase))
  vv=surface(np.stack((x+.0001*q,y,z),1),rad,8,.43);ff=strip(23,8)
  if not f:faces.extend(tuple(off+i for i in face) for face in ff)
  parts.append(vv);off+=len(vv)
 for x,y,z,delay,sz in drops:
  a=max(0,t-delay);pos=np.array([x*(a+delay*.64)*2.05,y*(a+delay*.64)*2,z*(a+delay*.64)*2.4-73*a*a])
  k=.001+sz*ease(a/.035)*(1-ease((a-.44)/.36));vv=pos+k*sphere*[1,.79,1.6]
  if not f:faces.extend(tuple(off+i for i in face) for face in sphere_faces)
  parts.append(vv);off+=len(vv)
 frames.append(np.concatenate(parts))
abc('GC_LockNine_ImpactSpray',frames,faces)
# A soft cloud breaks up the silhouette of the initial liquid sheet. Ellipsoids travel
# on separate trajectories across the lens, then thin as the heavier drops fall.
positions=rng.uniform([-.8,-.85,-.65],[1.,.85,1.],(24,3));frames=[];faces=[]
for f in range(29):
 t=f/24;parts=[]
 for j,(a,b,c) in enumerate(positions):
  delay=(j%7)*.012;age=max(0,t-delay);life=.37+.32*((j*7)%13)/12
  scale=.001+(2.0+2.2*(1-abs(c)))*ease(age/.10)*(1-ease((age-life*.43)/(life*.57)))
  center=np.array([(8+a*26)*age*2.4,(6+b*12)*age*1.6,(6+c*14)*age*2.6-35*age*age])
  parts.append(center+sphere*[1.36,.85,1.03]*scale)
  if not f:faces.extend(tuple(j*len(sphere)+i for i in face) for face in sphere_faces)
 frames.append(np.concatenate(parts))
abc('GC_LockNine_ImpactMist',frames,faces)
frames=[];s=np.linspace(0,1,72)
for f in range(90):
 reach=.20+.44*ease((f-31)/8)+.36*ease((f-39)/10)-.21*ease((f-66)/17)
 path=[]
 for v in s*reach:
  if v<.64:
   k=v/.64;pt=(1-k)*np.array([42.,-145,329])+k*np.array([19.,-104,308])+np.sin(np.pi*k)*np.array([7.,-5,7+2*np.sin(f*.11)])
  else:
   k=(v-.64)/.36;pt=(1-k)*np.array([19.,-104,308])+k*np.array([-9.,-13,316])+np.sin(np.pi*k)*np.array([4.,0,8+np.sin(f*.18)])
  path.append(pt)
 radii=(3.06*(1-s)**.57+.075)*(1+.095*np.sin(s*35-f*.18))
 frames.append(surface(np.array(path),radii,12,.80))
abc('GC_UnitTwo_SecondSensor',frames,strip(72,12))
frames=[];a=np.linspace(0,math.tau,241);cross=np.linspace(-1,1,7)
for f in range(39):
 radius=4+3.7*f;size=.035+.78*ease(f/5)*(1-ease((f-24)/13))
 r=radius+np.sin(a*3+.3)*1.1+np.sin(a*7)*.5
 rr=r[:,None]+cross[None,:]*size*.97
 z=.08+np.exp(-4*cross**2)[None,:]*size*.65+.04*np.cos(4*a[:,None])
 frames.append(np.stack((rr*np.cos(a[:,None]),rr*np.sin(a[:,None]),z),2).reshape(-1,3))
abc('GC_LockNine_ShutterRipple',frames,strip(len(a),len(cross),False))
print('IMPACT CACHES READY')
