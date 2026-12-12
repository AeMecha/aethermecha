"""Build reusable Reflux blocks in metres using the tunnel's FBX convention and material slots."""
from pathlib import Path
root=Path(__file__).resolve().parents[1]
common=(root.parent/'DreamsTunnel/Authoring/tunnel.py').read_text()
exec(common[:common.index('def arch(')])
out=root/'Source'; rng=random.Random(30422)
from math import sqrt
def rim(x,y,z,w,d,h,mat):box((x,y,z),(w,d,h),mat)
def truss(x1,x2,y,z,h,d):
 for yy in [y-d/2,y+d/2]:
  for zz in [z,z+h]:box(((x1+x2)/2,yy,zz),(x2-x1,.20,.24),'Iron')
  n=round((x2-x1)/5)
  for i in range(n):
   a=x1+(x2-x1)*i/n;b=x1+(x2-x1)*(i+1)/n
   tube((a,yy,z+(i%2)*h),(b,yy,z+((i+1)%2)*h),.125,'Oxide',4)
def tower(kind):
 global g
 g=Batch();w=[13,17,10,14,11,19,13,12,16][kind];d=rng.uniform(9,16)
 heights=[(0,8,1.18),(8,37,1),(37,48,.84),(48,53,.68)] if kind%3!=1 else [(0,6,1.22),(6,39,1.),(39,45,.96),(45,60,.55)]
 for j,(b,z,s) in enumerate(heights):
  ox=(j>=2)*(kind%3-1)*1.15;oy=(j>=2)*(kind%2-.5)*1.6
  mat=['Ward','Mills','Arcade'][kind%3]
  if kind==8 and j>0:
   tube((ox,oy,b),(ox,oy,z),w*s*.55,mat,10)
   tube((ox,oy,z-.4),(ox,oy,z+.12),w*s*.57,'Iron',10)
  else:
   rim(ox,oy,(z+b)/2,w*s,d*s,z-b,mat)
   for zz in [b+.19,z-.2]:rim(ox,oy,zz,w*s+.32,d*s+.34,.44,'Iron')
   for side in [-1,1]:
    for xx in [-.44,-.18,.17,.44] if kind%2 else [-.44,.44]:
     box((ox+xx*w*s,oy+side*(d*s/2+.075),(z+b)/2),(.25,.24,z-b),'Oxide' if kind%2 else 'Iron')
  if j in [1,2] and kind not in [5,8]:
   for zz in range(int(b+4),int(z),6+kind%4):
    rim(ox,oy,zz,w*s+.61,d*s+.6,.19,'Iron')
 top=heights[-1][1]
 if kind%3==0:
  tube((1,0,top),(1,0,top+4),w*.21,'Oxide',16);tube((1,0,top+4),(1,0,top+5),w*.23,'Iron',16,.22)
  for z in [top+.38,top+2.7]:tube((1,0,z),(1,0,z+.12),w*.223,'Brass',16)
 else:
  for i in range(3):
   rim(-w*.18+i*w*.15,0,top+.68,.9,d*.48,1.25,'Iron')
   for j in range(6):rim(-w*.18+i*w*.15,(j-2.5)*.58,top+1.34,.86,.13,.1,'Brass')
 if kind in [0,3,4,6]:
  for x in [-1.8,1.8]:tube((x,0,top),(x,0,top+8+kind),.14,'Iron',6);tube((x,0,top+8+kind),(x,0,top+8.29+kind),.19,'Signal',8)
 # External service risers and pipe clamps on a party wall.
 for j in range(3):
  x=w*.5+.33+j*.50;y=d*.18
  tube((x,y,1),(x,y,39+j),.17+j*.045,'Oxide',7)
  for z in range(3,39,7):tube((x,y,z),(x,y,z+.22),.23+j*.045,'Iron',7)
 if kind in [1,3,5,7]:
  faceY=-d/2-.38
  box((-w*.15,faceY,29),(w*.46,.6,2.65),'Iron')
  for i in range(7):
   x=-w*.15-w*.18+i*w*.057
   box((x,faceY-.32,29),(.15,.08,1.4 if i%3 else .75),'Amber' if kind%3 else 'Ice')
   if i%2:box((x+.17,faceY-.32,29.55),(.42,.08,.12),'Amber' if kind%3 else 'Ice')
 g.save('SM_DistrictBlock%02d'%kind)
