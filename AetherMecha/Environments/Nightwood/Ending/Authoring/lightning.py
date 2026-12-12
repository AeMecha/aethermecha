"""Three independent leader/return-stroke masks with taper, fine branching and halation."""
from geography import ROOT
import cv2,numpy as np
rng=np.random.default_rng(226)
W,H=1536,1024
out=[]
def drawstrike(channel):
 field=np.zeros((H,W),np.float32)
 def path(p0,p1,roughness):
  points=np.array([p0,p1],dtype=float)
  for j in range(8):
   a,b=points[:-1],points[1:];delta=b-a;norm=np.stack((-delta[:,1],delta[:,0]),1)
   mid=.5*(a+b)+norm*rng.normal(0,roughness/(1+.075*j),(len(a),1))
   target=np.empty((len(points)*2-1,2));target[::2]=points;target[1::2]=mid;points=target
  return points
 def ink(points,energy,width):
  for j,(a,b) in enumerate(zip(points[:-1],points[1:])):
   u=j/(len(points)-1);cv2.line(field,tuple(np.int32(a*16)),tuple(np.int32(b*16)),energy*(1-.37*u),max(1,round(width*(1-.48*u))),cv2.LINE_8,4)
 a=(W*(.41+.07*channel),H*(.10+.055*channel));b=(W*(.48+.09*channel),H*.975)
 primary=path(a,b,.196);branches=[]
 for i in range(19):
  idx=rng.integers(8,225);p=primary[idx];side=rng.choice([-1,1]);size=rng.uniform(45,272)*(1-idx/400);q=p+np.array([side*size,size*rng.uniform(.37,1.2)])
  branch=path(p,q,.236);branches.append(branch)
  for j in rng.integers(34,181,3):
   q=branch[j]+np.array([side*size*rng.uniform(.14,.36),size*rng.uniform(.05,.34)]);ink(path(branch[j],q,.24),rng.uniform(.12,.28),1)
  ink(branch,rng.uniform(.25,.65),1.7)
 ink(primary,1.,3.8)
 field=field*.83+cv2.GaussianBlur(field,(0,0),2.2)*.66+cv2.GaussianBlur(field,(0,0),9)*.7
 return np.uint8(255*np.clip(field,0,1))
from PIL import Image
Image.fromarray(np.stack([drawstrike(i) for i in range(3)],2)).save(ROOT/'Source/T_ForkLightning.png')
