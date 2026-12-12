"""Blue transfer hall, inhabited aqueduct, district utility mast and far cliff settlement."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'Authoring'))
from gate_paths import highline,gallery
src=(root.parent/'DreamsTunnel/Authoring/tunnel.py').read_text()
exec(src[:src.index('def arch(')])
out=root/'Source'
def rail(a,b,h,mat='Iron'):
    a,b=V(a),V(b);up=V((0,0,1));cable([a+h*up,b+h*up],.071,mat)
    for i in range(int((b-a).length/2.6)+1):
        p=a.lerp(b,i/max(1,int((b-a).length/2.6)));tube(p,p+h*up,.063,'Oxide',6)
def room(x,y,z,w,d,h,lit,front=-1):
    box((x,y,z+h/2),(w,d,h),'TenementBrick')
    box((x,y,z+h+.10),(w+.5,d+.45,.28),'Iron')
    yf=y+front*(d*.5+.04)
    for k in range(max(1,int(w/2.6))):
        xx=x-w/2+1.4+2.5*k
        box((xx,yf,z+1.65),(1.13,.10,1.26),lit if rng.random()<.55 else 'SleepGlass')
        if rng.random()<.4:box((xx,yf+front*.07,z+1.65),(.055,.06,1.36),'Iron')
    box((x+w*.31,yf,z+1.04),(1.02,.17,2.08),'Oxide')
    box((x+w*.31,yf+front*.10,z+2.18),(1.08,.11,.13),'LiftGlass')
# The centre of the roof stays open to the train. Two blue eaves slope up
# to asymmetric crown trusses; the near eave stops short of the upper landing.
g=Batch()
for x in range(-28,29,7):
    profile=[(x,50,-44.65),(x,50,-39.4),(x,52.15,-37.65),(x,56.1,-35.9),(x,59.7,-37.0),(x,62,-39.3),(x,62,-47.5)]
    cable(profile,.285,'Iron',10);cable([(a+.11,b-.22,c+.12) for a,b,c in profile[1:-1]],.145,'Cobalt',10)
    for y0 in (50,62):
        box((x,y0,-43.4),(.94,.83,.27),'Brass');box((x,y0,-42.1),(.34,.45,2.22),'Cobalt')
    for y0,z0,dy,dz in [(50,-39.4,2.15,1.75),(59.7,-37,2.3,-2.3)]:
        if x<28:
            g.face([(x,y0,z0),(x+7,y0,z0),(x+7,y0+dy,z0+dz),(x,y0+dy,z0+dz)],'BlueSteel')
            tube((x,y0-.14,z0),(x+6.85,y0-.14,z0),.135,'Cobalt',8)
for y,z in [(50,-39.5),(56.1,-35.85),(62,-39.4)]:
    tube((-28.4,y,z),(28.4,y,z),.28,'BlueSteel',10)
    tube((-28.4,y-.26,z-.06),(28.4,y-.26,z-.06),.09,'Cobalt',8)
for x in [-22,-8,9,22]:
    box((x,51.15,-40.63),(4.9,1.0,.31),'BlueSteel')
    box((x,51.12,-40.81),(4.37,.50,.10),'IceLamp')
for x in [-27,27]:
    # Street-level entry stair, rising towards the elevated hall.
    for i in range(22):
        yy=40+.43*i;zz=-48.8+.193*i
        box((x,yy,zz-.11),(3.8,.47,.22),'Concrete')
        if i%3==0:box((x,yy-.2,zz+.012),(3.66,.045,.04),'IceLamp')
    for off in [-2.04,2.04]:
        tube((x+off,39.8,-47.81),(x+off,49.5,-43.49),.12,'Cobalt')
    box((x,39.9,-49.18),(5.3,3.45,.47),'Iron')
g.save('SM_BG_BlueHall')
g=Batch()
# A continuous market bridge with open truss bays and roof dwellings.
for x in [-84,-52,-20,12,44]:
    for y in [151,160]:
        box((x,y,-77),(3.3,3.4,82),'Iron')
        box((x,y,-43.2),(5,5,1.5),'Brass')
for z in [-40,-31.8,-22.8]:
    box((-20,155,z),(132,13.6,.86),'Oxide')
    box((-20,148.13,z-.12),(132,.38,.72),'Iron')
    rail((-86,148.1,z+.44),(46,148.1,z+.44),1.15)
    for j,x in enumerate(range(-81,45,9)):
        if z==-22.8 and j%5==1:continue
        room(x,155.8,z+.44,7.7+rng.uniform(-.7,.6),6.9,3.5+rng.random()*1.1,'ShopGlass' if z==-40 else 'RoomGlass')
        if z==-22.8 and j%4 in (0,3):room(x+.6,156,z+4.9,6.1,6.25,3.5,'RoomGlass')
for j,x in enumerate(range(-84,44,8)):
    tube((x,147.7,-39.8 if j%2==0 else -32),(x+8,147.7,-32 if j%2==0 else -39.8),.32,'Oxide')
    box((x+1.,147.8,-32.3),(2.8,.25,.16),'RoomGlass')
    box((x,148,-28.4),(.47,.71,6.4),'Iron')
for x in [-75,-41,-1,35]:
    for i in range(15):box((x+i*.41,150,-31.22+i*.21),(1.1,2.6,.22),'Concrete')
for z in [-31.65,-32.05]:
    tube((-86,146,z),(46,146,z),.20,'Iron')
g.save('SM_BG_ExchangeSpan')
g=Batch()
# The outer express fits through this utility portal with over 6m clearance.
for x in [56.3,73.7]:
    box((x,118,-53),(4.3,7.5,131),'Iron')
    for i in range(12):box((x,118,-110+i*10),(5.2,8.3,.83),'Oxide')
    for y in [114,122]:tube((x,y,-123),(x,y,12),.73,'Brass',12)
for z in [-61,-40,-14,8]:
    box((65,118,z),(22,9,1.75),'Oxide');rail((54,113.4,z+.89),(76,113.4,z+.89),1.2)
    if z>-60:tube((57,118,z-20),(72.4,118,z-2),.91,'Iron',8)
for x,y,z in [(79,119,-61),(82,119,-40),(51,120,-40),(49,118,-61)]:
    room(x,y,z,9.2,7.2,4.4,'RoomGlass')
# Shared steam headers from the Bellows to the mast. Expansion loops and
# exchanger fins make this read as plant rather than another transit line.
for j in range(3):
    y=111.5+j*1.15;z=-48+j*.44
    cable([(-36,y,-34),(-30,y,-34),(-27,y,z),(-14,y,z),(-12,y,z+2),(-8,y,z+2),(-6,y,z),(23,y,z),(26,y,z+2),(30,y,z+2),(32,y,z),(57,y,z),(57,115,z)],.49 if j==0 else .35,'Brass' if j==1 else 'Oxide',12)
for x in [-25,-3,20,49]:
    box((x,112.5,-71.5),(1.35,2.3,47),'Iron');box((x,112.5,-49.3),(2.3,6,.60),'Oxide')
for x in [-28,-24]:
    for i in range(13):box((x,108,-40+i*.39),(3.1,3.96,.16),'Brass')
g.save('SM_BG_UtilitySpine')
g=Batch()
for level in range(5):
    y=338+level*17;z=-79+level*18
    for bay in range(11):
        x=-127+bay*22;step=4.4*sin(bay*.86+level*.32)
        # Limestone ledges project from the cavern wall at different depths.
        # Broken faces and light from the walk above distinguish one level from the next.
        lip=y+step-1.7;pts=[]
        for k in range(5):
            xx=x-11.22+k*5.6
            jag=1.25*cos(xx*.16+level)+1.8*sin(xx*.063-level*.8)
            pts.append(((xx,lip+jag,z-.53),(xx+.7,lip+jag+1.2,-3.3+z-.7*sin(xx)),(xx-.8,lip+jag+5.1,z-8.7+.95*cos(xx*.12)),(xx,lip+jag+14.7,z-11.9)))
        for a,b in zip(pts,pts[1:]):
            for ix in range(3):g.face([a[ix],a[ix+1],b[ix+1],b[ix]],'CliffMasonry')
            g.face([a[0],b[0],(b[0][0],458,z-.3),(a[0][0],458,z-.3)],'CliffMasonry')
        box((x,y+step-.95,z-.38),(22.2,2.75,.52),'Oxide')
        rail((x-11,y+step-2.25,z-.1),(x+11,y+step-2.25,z-.1),1.15)
        for j in range(2):
            xx=x-5.5+11*j;zz=z-.16;yy=y+step+4.9+rng.uniform(-.8,1.2)
            h=rng.choice([3.8,4.1,4.6]);room(xx,yy,zz,8.3,7.1,h,'RoomGlass')
            if rng.random()<.67:room(xx+.41,yy+.34,zz+h+.14,6.9,6.3,3.7,'RoomGlass')
        box((x+7.8,y+step-1.68,z-.54),(5.4,.25,.16),'LiftGlass')
        # Individual shop hoods, boiler houses and hoists interrupt the housing rhythm.
        variant=(bay*7+level*3)%9
        if variant in (1,4,6):
            xx=x-5;yy=y+step+.9
            for dx in [-2.8,2.8]:tube((xx+dx,yy,z),(xx+dx,yy,z+3.15),.12,'Brass',8)
            g.face([(xx-3.1,yy-1.9,z+2.62),(xx+3.1,yy-1.9,z+2.62),(xx+3.1,yy+.7,z+3.25),(xx-3.1,yy+.7,z+3.25)],'Oxide')
            box((xx,yy-1.9,z+2.63),(5.9,.15,.17),'FurnaceTrim')
        if variant in (0,5,7):
            xx=x+6.1;yy=y+step+9.3;h=9.3+variant*.86
            tube((xx,yy,z),(xx,yy,z+h),2.36,'TenementBrick',13,2.11)
            for zz in [4.3,h-.6]:tube((xx,yy,z+zz),(xx,yy,z+zz+.27),2.37,'Brass',13)
            for j in range(6):
                ang=pi+j*pi/5
                box((xx+2.19*cos(ang),yy+2.19*sin(ang),z+h-1.65),(.62,.61,.84),'RoomGlass')
            tube((xx,yy,z+h),(xx,yy,z+h+1.75),2.23,'Oxide',13,.52)
        if variant==2:
            for side in [-1,1]:tube((x+side*1.15,lip,z),(x+side*.50,lip,z+9.1),.22,'Oxide',8)
            tube((x,lip,z+9.),(x+6,lip-1.,z+10.9),.22,'Iron',8)
            tube((x+5.8,lip-.96,z+10.8),(x+5.8,lip-.96,z+3.8),.057,'Brass',6)
        for k in range(2):
            xx=x-7.+k*12.;box((xx,lip+.4,z+.68),(.22,.25,1.32),'Iron')
            box((xx,lip+.4,z+1.34),(.42,.35,.18),'IceLamp' if level%3==1 else 'RoomGlass')

for x in [-87,5,80]:
    for dx in [-1.95,1.95]:
        tube((x+dx,333,-80),(x+dx,333,1.2),.43,'Iron',10)
        tube((x+dx,332.55,-80),(x+dx,332.55,1.2),.086,'LiftGlass',8)
    for i in range(5):
        z=-79+i*18;box((x,334+i*8.4,z-.56),(6.65,5.+i*16.8,.72),'Iron')
g.save('SM_BG_CliffWard')
g=Batch()
prev=None
for i in range(113):
    y=165.+i*2.;x,y,z=highline(y)
    if prev:
        a=V(prev);b=V((x,y,z));right=V((b.y-a.y,a.x-b.x,0)).normalized()
        for offset,r,mat in [(-1,.135,'Iron'),(1,.135,'Iron'),(-2.4,.27,'Oxide'),(2.4,.27,'Oxide')]:
            tube(a+right*offset,b+right*offset,r,mat)
        tube(a-right*2.45,a+right*2.45,.17,'Iron')
        if i%12==0:
            tube((x,y,-138),(x,y,z-.42),1.05,'Oxide')
            box((x,y,z-.51),(6.,2.,.58),'Iron')
    prev=(x,y,z)
g.save('SM_BG_WallBranch')
g=Batch()
box((0,0,1.29),(7.82,2.31,2.12),'BlueSteel')
box((0,0,2.45),(7.91,2.41,.28),'Iron')
for side in [-1,1]:
    for j in range(6):box((-3.15+j*1.23,side*1.18,1.73),(.94,.09,.71),'QuietCar')
box((3.94,0,1.66),(.12,1.91,.72),'IceLamp')
g.save('SM_BG_WallCar')
g=Batch();box((0,0,.47),(3.92,1.68,.78),'Oxide');room(0,0,.85,2.8,1.5,1.66,'LiftGlass')
box((1.98,0,.62),(.12,1.26,.27),'IceLamp');g.save('SM_BG_Inspection')
g=Batch();box((0,0,1.55),(3.33,2.91,3.04),'Iron')
box((0,-1.49,1.76),(2.72,.12,1.18),'LiftGlass');box((0,-1.5,2.86),(3.23,.13,.2),'Amber');g.save('SM_BG_CliffLift')
