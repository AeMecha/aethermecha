"""Kiln Gate construction meshes. Dimensions are metres in the opening's world axes."""
from pathlib import Path
root=Path(__file__).resolve().parents[1]
common=(root.parent/'DreamsTunnel/Authoring/tunnel.py').read_text()
exec(common[:common.index('def arch(')])
out=root/'Source'
def deck(x,y,z,w,d):
 box((x,y,z-.24),(w,d,.48),'Iron')
def handrail(a,b,lighting=False):
 va,vb=V(a),V(b);dz=V((0,0,1));n=max(1,round((vb-va).length/2.4))
 for f in (.56,1.08):tube(va+dz*f,vb+dz*f,.052,'Brass' if lighting else 'Iron',6)
 for j in range(n+1):
  v=va.lerp(vb,j/n);tube(v,v+dz*1.08,.052,'Iron',6)
def span(a,b,width,roof=False):
 a,b=V(a),V(b);direction=b-a;across=V((-direction.y,direction.x,0)).normalized()*width*.5
 up=V((0,0,1));n=max(1,round(direction.length/3.))
 corners=[a-across,b-across,b+across,a+across];g.face(corners,'Iron')
 for s in [-1,1]:
  v=a+across*s;end=b+across*s
  handrail(v,end,True);tube(v-up*.52,end-up*.52,.16,'Oxide',6)
  if roof:
   tube(v+up*3.55,end+up*3.55,.16,'Iron',6)
   for i in range(n):
    f=v.lerp(end,i/n);h=v.lerp(end,(i+1)/n)
    tube(f,h+up*3.42,.105,'Oxide',5);tube(f,f+up*3.50,.10,'Iron',5)
 if roof:
  g.face([p+up*3.61 for p in corners],'Oxide')
  for j in range(n+1):
   p=a.lerp(b,j/n);tube(p-across+up*3.45,p+across+up*3.45,.09,'Brass',6)
def stair(x,y,z,width,steps,rise,run,sign):
 for j in range(steps):
  box((x,y+sign*run*(j+.5),z+rise*(j+.5)),(width,run+.012,rise),'Concrete')
 for xx in [x-width*.5,x+width*.5]:
  handrail((xx,y,z),(xx,y+sign*steps*run,z+steps*rise))
  tube((xx,y,z-.30),(xx,y+sign*steps*run,z+steps*rise-.30),.15,'Iron',5)
def pane(x,y,z,w,h,mat='RoomGlass'):
 # Deep sills stand proud of the glazing and cast their own shadow.
 box((x,y,z),(w+.28,.48,h+.29),'Iron')
 box((x,y-.255,z),(w,.08,h),mat)
 box((x,y-.34,z-h/2-.10),(w+.46,.74,.21),'Concrete')
 box((x,y-.31,z+.02),(.085,.15,h),'Iron')
def rim(z,r,mat):
 tube((0,0,z),(0,0,z+.17),r,mat,40)
