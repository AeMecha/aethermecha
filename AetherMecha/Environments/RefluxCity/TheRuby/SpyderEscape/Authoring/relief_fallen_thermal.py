"""Thermal silhouettes start at the sampled bones of the bodies visible on the grating."""
import json,numpy as np,math
from pathlib import Path
here=Path(__file__).resolve().parent
exec((here/'relief_flood_caches.py').read_text().split('def jet(')[0])
rng=np.random.default_rng(7305)
def unit(v):return v/max(.0001,np.linalg.norm(v))
def tube(path,radii,sides=9):
 path=np.array(path);parts=[]
 for t,(p,r) in enumerate(zip(path,radii)):
  a=unit(path[min(len(path)-1,t+1)]-path[max(0,t-1)])
  h=unit(np.cross(a,[1.,0.,0.] if abs(a[0])<.83 else [0.,1.,0.]))
  k=np.cross(a,h)
  parts.append([p+r*(np.cos(y)*h+np.sin(y)*k) for y in np.arange(sides)*math.tau/sides])
 return np.reshape(parts,(-1,3)),strip(len(path),sides)
def smooth(x):
 x=np.clip(x,0,1);return x*x*(3.-2.*x)
for i,points in enumerate(json.loads((source/'FallenThermalPoses.json').read_text())):
 p={n:np.array(v) for n,v in points.items()};bones=[]
 hip,spine,chest,high,head=[p['C_'+n] for n in ['Hips','Spine','Chest','UpperChest','Head']]
 right=unit(p['R_UpperArm']-p['L_UpperArm']);up=unit(p['C_Neck']-hip)
 front=unit(np.cross(up,right));up=unit(np.cross(right,front))
 def bone(a,b,r):
  d=b-a
  if np.linalg.norm(d)<.02:return
  bones.append(tube([a+s*d for s in [0,.09,.22,.49,.76,.93,1]],[r*k for k in [.75,1.22,.74,.61,.73,1.12,.69]]))
 for s in 'LR':
  def limb(a,b,r):bone(p[s+'_'+a],p[s+'_'+b],r)
  for a,b,r in [('UpperArm','LowerArm',2.05),('LowerArm','Hand',1.38),('Hand','Middle1',1.8),('Middle1','Middle3',1.05),('UpperLeg','LowerLeg',3.15),('LowerLeg','Foot',2.58),('Foot','ToeBase',2.05)]:limb(a,b,r)
  bone(p[s+'_LowerArm']+right*1.7,p[s+'_Hand']+right*1.5,1.04)
  bone(p[s+'_LowerLeg']+right*2.4,p[s+'_Foot']+right*1.8,1.1)
  bone(high+up*2.,p[s+'_UpperArm'],1.75)
 for k in range(11):bone(hip+(high-hip)*k/11,hip+(high-hip)*(k+.90)/11,2.35)
 for k in range(8):
  t=k/7;z=spine+(high-spine)*(.19+.85*t);width=10.0+5.5*math.sin(.5+2.23*t)
  for sg in [-1,1]:
   angles=np.linspace(-.94,1.29,12);ribs=[z+right*sg*width*np.cos(a)+front*(9*np.sin(a)+1.8)-up*2.5*np.cos(a) for a in angles]
   bones.append(tube(ribs,[1.29*(1.-.40*v) for v in np.linspace(0,1,12)],8))
 for sg in [-1,1]:
  bones.append(tube([hip+right*sg*x+up*z+front*y for x,z,y in [(0,3,-3),(6,7,-4),(11,6,-2),(12,2,1),(8,-3,4),(3,-5,4),(0,-3,3)]],[2.4,3.1,3.5,3.3,2.4,1.9,1.6]))
 skull=head+up*7.;rows=13;cols=22;v=[];faces=[]
 for j in range(rows):
  lat=-1.46+2.9*j/(rows-1)
  for k in range(cols):
   a=math.tau*k/cols;v.append(skull+right*(8.3*np.cos(lat)*np.sin(a))+front*(9.0*np.cos(lat)*np.cos(a))+up*(9.1*np.sin(lat)))
   if j<rows-1 and not (np.cos(a)>.68 and .25<abs(np.sin(a))<.78 and -.58<lat<-.03):
    h=j*cols+k;n=j*cols+(k+1)%cols;faces.append((h,n,n+cols,h+cols))
 bones.append((np.array(v),faces))
 jaw=[skull+right*x+front*y+up*z for x,y,z in [(-6.5,0,-1),(-6.7,2,-6),(-4.6,7,-9),(0,8,-9),(4.6,7,-9),(6.7,2,-6),(6.5,0,-1)]]
 bones.append(tube(jaw,[1.6,1.65,1.4,1.6,1.4,1.65,1.6]))
 pooled=np.concatenate([v for v,_ in bones])
 for layer in ('Bone','Ash'):
  pieces=bones if layer=='Bone' else []
  if layer=='Ash':
   for j in range(260):
    z=pooled[rng.integers(len(pooled))]+rng.normal(0,2.1,3);r=rng.uniform(.5,1.9);arr=z+r*np.array([[-1,0,0],[.4,-1,0],[.84,.4,-.23],[.08,.19,1.5]])
    pieces.append((arr,[(0,2,1),(0,1,3),(1,2,3),(2,0,3)]))
  frames=[[] for _ in range(33)];faces=[];offset=0
  for vertices,face in pieces:
   center=np.mean(vertices,axis=0);off=rng.uniform(4.0,9.0) if layer=='Bone' else rng.uniform(0,7)
   direction=rng.normal(size=3)*np.array([.74,.66,.47])+[.52,.68,1.45]
   velocity=direction*rng.uniform(48,112);angular=unit(rng.normal(size=3))*rng.uniform(1.7,5.8)
   faces.extend(tuple(offset+x for x in row) for row in face);offset+=len(vertices)
   for f,arr in enumerate(frames):
    sec=max(0,f-off)/24;delta=velocity*sec+np.array([0,0,-75])*sec*sec
    if layer=='Bone':
     t=max(.0001,1.-smooth((f-off-2.)/13.));q=vertices-center;a=np.linalg.norm(angular)*sec;ax=unit(angular)
     v=center+delta+t*(q*np.cos(a)+np.cross(ax,q)*np.sin(a)+np.outer(q@ax,ax)*(1.-np.cos(a)))
    else:v=center+delta+(vertices-center)*max(.0001,np.sin(np.pi*np.clip((f-off+.1)/25.,.0001,1))**.68)
    arr.append(v)
  abc('GC_LockNine_Fallen'+layer+str(i),[np.concatenate(fr) for fr in frames],faces)
print('FALLEN THERMAL READY')
