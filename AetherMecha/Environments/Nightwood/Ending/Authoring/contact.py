import sys,json,struct,gzip,math,statistics
import pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from geography import *
ref=json.load(open(NW/'Source/cast_motion.json'))['target']
with gzip.open(ROOT/'Source/coast.motion.gz','rb') as f:
 h=json.loads(f.read(struct.unpack('<I',f.read(4))[0]));rows={s:f.read(h['frames']*28) for s in h['bones']}
def mul(q,r):
 x,y,z,w=q;X,Y,Z,W=r
 return (w*X+x*W+y*Z-z*Y,w*Y+y*W+z*X-x*Z,w*Z+z*W+x*Y-y*X,w*W-x*X-y*Y-z*Z)
def vv(q,v):
 x,y,z,w=q;i,j,k=v
 a,b,c=2*(y*k-z*j),2*(z*i-x*k),2*(x*j-y*i)
 return (i+w*a+y*c-z*b,j+w*b+z*a-x*c,k+w*c+x*b-y*a)
soles={}
for k,rest_solids in json.loads((ROOT/'Source/bare_soles.json').read_text()).items():
 basis=ref[k][2];inverse=[-x for x in basis[3:6]]+[basis[6]]
 soles[k]=[vv(inverse,[v-c for v,c in zip(p,basis[:3])]) for p in rest_solids]
def boots(i):
 w={}
 def fk(b):
  if b in w:return w[b]
  p,local,world=ref[b];ro=struct.unpack_from('<7f',rows[b],i*28) if b in rows else local
  if p not in ref:ret=world[:3],world[3:]
  else:
   t,q=fk(p);d=vv(q,ro[:3]);ret=([v+100*f for v,f in zip(t,d)],mul(q,ro[3:]))
  w[b]=ret;return ret
 lower=[]
 for k in soles:
  t,q=fk(k);pts=[[v+d for v,d in zip(vv(q,r),t)] for r in soles[k]]
  low=min(p[2] for p in pts)
  # Derive the sole centre and long axis in posed object space from the reference heel/toe.
  q0=ref[k][2][3:];t0=ref[k][2][:3]
  back=[];front=[]
  for j,r in enumerate(soles[k]):
   yr=vv(q0,r)[1]+t0[1]
   if yr>7:front.append(pts[j])
   elif yr<-1:back.append(pts[j])
  toe=[statistics.mean(a[j] for a in front) for j in (0,1)]
  heel=[statistics.mean(a[j] for a in back) for j in (0,1)]
  lower.append(((toe[0]+heel[0])*.5,(toe[1]+heel[1])*.5,math.degrees(math.atan2(heel[0]-toe[0],toe[1]-heel[1])),low))
 return lower
if __name__=='__main__':
 tracks=[]
 for f in range(0,N,3):
  if FLOAT<=f<CLIFF:continue
  x,y,z,heading,*_=body(f);ca=cos(radians(heading));sa=sin(radians(heading))
  feet=[]
  for cx,cy,angle,low in boots(round(f*30/24)):
   px=x+ca*cx-sa*cy;py=y+sa*cx+ca*cy
   surface=cliff_z(px,py) if CLIFF<=f<RETURN else ground(px,py)
   feet.append([round(px,3),round(py,3),round(surface+.48,3),round(heading+angle,3),round(z+low-surface,3)])
  tracks.append([f,feet])
 (ROOT/'Source/strand_contacts.json').write_text(json.dumps(tracks,separators=(',',':')))
