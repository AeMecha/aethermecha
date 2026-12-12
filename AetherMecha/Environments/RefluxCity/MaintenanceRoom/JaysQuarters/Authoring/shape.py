import numpy as np,math,collections,json,gzip
from math import sin,cos,pi
from pathlib import Path
vec=lambda x:np.asarray(x,dtype=float)
def unit(x):
 l=np.linalg.norm(x)
 return vec(x)/max(1e-10,l)
def plain(a):return np.round(a,4).tolist()
class Mesh:
 def __init__(self,key,title,origin,section,collision=True):
  self.key=key;self.title=title;self.o=vec(origin);self.section=section;self.collision=collision;self.mats={}
 def face(self,mat,p,n,uv=None,vn=None):
  p=vec(p);n=unit(n)
  if uv is None:
   axis=int(np.argmax(abs(n)));uv=np.delete(p,axis,axis=1)/({'Twill':28,'Ash':28,'Olive':28,'Sheet':28,'Quilt':28,'Tape':28,'Wood':70,'Concrete':150}.get(mat,65))
  b=self.mats.setdefault(mat,[[],[],[],[]]);i=len(b[0])
  b[0].extend(plain(p-self.o));b[1].extend(plain(vn) if vn is not None else [plain(n)]*len(p));b[2].extend(plain(uv))
  for j in range(1,len(p)-1):
   if np.dot(np.cross(p[j]-p[0],p[j+1]-p[0]),n)>0:b[3].append([i,i+j+1,i+j])
   else:b[3].append([i,i+j,i+j+1])
 def box(self,mat,c,size,bevel=0):
  c,s=vec(c),vec(size)*.5;bevel=min(min(s)*.66,bevel);t=s-bevel
  if bevel<.035:
   for i in range(3):
    j,k=(i+1)%3,(i+2)%3
    for h in (-1,1):
     p=[c+np.roll(vec((h*s[i],a*s[j],b*s[k])),i) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
     self.face(mat,p,np.eye(3)[i]*h)
   return
  for i in range(3):
   j,k=(i+1)%3,(i+2)%3
   for h in [-1,1]:
    n=np.eye(3)[i]*h
    self.face(mat,[c+np.roll(vec((h*s[i],a*t[j],b*t[k])),i) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]],n)
    for q in [-1,1]:
     na=n+np.eye(3)[j]*q
     self.face(mat,[c+np.roll(vec(v),i) for v in [(h*s[i],q*t[j],-t[k]),(h*t[i],q*s[j],-t[k]),(h*t[i],q*s[j],t[k]),(h*s[i],q*t[j],t[k])]],na)
  for x in [-1,1]:
   for y in [-1,1]:
    for z in [-1,1]:
     n=vec([x,y,z]);pt=t*n
     self.face(mat,[c+pt+np.eye(3)[i]*bevel*n[i] for i in range(3)],n)
 def tube(self,mat,points,r=1,n=10,end=True):
  pts=vec(points);r=np.broadcast_to(np.array(r,float),(len(pts),));a=unit(pts[1]-pts[0]);k=np.eye(3)[np.argmin(abs(a))];v=unit(np.cross(a,k));rings=[];ns=[]
  for i,p in enumerate(pts):
   a=unit(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]);v=unit(v-np.dot(v,a)*a);w=unit(np.cross(a,v));rr=[v*cos(t*2*pi/n)+w*sin(t*2*pi/n) for t in range(n)];ns.append(rr);rings.append([p+s*r[i] for s in rr])
  for i in range(len(pts)-1):
   for j in range(n):
    h=(j+1)%n;nn=[ns[i][j],ns[i][h],ns[i+1][h],ns[i+1][j]]
    self.face(mat,[rings[i][j],rings[i][h],rings[i+1][h],rings[i+1][j]],np.mean(nn,0),vn=nn)
  if end:
   self.face(mat,rings[0],pts[0]-pts[1]);self.face(mat,rings[-1],pts[-1]-pts[-2])
 def revolve(self,mat,c,profile,n=32):
  # ordered rings go from bottom to top on outside, then back down inside
  x,y= c
  for (rx,ry,z),(rx2,ry2,z2) in zip(profile,profile[1:]):
   for i in range(n):
    a=i*2*pi/n;b=(i+1)*2*pi/n;m=(a+b)*.5;norm=vec(((z2-z)*cos(m),(z2-z)*sin(m),-((rx2-rx)*cos(m)**2+(ry2-ry)*sin(m)**2)))
    self.face(mat,[(x+rx*cos(a),y+ry*sin(a),z),(x+rx*cos(b),y+ry*sin(b),z),(x+rx2*cos(b),y+ry2*sin(b),z2),(x+rx2*cos(a),y+ry2*sin(a),z2)],norm)
 def oval(self,mat,c,r,power=.65,n=28,k=12,angle=0):
  sg=lambda t:math.copysign(abs(t)**power,t)
  ca,sa=cos(angle),sin(angle);c=vec(c)
  def point(a,b):
   local=vec([r[0]*sg(cos(b))*sg(cos(a)),r[1]*sg(cos(b))*sg(sin(a)),r[2]*sg(sin(b))]);return c+vec([ca*local[0]-sa*local[1],sa*local[0]+ca*local[1],local[2]])
  for i in range(n):
   for j in range(k):
    a,b=i*2*pi/n,(i+1)*2*pi/n;lo,hi=-pi/2+j*pi/k,-pi/2+(j+1)*pi/k
    pts=[point(a,lo),point(b,lo),point(b,hi),point(a,hi)]
    if j==0:pts.pop(1)
    if j==k-1:pts.pop(2)
    norm=unit(np.cross(pts[1]-pts[0],pts[-1]-pts[0]))
    if np.dot(np.mean(pts,0)-c,norm)<0:norm=-norm
    self.face(mat,pts,norm)
 def card(self,mat,c,right,up,w,h,tile):
  c,r,t=vec(c),unit(right)*w/2,unit(up)*h/2
  # camera right and up in UE: up x right points to viewer
  n=np.cross(t,r);ix,iy=tile%4,tile//4
  uv=[((ix+s)/4,(iy+b)/4) for s,b in [(.006,.008),(.994,.008),(.994,.992),(.006,.992)]]
  self.face(mat,[c-r+t,c+r+t,c+r-t,c-r-t],n,uv)
 def save(self,root):
  fn=root/(self.key+'.json.gz')
  with gzip.open(fn,'wt',compresslevel=3) as f:json.dump(self.mats,f,separators=(',',':'))
  return dict(name=self.key,title=self.title,origin=plain(self.o),section=self.section,collision=self.collision)