for k in range(9):tower(k)
# Both lines use the same repeatable trestle; the cross route rotates it in the level.
g=Batch();box((0,0,-.55),(20,4.7,.9),'Iron');truss(-10,10,0,-2.17,1.52,3.9)
for y in [-.84,.84]:box((0,y,.075),(20,.14,.17),'Brass')
for i in range(13):box((-9.6+i*1.56,0,-.01),(.28,3,.22),'Oxide')
for y in [-2.25,2.25]:box((0,y,-.32),(20,.09,.11),'Amber')
g.save('SM_ElevatedWay')
g=Batch()
for n in range(3):
 x=(n-1)*11.
 box((x,0,.6),(10.1,2.7,.54),'Iron');box((x,0,1.68),(10.45,2.95,1.9),'Enamel')
 box((x,0,2.65),(10.22,2.67,.34),'Iron')
 for yy in [-1,1]:
  for j in range(8):
   xx=x+(j-3.5)*1.16
   box((xx,yy*1.49,2.02),(.98,.06,.72),'CarGlass')
   box((xx+.24,yy*1.525,1.93),(.095,.026,.49),'Iron')
  box((x,yy*1.505,1.14),(10.21,.034,.08),'Ice')
 for xx in [x-3.35,x+3.35]:
  for yy in [-1.05,1.05]:tube((xx,yy-.13,.4),(xx,yy+.13,.4),.4,'Iron',12)
 for j in range(3):box((x-3.6+j*3.5,0,2.92),(1.7,1.6,.29),'Oxide')
 if n<2:box((x+5.46,0,1.59),(.72,2.28,1.7),'Cable')
 for side in [-1,1]:
  box((x+side*5.24,0,2.05),(.085,2.33,.66),'CarGlass')
  for yy in [-1.14,1.14]:tube((x+side*5.2,yy,1.06),(x+side*5.34,yy,1.06),.12,'Amber',10)
g.save('SM_ThreeCarLocal')
g=Batch();box((0,0,-.2),(48,5.4,.6),'Concrete')
for xx in range(-23,24,6):
 box((xx,1.7,1.75),(.24,.32,3.9),'Iron')
 tube((xx,1.7,2.8),(xx,-1.5,3.75),.105,'Oxide',5)
 box((xx,1.65,4.07),(5.98,5.8,.31),'Oxide')
 box((xx,0,3.81),(3.86,.26,.13),'Amber')
 if xx%3:box((xx,1.35,.53),(2.55,.57,.19),'Brass');box((xx,1.54,.26),(1,.40,.43),'Iron')
for i in range(80):box((-23.7+i*.6,-2.34,.123),(.34,.24,.035),'Brass')
box((0,-2.65,-.19),(48,.12,.13),'Ice')
for x in [-14,14]:
 box((x,.4,3.13),(4.1,.29,.71),'Cable')
g.save('SM_Platform')
g=Batch();truss(-14,14,0,-.3,.97,2.7);box((0,0,-.18),(28,2.86,.32),'Iron')
for y in [-1.43,1.43]:box((0,y,1.09),(28,.078,.10),'Amber')
g.save('SM_Skywalk')
# Human-scale commuters with coats, boots, heads and individual arm silhouettes.
for k in range(4):
 g=Batch();h=[1.77,1.62,1.82,1.70][k];step=.18 if k%2 else .08
 for side in [-1,1]:
  knee=(side*.13,side*step*.53,.49)
  tube((side*.105,0,.92),knee,.115,'Coat',7,.085);tube(knee,(side*.14,side*step,.1),.08,'Coat',7,.063)
  box((side*.14,side*step+.06,.08),(.16,.29,.16),'Cable')
  tube((side*.185,0,h-.31),(side*.245,-side*.1,h-.58),.077,'Coat',7,.062)
  tube((side*.245,-side*.1,h-.58),(side*.23,-side*.12+.04,h-.77),.061,'Coat',7,.048)
 tube((0,0,.87),(0,0,h-.32),.206,'Coat',9,.243);tube((0,0,h-.31),(0,0,h-.21),.074,'Brass',8)
 tube((0,0,h-.23),(0,.018,h-.04),.118,'Coat',9,.105);tube((0,.018,h-.04),(0,.012,h),.109,'Coat',9,.065)
 g.save('SM_Commuter%d'%k)
# Rock cave assembled as a continuous faceted inner shell, with enormous buttresses.
g=Batch(); grid={}
for j in range(20):
 for i in range(27):
  x=(i-13)*27.;y=(j-6)*31.;z=55+36*sin(x*.009+.5)*cos(y*.011)+9*sin(y*.049+x*.018)+rng.uniform(-4,4)
  grid[i,j]=(x+rng.uniform(-4,4),y+rng.uniform(-4,4),z)
  if i and j:
   a,b,c,d=[grid[k] for k in [(i-1,j-1),(i,j-1),(i,j),(i-1,j)]]
   g.face([a,c,b],'Stone');g.face([a,d,c],'Stone')
for side in [-1,1]:
 for j in range(25):
  x=side*rng.uniform(237,317);y=-170+j*24
  w=rng.uniform(14,33);tube((x,y,-155),(x+rng.uniform(-16,16),y+4,78),w,'Stone',8,w*1.4)
for j in range(27):
 x=-340+j*27;y=rng.uniform(350,428);tube((x,y,-154),(x+8,y+7,70),rng.uniform(17,30),'Stone',9,28)
for x,y,r in [(-111,139,13),(133,192,15),(-62,255,11),(55,319,16),(-177,57,13),(188,57,14)]:
 tube((x,y,-151),(x+3,y,21),r,'Stone',9,r*.57);tube((x+3,y,21),(x-1,y+3,74),r*.57,'Stone',9,r*1.56)
g.save('SM_CavernVault')