# Terraced apartments. Cores have different roof heights and attached galleries.
g=Batch()
for col,(x,y,w,d,h) in enumerate([(-5.9,1.3,6.4,9.5,34),(.45,-.2,6.,10.5,43),(5.6,2.1,4.8,8.9,25)]):
 box((x,y,h*.5),(w,d,h),'TenementBrick')
 for level in range(2,int(h//3)):
  z=level*3.;face=y-d*.5
  for j in (-1,1):pane(x+j*w*.233,face-.06,z+.9,w*.305,1.31,'RoomGlass' if (col+level+j)%4 else 'SleepGlass')
  if (level+col)%3!=1:
   deck(x,face-.73,z,w*.87,1.42);handrail((x-w*.427,face-1.37,z),(x+w*.427,face-1.37,z))
   for xx in [-.38,.38]:tube((x+xx*w,face,z-.87),(x+xx*w,face-1.35,z-.21),.071,'Oxide',5)
 for j in (-1,1):
  box((x+j*(w/2-.23),y,h+.24),(.46,d,.55),'Concrete')
 box((x,y+d*.13,h+.95),(w*.43,d*.41,1.9),'Oxide')
 for z in [h*.41,h*.68]:box((x+w*.5,y,z),(.34,d*1.03,.29),'Concrete')
tube((-5.5,1,34.1),(-5.5,1,38),1.72,'Oxide',16)
for z in [34.6,37.5]:tube((-5.5,1,z),(-5.5,1,z+.14),1.80,'Brass',20)
g.save('SM_KG_TerracedHomes')
# Night market with fabric shutters, uneven canopies and a walkable upper gallery.
g=Batch()
for k,(x,w,d,h) in enumerate([(-6,4.9,7.8,9),(-.35,6.2,9.,15.5),(5.2,4.55,6.8,11.5)]):
 box((x,.5,h/2),(w,d,h),'TenementBrick')
 for z in [1.5,5.,8.3]:
  if z>h-1:continue
  pane(x,.42-d/2,z,w*.79,2.06,'ShopGlass')
  for xx in [-.32,.26]:box((x+w*xx,.02-d/2,z),(.14,.22,2.18),'Oxide')
 box((x,-d*.5-.50,3.1),(w+1.1,2.35,.30),'Oxide')
 for j in range(6):box((x+(j-2.5)*w/6,-d*.5-1.54,2.95),(w/6-.06,.16,.26),'Brass' if j%2==0 else 'Oxide')
 box((x,1.0,h+.55),(w*.60,d*.48,1.1),'Iron')
span((-8,-4.6,3.8),(8,-4.6,3.8),2.1)
g.save('SM_KG_MarketArcade')
# Kiln Gate's nearby platform is connected to both the concourse below and the outer line.
g=Batch()
deck(27,51.9,-44.66,9.,5.65);span((22.6,52.,-44.67),(28.,52.,-44.67),3.15)
for flight in range(4):
 high=-44.66-flight*3.6;sgn=1 if flight%2 else -1
 x=26.65 if flight%2==0 else 29.5;y=44.3 if sgn==-1 else 51.5
 stair(x,y,high-3.6,2.65,20,.18,.36,-sgn)
 ly=y
 deck(28.1,ly,high-3.6,6.1,2.05)
for x in [24.95,31.15]:
 for y in [43.4,52.6]:tube((x,y,-107),(x,y,-42.5),.28,'Iron',8)
 for z in [-88,-76,-65,-58,-51]:tube((x,43.4,z),(x,52.6,z+6.6),.18,'Oxide',5)
deck(28.2,51.3,-59.06,9.5,7.05)
span((30.5,51.,-59.06),(58.8,48.0,-59.06),3.65,True)
deck(59.6,47.7,-59.06,5.,5.9);deck(59.6,47.7,-72.02,5.,5.9)
span((38.4,48.4,-72.02),(58.4,47.7,-72.02),2.75,True)
deck(61.7,47.7,-72.02,3.3,24.)
span((60.3,47.7,-72.02),(62.9,47.7,-72.02),2.7)
for z in [-44.75,-51.94,-59.06,-72.02,-89.]:
 deck(35.8,48.4,z,6.3,5.1)
 for xx in [33.9,37.7]:box((xx,45.85,z+1.15),(.18,.29,2.4),'Brass')
 box((35.8,45.94,z+2.42),(3.82,.24,.19),'Ice')
for x in [33.25,38.35]:
 for y in [46.15,50.65]:tube((x,y,-149),(x,y,-29.2),.34,'Oxide',8)
 for z in range(-145,-32,5):tube((x,46.15,z),(x,50.65,z+4.8),.125,'Iron',6)
for z in [-72.02,-59.06,-44.75]:span((30.8,50.9,z),(34.2,49.5,z),2.)
box((35.8,48.4,-29.4),(6.7,5.9,1.35),'Iron');tube((34.,48.4,-28.2),(37.7,48.4,-28.2),.81,'Brass',14)
for x in [34.55,37.05]:tube((x,48.36,-89.),(x,48.36,-28.1),.058,'Cable',6)
for x in [-21,-6,12,21]:
 box((x,49.73,-42.6),(.18,.28,4.0),'Iron')
 tube((x,49.73,-40.6),(x,51.2,-40.35),.13,'Oxide',6)
for a,b in [(-23,-18),(-15,-8),(7,15)]:handrail((a,49.7,-44.50),(b,49.7,-44.50))
for y in [45.7,50.8]:
 for x in [57.7,61.5]:tube((x,y,-146),(x,y,-58.9),.29,'Iron',6)
# Enclosed lower transfer gallery and upper access landing with visible door frames.
for x in [24.0,30.5,58.3]:
 box((x,50.2,-57.56),(.35,.4,2.95),'Iron');box((x,50.2,-55.97),(2.12,.47,.20),'Iron')
g.save('SM_KG_Interchange')
g=Batch()
box((0,0,1.52),(3.8,3.5,3.0),'Enamel')
for s in [-1,1]:
 for j in range(2):pane((j-.5)*1.48,s*1.81,1.69,1.27,1.39,'LiftGlass')
tube((-2.0,0,3.16),(2.,0,3.16),.15,'Brass',8);g.save('SM_KG_ServiceCar')
# Exposed pump crown: asymmetric stacks, sloped return pipes and hanging exchanger coils.
g=Batch()
for j,(x,y,z,r) in enumerate([(-2.5,.8,-9.2,1.42),(.65,1.55,-13.7,1.18),(3.15,-.4,-16.4,.91)]):
 tube((x,y,-27.),(x,y,z),r,'Oxide',20,r*.86);tube((x,y,z-.55),(x,y,z+.08),r*1.09,'Brass',24)
 tube((x,y,z+.08),(x,y,z+.23),r*.8,'Iron',24)
 for zz in range(-23,int(z),3):tube((x,y,zz),(x,y,zz+.19),r+.055,'Iron',16)
for j in range(10):
 a=(j+.5)*pi/5;ux,uy=cos(a),sin(a)
 cable([(7.9*ux,7.9*uy,-38.4),(7.9*ux,7.9*uy,-34.),(5.08*ux,5.08*uy,-29.),(4.1*ux,4.1*uy,-23.1)],.28 if j%3 else .44,'Brass' if j%3==0 else 'Iron',9)
rim(-28.83,6.55,'Brass')
for j in range(12):
 a=j*2*pi/12; b=a+.39
 tube((6.55*cos(a),6.55*sin(a),-28.6),(6.55*cos(b),6.55*sin(b),-28.6),.085,'FurnaceTrim',7)
g.save('SM_KG_BellowsCrown')
# High paired lift towers joined by a machinery room over an open central slot.
g=Batch()
for side in [-1,1]:
 x=side*6.55
 box((x,0,24),(6.6,11.4,48),'TenementBrick');box((x,0,56),(5.25,9.7,16),'Iron')
 for z in range(4,61,5):
  pane(x,-5.76 if z<48 else -4.84,z,3.28,.91,'LiftGlass')
  box((x+side*3.02,0,z),(.38,11.7,.63),'Oxide')
 for yy in [-4.4,4.4]:tube((x-2.4,yy,62),(x+2.3,yy,67.1),.34,'Brass',6)
box((0,0,65.5),(19.6,11.9,5.2),'Mills')
for y in [-5.6,5.6]:tube((-8,y,68.3),(8,y,68.3),.24,'Iron',6)
span((-6.5,0,42.),(6.5,0,42.),2.85,True)
g.save('SM_KG_LanternGate')
# Auxiliary plant physically keyed into the existing west buttress at (-111,139).
g=Batch();box((0,0,-3),(24,10,6),'Concrete')
for x in [-7,0,7]:
 tube((x,-2,0),(x,-2,7),2.48,'Oxide',18)
 for z in [1.,6.]:tube((x,-2,z),(x,-2,z+.30),2.64,'Brass',20)
 cable([(x,-2,7),(x,-2,11),(x,6,13),(x,16,13)],.74,'Iron',12)
 for j in range(4):box((x,-4.39,2.2+j*.78),(3.4,.19,.22),'FurnaceTrim')
for x in [-10,-5,0,5,10]:tube((x,4,-12),(x,-5,-2.7),.46,'Oxide',7)
g.save('SM_KG_RockPumps')


# Passenger car with a real vestibule opening on the Kiln Gate platform side.
g=Batch()
for n in range(3):
 x=(n-1)*11.
 box((x,0,.65),(10.43,2.89,.50),'Iron')
 box((x,0,.93),(10.27,2.75,.10),'Concrete')
 box((x,0,2.79),(10.50,2.99,.29),'Iron')
 box((x,1.42,1.82),(10.46,.13,1.88),'Enamel')
 for side in [-1,1]:
  box((x+side*3.01,-1.42,1.82),(4.40,.14,1.88),'Enamel')
  box((x+side*5.13,0,1.82),(.16,2.83,1.87),'Enamel')
  pane(x+side*2.15,.78,1.82,2.25,.81,'RoomGlass')
  box((x+side*2.74,.73,1.28),(3.1,.86,.26),'Oxide')
 for j in range(8):
  dx=(j-3.5)*1.17
  for side in [-1,1]:
   if side<0 and abs(dx)<1.2:continue
   box((x+dx,side*1.51,2.08),(.98,.065,.76),'CarGlass')
 for dx in [-3.35,3.35]:
  for yy in [-1.05,1.05]:tube((x+dx,yy-.13,.4),(x+dx,yy+.13,.4),.40,'Iron',12)
 for xx in [-3.5,0,3.5]:box((x+xx,0,3.01),(1.8,1.57,.28),'Oxide')
 box((x,-1.51,2.67),(1.86,.10,.12),'LiftGlass')
 for side in [-1,1]:
  box((x+side*3.07,-1.524,1.26),(4.2,.05,.057),'Ice')
  box((x+side*5.23,0,2.09),(.07,2.23,.67),'CarGlass')
  for yy in [-1.14,1.14]:tube((x+side*5.18,yy,1.13),(x+side*5.30,yy,1.13),.117,'Amber',10)
 if n<2:box((x+5.45,0,1.66),(.80,2.38,1.68),'Cable')
g.save('SM_KG_PlatformLocal')
g=Batch()
for x in [-11,0,11]:
 box((x,0,1.80),(.83,.15,1.82),'Enamel')
 box((x,-.089,2.08),(.55,.05,.68),'CarGlass')
 box((x,-.10,1.10),(.73,.07,.09),'Brass')
g.save('SM_KG_TrainDoors')
# Load-bearing lower floors for the market mezzanines.
g=Batch()
for x in [-7.4,0,7.4]:
 for y in [-3.4,3.4]:box((x,y,.50),(.72,.87,1.),'Concrete')
for j in range(6):
 z=(j+.5)/6.
 box((0,0,z),(16.5,8.4,.013),'Iron')
 # A dark service core breaks the view through every other floor.
 box((-3.9,0,z-.033),(5.6,5.32,.066),'TenementBrick')
g.save('SM_KG_Underbuild')

