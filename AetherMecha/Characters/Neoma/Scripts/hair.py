# Closed scalp cap, hairline, center part, combed side sections and loose spring-weighted lengths.
rng=random.Random(428)
# The source skull is asymmetric and fuller at the rear than an ideal ellipsoid.
# Project the scalp shell onto the real cranium, excluding projecting ears and nose.
skullverts=[]; skullpolys=[]
for o in [body,face]:
 off=len(skullverts)
 skullverts.extend([o.matrix_world@v.co for v in o.data.vertices])
 skullpolys.extend([tuple(i+off for i in p.vertices) for p in o.data.polygons if (o==body or p.material_index==7)])
skull=BVHTree.FromPolygons(skullverts,skullpolys)
from functools import lru_cache
@lru_cache(maxsize=20000)
def shell(a,t):
 center=Vector((0,.012,1.504))
 ray=Vector((.102*sin(t)*sin(a),-.113*sin(t)*cos(a),.132*cos(t)))
 length=ray.length; ray.normalize()
 hit=skull.ray_cast(center+ray*.24,-ray,.18)[0]
 if hit is not None: length=max(length,min((hit-center).length,.159))
 return center+ray*(length+.0018),ray
def crown(a,t,lift=0):
 # t is the polar distance from Neoma's crown.
 p,ray=shell(round(a,5),round(t,5)); return p+ray*lift
def edge(a):
 return 1.13+.61*(1-cos(a))+.15*abs(sin(a))**3+.042*math.exp(-(math.atan2(sin(a),cos(a))/.16)**2)
grid('Swept hairline | scalp cap',lambda u,v:crown((u-.5)*2*pi,edge((u-.5)*2*pi)*(1-v)+.001*v),100,22,'Hair',head,ch)
def hairbind(p):
 x,y,z=p
 key='Back' if abs(x)<.064 else ('Left' if x>0 else 'Right')
 q=clip((1.55-z)/.65)*3.95; i=int(q); t=q-i
 ns=[head]+['LH_Lock_'+key+'_'+str(i+1) for i in range(4)]
 tie=.11*clip((1.38-z)/.22)
 return {ns[i]:(1-t)*(1-tie),ns[i+1]:t*(1-tie),chest:tie}
def spline(values,t):
 v=list(map(Vector,values)); h=min(len(v)-1-1.e-6,max(0,t)*(len(v)-1)); k=int(h); w=h-k
 a,b,c,d=v[max(0,k-1)],v[k],v[k+1],v[min(len(v)-1,k+2)]
 return .5*((2*b)+(-a+c)*w+(2*a-5*b+4*c-d)*w*w+(-a+3*b-3*c+d)*w*w*w)
def sphere_point(vec,lift):
 n=vec.normalized()
 return crown(math.atan2(n.x,-n.y),math.acos(max(-1,min(1,n.z))),lift)
# Each long lock follows the back of the skull before it clears the nape; it can never
# start with a horizontal edge outside the scalp.
for j in range(65):
 layer=j//32; f=(j%32+.5)/32; a=1.62+f*(2*pi-3.24)+rng.uniform(-.03,.03)
 phase=rng.random()*2*pi; start=.57+.48*rng.random(); lower=1.78+.17*rng.random()
 drop=.77+.12*abs(f*2-1)+rng.uniform(-.065,.055)+.046*layer
 drift=rng.uniform(-.021,.021)
 def loose(u,v):
  width=(.0145+.004*sin(phase)**2)*(.73+.34*sin(pi*v)**.45)*(1-v**3.2)+.00018
  q=2*u-1
  if v<=.23:
   t=v/.23; theta=lerp(start,lower,t)
   aa=a+q*width/max(.042,.099*sin(theta))
   return crown(aa,theta,-.0008+.0015*t+.0022*(1-q*q)*t+.0009*layer*t)
  t=(v-.23)/.77
  p0=crown(a,lower,.001)
  x=p0.x+(sin(a)*(.025*t+.009*sin(pi*t))+drift*t+.013*sin(t*5.2+phase)*t)
  y=p0.y+(.035+.040*abs(sin(a)))*sin(min(1,t*2.9)*pi/2)+.022*t+.009*layer*t+.007*sin(6*t+phase)*t
  z=lerp(p0.z,drop,t)
  return (x+q*width*cos(a)+.002*(1-q*q)*sin(a),y+q*width*sin(a)-.002*(1-q*q)*cos(a),z)
 grid('Loose back layer %02d'%j,loose,6,40,'Champagne' if j%8 in (1,4) else 'Hair',hairbind,ch)
