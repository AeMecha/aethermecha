"""Tools, dog-eared work orders, dismantled boards, and Al's sprung mascot."""
from math import sqrt
def oval(n,p,dim,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=pt(p));o=bpy.context.object
 for v in o.data.vertices:v.co=Vector(tuple(v.co[i]*dim[i]*.005 for i in range(3)))
 for f in o.data.polygons:f.use_smooth=True
 return mat(o,n,m)
def rotate(x,y,a):return(x*cos(a)-y*sin(a),x*sin(a)+y*cos(a))
def art(n,x,y,z,w,h,angle,material):
 pts=[]
 for px,py in [(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]:
  xx,yy=rotate(px,py,angle);pts.append((x+xx,y+yy,z))
 return panel(n,pts,material)
# Start at the worktop surface. Separate skewed signatures expose dog-eared edges
# and leave the original breakfast tray unobstructed.
paper_tops={}
for i,(x,y,w,h,az,sigs) in enumerate([(8,99,23,15,-.12,12),(29,87,20,15,.28,9),(67,-46,22,16,.19,11),(121,53,20,15,-.21,7),(88,87,18,13,.48,5),(-33,98,15,10,.23,4),(109,-40,20,14,-.15,3)]):
 z=75.31
 for j in range(sigs):
  a=az+rng.uniform(-.067,.067);ox=x+rng.uniform(-.45,.45);oy=y+rng.uniform(-.45,.45)
  thickness=rng.uniform(.20,.48)
  cube('Loose bundle', (ox,oy,z+thickness/2),(w,h,thickness),'Ivory' if j%3 else 'Manila',.08,a);z+=thickness
  cube('Page edge',(ox+.10,oy-.10,z+.035),(w-.07,h+.06,.065),'Paper',.02,a);z+=.074
  if j%4==2:art('Job docket',ox,oy,z+.015,w*.99,h*.99,a,'Workslip')
 art('Top sheet',ox,oy,z+.024,w*.99,h*.99,a,['CircuitNote','ShiftNote','StoresNote'][i%3]);paper_tops[(x,y)]=z+.035
for i,(x,y,a) in enumerate([(-9,57,.11),(20,70,-.09),(73,60,.23)]):
 art('Loose requisition',x,y,75.83,17,10,a,['ShiftNote','CircuitNote','StoresNote'][i])
# Salvaged circuit boards with etched copper paths, through pins, ICs and aging capacitors.
def board(x,y,z,angle,w,h):
 def point(i,j,k):
  a,b=rotate(i,j,angle);return (x+a,y+b,z+k)
 cube('Solder mask',point(0,0,.17),(w,h,.34),'Board',.22,angle)
 for i in range(8):
  a=-w*.39+(i%4)*w*.18;b=-h*.36+(i//4)*h*.35
  pins=4 if i%3 else 6;icw=1.3 if i%3 else 2.3
  cube('Controller',point(a,b,.52),(icw,2.5,.47),'IC',.09,angle)
  for side in (-1,1):
   for pin in range(pins):cube('Solder foot',point(a+side*(icw/2+.19),b+(pin-(pins-1)/2)*.34,.38),(.44,.13,.15),'Solder',.03,angle)
  offs=.68 if i%2 else -.55
  wire('Copper trace',[point(a,b+1.24,.37),point(a,b+1.65,.37),point(a+offs,b+2.1,.37),point(a+offs,b+2.6,.37)],.044,'Copper')
 for j in range(9):cube('Edge finger',point(-w*.42+j*.45,h*.5-.42,.365),(.29,.74,.06),'Copper',.02,angle)
 for j in range(4):cone('Electrolytic',point(w*.35,-h*.31+j*1.35,1.05),.45,.45,1.65,'Steel' if j%2 else 'IC')
for args in [(-15,87,75.30,.16,11,7),(56,49,75.32,-.3,13,9),(107,76,75.31,.29,13,10),(119,-6,75.31,.32,9,7)]:board(*args)
# Anti-static work mat and individually pinned loose chips.
cube('ESD mat',(84,51,75.4),(27,22,.18),'Mat',.55,-.1)
for i in range(12):
 x=74+(i%4)*5.4+rng.uniform(-.5,.5);y=44+(i//4)*5.15+rng.uniform(-.7,.7);az=rng.uniform(-.29,.29)
 cube('Loose IC',(x,y,76.11),(2,3.5,.7),'IC',.1,az)
 for sign in (-1,1):
  for k in range(5):
   dx,dy=rotate(sign*1.23,(k-2)*.55,az);cube('Chip pin',(x+dx,y+dy,75.76),(.65,.16,.18),'Solder',.03,az)
for i,(x,y,az,material) in enumerate([(37,63,.25,'Ochre'),(24,58,.39,'RedGrip'),(91,-51,-.94,'Mat'),(67,72,2.4,'RedGrip'),(113,90,-.49,'Ochre')]):
 def at(s,d,z):
  xx,yy=rotate(s,d,az);return(x+xx,y+yy,z)
 rod('Driver shaft',at(-8,0,76.31),at(1.2,0,76.31),.32,'Steel')
 rod('Bevel tip',at(-8.8,0,76.31),at(-8,0,76.31),.19,'BlackSteel')
 rod('Insulated driver grip',at(1,0,76.65),at(7,0,76.65),1.22,material)
 for j in (.8,2,5.9,7.):rod('Grip collar',at(j,0,76.65),at(j+.36,0,76.65),1.25,'IC')
for x,y in [(93,90),(113,-50)]:
 for sign in (-1,1):
  wire('Pliers handle',[(x+sign*4.1,y-8,76.10),(x+sign*3.4,y-5,76.10),(x+sign*.5,y,76.10)],.86,'RedGrip')
  wire('Pliers jaw',[(x+sign*.5,y,76.27),(x-sign*1.25,y+2.9,76.27),(x-sign*.3,y+5.3,76.27)],.56,'Steel')
 cone('Rivet',(x,y,76.72),.67,.67,.28,'Solder')
for i in range(14):
 x=105+(i%6)*2.5;y=36+(i//6)*2.2
 cone('Bit socket',(x,y,76.26),.69,.62,1.92,'Steel')
for i in range(3):
 x,y=52+i*2.7,95-i
 wire('Allen key',[(x,y,75.72),(x+1,y+3+i,75.72),(x-3.4,y+4+i,75.72)],.24,'Solder')
# A grounded porcelain pig and compression spring. The head pivots on the top
# coil and carries the same marker throughout its tiny wobble.
exec(compile((Path(__file__).parent/'bench_overflow.py').read_text(),'bench_overflow.py','exec'))
export('SM_Al_BenchClutter')
# The ceramic mascot is its own placeable assembly. Its origin is kept
# at the centre of its base, on the worktop.
x,y=0.,0.
cone('Worn mascot base',(x,y,.65),4.,4.,1.3,'BlackSteel')
for side in (-1,1):
 for d in (-1,1):oval('Hoof',(x+side*1.68,y+d*1.38,1.80),(2.5,2.6,2.25),'Hoof')
oval('Pig body',(x,y,3.95),(7.2,6.15,5.04),'Pig')
wire('Curly tail',[(x+3.0+.77*sin(j*.27),y-1.35+.58*cos(j*.27),4.1+j*.08) for j in range(22)],.24,'Pig')
wire('Bobble spring',[(x+1.08*cos(j*.30),y+1.08*sin(j*.30),5.65+j*.041) for j in range(53)],.205,'Steel')
export('SM_Al_PigBase')
# A separate pivot at the neck lets Sequencer move the head and highlighter together.
oval('Ceramic head',(0,0,2.55),(7.6,6.7,6.25),'Pig')
oval('Pink snout',(-1.83,2.58,2.10),(3.70,2.01,2.25),'PinkNose')
for j in (-1,1):
 oval('Nostril',(-2.09+j*.75,3.42,2.15),(.48,.29,.56),'Hoof')
 oval('Glass bead eye',(-.82+j*2.23,2.57,3.69),(.71,.75,.75),'IC')
 oval('Glint',(-.94+j*2.23,2.88,3.87),(.19,.15,.18),'Ivory')
 ear=cone('Ear',(j*2.57,-.45,5.24),1.49,.10,2.8,'Pig');ear.rotation_euler.y=j*.28
# Balanced vertically on its flat cap, in the middle of the pig's crown.
cone('Highlighter cap standing on crown',(0,.03,6.78),.82,.82,2.30,'Marker')
cone('Dark collar',(0,.03,8.06),.73,.73,.42,'IC')
cone('Fluorescent yellow barrel',(0,.03,12.19),.71,.77,7.89,'Marker')
cone('End plug',(0,.03,16.29),.74,.69,.34,'IC')
rod('Cap pocket clip',(.66,.18,7.45),(.79,.18,9.83),.14,'IC')
export('SM_Al_PigHead')
