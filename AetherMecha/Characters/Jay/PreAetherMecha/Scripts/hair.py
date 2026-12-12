"""Preserve Jay's original weighted nape and side layers, adding a fully covered swept fringe."""
import random
from collections import defaultdict
rng=random.Random(502)
head='J_Bip_C_Head'
positions=np.array([list(hair.matrix_world@v.co) for v in hair.data.vertices])
_,ix=np.unique(positions.round(5),axis=0,return_inverse=True)
par=list(range(max(ix)+1))
def leader(i):
 while i!=par[i]:par[i]=par[par[i]];i=par[i]
 return i
for edge in hair.data.edges:
 i,j=edge.vertices;par[leader(ix[i])]=leader(ix[j])
islands=defaultdict(list)
for i,j in enumerate(ix):islands[leader(j)].append(i)
cut=set()
for ids in islands.values():
 q=positions[ids];mean=q.mean(0);lo=q[:,2].min();hi=q[:,2].max()
 if (mean[1]<-.060 and lo<1.677) or hi>1.79:
  cut.update(ids);continue
 jitter=rng.uniform(-.008,.007)
 for i in ids:
  p=Vector(positions[i]);v=hair.data.vertices[i]
  t=float(smooth((1.68-p.z)/.14))
  p.x*=.973;p.y*=.963
  p.x+=jitter*t;p.z+=1.15*jitter*t
  p.z-=.008*smooth((p.z-1.705)/.077)
  v.co=hair.matrix_world.inverted()@p
bm=bmesh.new();bm.from_mesh(hair.data);bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm,geom=[bm.verts[i] for i in cut],context='VERTS');bm.to_mesh(hair.data);bm.free()
bones=[b for b in arm.data.bones if b.name.startswith('Hair') and not b.name.endswith('_end')]
def dome(az,t,raised=0):
 # A continuous scalp profile under all loose sections prevents gaps during blinks and turns.
 return Vector(((.116+raised)*sin(t)*sin(az),.003-(.126+raised)*sin(t)*cos(az),1.643+(.133+raised)*cos(t)))
def hairline(az):
 aa=math.atan2(sin(az),cos(az))
 return float(np.interp(aa,[-pi,-1.64,-1.22,-.80,-.42,-.10,.24,.62,1.,1.44,1.7,pi],
                         [2.47,2.16,1.91,1.74,1.67,1.66,1.69,1.72,1.89,2.12,2.23,2.47]))
A=np.linspace(-pi,pi,100,endpoint=False)
cap=[[dome(aa,.009+(hairline(aa)-.009)*v,-.0027-.018*(1-cos(aa))*.5) for aa in A] for v in np.linspace(0,1,28)]
move(a.surface('Covered crown | hair base',cap,'Lock',head,True,(3,1),flip=True),hair_group)
def lock(n,start,end,t0,t1,w,lift,flutter):
 rows=[]
 for v in np.linspace(0,1,32):
  # The main drop happens above the eyebrow. The diagonal turn continues through the tip.
  t=t0+(t1-t0)*v+.10*sin(pi*v)
  az=start+(end-start)*(.50*v+.50*v*v)+flutter*sin(pi*v)
  width=w*(.16+.91*sin(pi*min(.999,v*.94+.04))**.64)*(1-v**3.7)+.00012
  tang=math.sin(t);rad=max(.035,.119*tang)
  row=[]
  for u in np.linspace(-1,1,9):
   tilt=(end-start)*.38
   aa=az+u*width/rad; theta=t-u*width/.139*tilt
   ridge=.0032*(1-u*u)*sin(min(1,v*6)*pi/2)
   relief=lift*(sin(min(1,v*5.3)*pi/2))+.003*sin(pi*v)+ridge
   row.append(dome(aa,theta,relief))
  rows.append(row)
 mid=rows[-6][4];bone=min(bones,key=lambda b:((arm.matrix_world@b.head_local)-mid).length)
 startp=rows[0][4];l=max(.025,(rows[-1][4]-startp).length)
 def bind(p):
  weight=.31*min(1.,(p-startp).length/l)**2
  return {head:1-weight,bone.name:weight}
 move(a.surface(n,rows,'Lock',bind,flip=True),hair_group)
for j in range(25):
 f=j/24;end=-1.52+3.25*f+rng.uniform(-.035,.035)
 start=end-.46-.26*sin(f*pi)+rng.uniform(-.05,.05)
 t1=hairline(end)+.061+.035*sin(j*2.45)+(.049 if j%6==2 else 0)
 lock('Fringe | downward left sweep %02d'%j,start,end,.34+.33*(1-f)+.077*sin(j*1.7),t1,.013+rng.uniform(0,.006),
      .0009+.0017*(j%3),-.085+.03*sin(j*.6))
for j in range(21):
 f=j/20;end=-1.72+3.49*f+.044*cos(j)
 lock('Crown | crossing layer %02d'%j,end-.68,end,.18+.22*(1-f)+.048*sin(j),1.14+.22*sin(j*1.85)+.13*f,
      .012+rng.uniform(0,.004),.006+.001*cos(j),-.055)

# Nape layers break the back silhouette into feathered, staggered points.
for j in range(30):
 f=j/29;end=1.45+f*(2*pi-2.90)
 delta=.12+.18*sin(end)+.15*sin(1.73*j)
 lock('Occipital layer %02d'%j,end-delta,end,.36+.21*(j%3)+.11*sin(j),
      2.36+.16*cos(2.2*j)+.18*sin(f*pi),.011+.004*rng.random(),
      -.0032+.002*cos(j),.07*sin(2.6*j))