# The successive locks sweep from the forehead/part to one half-up fastening.
def sweep(side,f,v,u):
 theta=1.145-2.06*f; s=side
 pts=[(s*.008,-sin(theta),cos(theta)),(s*(.60-.21*f),-.76+.91*f,.37+.52*f),
      (s*(.98-.23*f),-.21+.82*f,.045+.65*f),(s*(.81-.13*f),.72,.10+.32*f),
      (s*(.08+.06*f),1,.04+.12*f)]
 d=spline(pts,v); crest=.0028*sin(pi*u)**.7
 return sphere_point(d,.00035+(.0024+.0015*sin(pi*v)+crest+.0008*sin(pi*f))*sin(min(1,v*7)*pi/2))
for side in [-1,1]:
 for j in range(13):
  def comb(u,v):
   f=np.clip((j+u*1.15-.075)/13,0,1)
   return sweep(side,f,v,u)
  grid('Combed half-up %d %02d'%(side,j),comb,7,39,'Champagne' if j%6 in [1,4] else 'Hair',head,ch)
 for j in range(3):
  def temple(u,v):
   aa=side*(.78+.54*v+.055*j); t=1.10+.61*v
   p=crown(aa,t,-.001+.004*v)
   p.z-=(.145+.036*j)*v**1.85; p.x+=side*.022*v*v
   p.y-=.024*v*v
   p.x+=(2*u-1)*.0062*(1-v**1.55); p.y-=.0021*sin(pi*u)*(1-v)
   return p
  def temple_bind(p):
   t=.65*clip((1.45-p[2])/.20)
   return {head:1-t,('LH_Lock_FrontL_2' if side>0 else 'LH_Lock_FrontR_2'):t}
  grid('Temple taper %d %d'%(side,j),temple,5,21,'Champagne' if j==1 else 'Hair',temple_bind,ch)
tie=crown(pi,1.48,.010)
# Free fall from the tie. The central fall sits on the mantle rather than penetrating it.
for j in range(16):
 f=(j+.5)/16; phase=rng.random()*pi*2; endz=.885+.080*abs(2*f-1)+rng.uniform(-.041,.036)
 def tail(u,v):
  q=(2*u-1); w=(.005+.008*sin(pi*v)**.65)*(1-v**3)+.00018
  spread=(2*f-1)*(.011+.063*sin(min(1,v*3.1)*pi/2))
  return (tie.x+spread+q*w+.010*sin(v*5.8+phase)*v,
          tie.y+.007+.065*sin(min(1,v*3.1)*pi/2)+.006*sin(v*6+phase)*v+.0019*(1-q*q),
          lerp(tie.z-.005,endz,v))
 grid('Half ponytail %02d'%j,tail,5,34,'Champagne' if j%4==2 else 'Hair',hairbind,ch)
for j in range(7):
 a0=j*2*pi/7
 coord=[tie+Vector((.016*cos(a0+3.8*t)*(1-.27*t),.009+.006*sin(pi*t),.012*sin(a0+3.8*t)-.008*t)) for t in np.linspace(0,1,24)]
 cord('Half-up twist %02d'%j,coord,.0045,'Champagne' if j%2 else 'Hair',head,ch)
cord('Fastening', [tie+Vector((.014*cos(a),.009+.005*sin(a),-.011)) for a in np.linspace(0,2*pi,32,endpoint=False)],.0014,'Clasp',head,ch,closed=True)
