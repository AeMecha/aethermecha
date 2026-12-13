"""The upper condenser hall and roof leases, in metres. Front faces south towards the line."""
from pathlib import Path

base = Path(__file__).resolve().parents[1]
library = (base.parents[1] / 'DreamsTunnel/Authoring/tunnel.py').read_text()
exec(library[:library.index('def arch(')])
out = base / 'Source'
g = Batch()

def chamfer(c, dims, material, edge=.10):
    x,y,z=c
    a,b,h=(d/2 for d in dims)
    e=min(a,b,h,edge)
    outline=[(-a+e,-b),(a-e,-b),(a,-b+e),(a,b-e),(a-e,b),(-a+e,b),(-a,b-e),(-a,-b+e)]
    rings=[]
    for dz,inset in [(-h,e),(-h+e,0),(h-e,0),(h,e)]:
        rings.append([(x+i*(a-inset)/a,y+j*(b-inset)/b,z+dz) for i,j in outline])
    for lower,upper in zip(rings,rings[1:]):
        for i in range(8):
            j=(i+1)%8
            g.face([lower[i],lower[j],upper[j],upper[i]],material)
    g.face(rings[0][::-1],material)
    g.face(rings[-1],material)

def rail(x0,x1,y,z):
    for zz in (.54,1.12):
        tube((x0,y,z+zz),(x1,y,z+zz),.045,'Edge',8)
    for i in range(max(2,round((x1-x0)/1.38))+1):
        xx=x0+(x1-x0)*i/max(2,round((x1-x0)/1.38))
        tube((xx,y,z),(xx,y,z+1.14),.052,'Paint',8)

def gallery(x,y,z,w):
    chamfer((x,y,z-.12),(w,1.8,.24),'Paint')
    rail(x-w/2,x+w/2,y-.83,z)
    for i in range(4):
        xx=x+w*(i/3-.49)
        tube((xx,y+.78,z-1.6),(xx,y-.77,z-.2),.12,'Oxide',8)

def drum(x,y,z,r,h):
    tube((x,y,z),(x,y,z+h),r,'Shell',52,r*.85)
    for v in (.03,.23,.57,.95,1):
        radius=r*(1-v*.15)
        tube((x,y,z+h*v-.10),(x,y,z+h*v+.10),radius+.12,'Oxide' if v<.6 else 'Edge',52)
    tube((x,y,z+h+.02),(x,y,z+h+.04),r*.73,'Dark',48)

# The works sit below the rail. A solid retaining wall carries six cracked, battered piers.
chamfer((0,3,-22),(36,19,46),'Stone',.34)
for x in (-17,-10,-3,4,11,17):
    chamfer((x,-7,-14.6),(1.1,4.6,31),'Concrete',.16)
chamfer((0,2.4,.1),(37,21,1.3),'Concrete',.26)
# Continuous deep clerestory, with its light source set well back behind an actual opening.
for x in (-13.4,-4.6,4.2,13.0):
    chamfer((x,3.3,4.6),(8.7,10.3,8.4),'Brick')
    box((x,-1.99,4.8),(7.8,.12,4.65),'GalleryGlass')
    for end in (-1,1):
        chamfer((x+end*4.16,-4.8,4.6),(.59,5.8,8.5),'Concrete',.11)
    chamfer((x,-4.8,2.26),(8.7,5.8,1.85),'Concrete')
    chamfer((x,-4.8,8.27),(8.7,5.8,1.1),'Concrete')
    for mullion in (-2.88,-1.44,0,1.44,2.88):
        box((x+mullion,-6.67,5.46),(.105,.37,4.8),'Edge')
    for ht in (3.9,6.4):
        box((x,-6.64,ht),(8.24,.32,.11),'Edge')
    gallery(x,-8.13,2.05,8.6)
    # Sawtooth monitor roofs and north-facing baffles survive above the new housing.
    # Folded zinc over the south slope. Each return has a raised glass monitor and a gutter.
    back=4.5+(1.2 if x<0 else -.4)
    peak=12.5+(1.6 if x<0 else 0)
    g.face([(x-4.25,-7.7,8.7),(x+4.25,-7.7,8.7),(x+4.25,back,peak),(x-4.25,back,peak)],'Roof')
    for j in range(8):
        xx=x-4.14+1.17*j
        tube((xx,-7.7,8.75),(xx,back,peak+.05),.047,'Oxide',6)
    for dx in (-2.25,1.54):
        chamfer((x+dx,.2,11.27),(2.9,3.3,1.42),'Roof',.09)
        box((x+dx,-1.49,11.38),(2.42,.11,.68),'Smoke')
        for off in (-.71,0,.71):box((x+dx+off,-1.57,11.4),(.065,.14,.72),'Edge')
        chamfer((x+dx,.2,12.06),(3.16,3.56,.17),'Oxide',.07)
    box((x,back,(8.5+peak)/2),(8.45,.15,peak-8.5),'Smoke')
    tube((x-4.4,-7.86,8.6),(x+4.4,-7.86,8.6),.14,'Oxide',12)
# Staggered, visibly inhabited prefabs on the older roof. A window sees a back wall and a lit jamb.
for i,(x,y,z,w) in enumerate([(-14,5.5,12.6,5.6),(-7.1,6.2,12.2,6.5),(-11.4,6.7,15.7,5.4),(12.2,6.6,12.1,6.9)]):
    chamfer((x,y+1.3,z+1.45),(w,3.2,2.9),'Brick')
    for s in (-1,1): chamfer((x+s*(w*.5-.30),y-1.05,z+1.38),(.6,1.7,2.76),'Paint')
    box((x,y-.45,z+1.6),(w-.8,.09,1.89),'Room' if i!=2 else 'Warm')
    box((x+.20,y-1.8,z+1.55),(.12,.14,1.92),'Paint')
    chamfer((x,y-.9,z+.41),(w,2.4,.77),'Paint')
    chamfer((x,y+.3,z+2.98),(w+.55,6.0,.32),'Oxide')
    gallery(x,y-2.4,z+.22,w)
# Paired exhaust drums: unequal silhouettes, access landings and lagged supply lines.
for x,y,r,h in [(-13,11.4,2.58,22),(-5.5,12.6,2.15,16)]:
    drum(x,y,8.0,r,h)
    cable([(x-r,y,22),(x-r-1,y-1,21),(x-r-1,y-1,7),(x-r-1,y-4,6),(x-r-1,-5,6)],.35,'Oxide',16)
for j,r in enumerate((.58,.34,.22)):
    z=-1.9-j*1.02
    tube((-17.8,-10.14,z),(17.8,-10.14,z),r,'Oxide',20)
    for x in range(-16,18,4):
        tube((x-.075,-10.14,z),(x+.075,-10.14,z),r+.12,'Edge',20)
    for x in (-17,-10,-3,4,11,17):
        box((x,-9.68,z-r-.13),(.25,1.23,.20),'Paint')
        tube((x,-9.29,z-r-.61),(x,-10.19,z-r-.22),.075,'Oxide',8)
def inlet(x,z):
    # The scroll tapers into the return plenum. The bore is completely open to the back wall.
    profile=[(-6.52,2.36),(-8.40,2.40),(-9.28,2.43),(-9.46,2.50),
             (-9.46,2.64),(-9.32,2.70),(-8.98,2.63),(-6.52,2.64)]
    for i in range(56):
        a=2*pi*i/56;b=2*pi*(i+1)/56
        for j,(y,r) in enumerate(profile):
            yy,rr=profile[(j+1)%len(profile)]
            pts=[(x+rrr*cos(ang),dep,z+rrr*sin(ang)) for dep,rrr,ang in [(y,r,a),(yy,rr,a),(yy,rr,b),(y,r,b)]]
            g.face(pts,'Edge' if j in (2,3,4) else 'Paint')
    for j in range(4):
        angle=pi*(.25+j*.5)
        dx,dz=cos(angle),sin(angle)
        xx=x+dx*2.63;zz=z+dz*2.63
        chamfer((xx,-7.50,zz),(.52,1.99,.46),'Oxide')
        tube((xx,-8.51,zz),(xx,-8.61,zz),.12,'Edge',6)
    for j in range(-5,6):
        dx=j*.41;dz=math.sqrt(2.46**2-dx**2)
        tube((x+dx,-9.48,z-dz),(x+dx,-9.48,z+dz),.032,'Paint',6)
    for j in (-1,1):
        tube((x-2.31,-9.51,z+j*.80),(x+2.31,-9.51,z+j*.80),.051,'Edge',8)
for x in (.5,7.5):inlet(x,-7.25)
# Maintenance stair from the valve gallery to the upper catwalk, with continuous stringers.
gallery(-10.4,-9.55,-.88,6.5)
for j in range(17):
    x=-7.30+j*.29;z=-.80+j*.176
    box((x,-9.44,z),(.32,1.27,.10),'Shell')
for y in (-10.04,-8.84):
    tube((-7.6,y,-1.04),(-2.60,y,1.92),.085,'Oxide')
    tube((-7.6,y,.22),(-2.60,y,3.18),.046,'Edge')
    for j in (0,4,8,12,16):
        x=-7.3+j*.29;z=-.80+j*.176
        tube((x,y,z),(x,y,z+1.01),.046,'Edge')
for z in (-9,-13,-17,-21):
    for j in range(6):
        y=-5.65+j*2.9
        chamfer((-18.12,y,z),(.29,2.85,3.90),'Concrete' if (j+int(z))%7 else 'Paint',.055)
for y in (1.9,2.35,2.8):
    cable([(-18.42,y,-17),(-18.42,y,-1.2),(-18.42,y-.5,-.5),(-18.42,-6.2,-.5)],.13,'Oxide',12)
for x in (-13.8,12.8):
    chamfer((x,-7.94,3.31),(1.17,.13,2.21),'Paint')
    box((x,-8.022,3.71),(.64,.04,.50),'Smoke')
    box((x+.36,-8.08,3.27),(.14,.08,.043),'Edge')
# Inspection plate and isolator cabinet fit the blind bay beside the fan drives.
chamfer((-6.5,-6.74,-6.7),(4.6,.46,2.35),'Paint')
for x in (-8.61,-4.39):
    for z in (-7.67,-5.72):tube((x,-6.98,z),(x,-7.07,z),.067,'Edge',8)
for x in (-11.8,6.2,15.5):
    for z in (1.79,7.88):
        box((x,-7.89,z),(.75,.38,.18),'Panel')
        box((x,-8.1,z),(.53,.07,.063),'Lamp')
for x in (-13.5,-4.5,4.4,13.3):
    # Replaceable glazed ceramic infill on the face of the gallery sill.
    for j in range(8):
        xx=x+(j-3.5)*.87
        chamfer((xx,-7.73,2.48),(.85,.095,.56),'Ceramic',.022)
# Compressor service end. Depth changes from brick behind the damper to its projecting access deck.
for y in (-5.2,-3.35):
    chamfer((-17.91,y,4.94),(.20,1.58,2.42),'Dark',.09)
    for j in range(9):
        box((-18.035,y,3.94+j*.25),(.23,1.42,.105),'Paint')
chamfer((-18.36,-4.34,3.36),(1.14,4.30,.18),'Shell',.06)
for y in (-6.38,-5.01,-3.64,-2.27):
    tube((-18.83,y,3.39),(-18.83,y,4.48),.046,'Paint')
for z in (3.97,4.48):
    tube((-18.83,-6.39,z),(-18.83,-2.24,z),.04,'Edge')
for y in (-6.1,-2.5):
    tube((-17.84,y,2.47),(-18.79,y,3.23),.10,'Oxide',8)
for y in (-5.15,-4.72):
    tube((-18.09,y,-.03),(-18.09,y,3.53),.045,'Paint',8)
for j in range(11):
    z=.17+j*.29
    tube((-18.10,-5.22,z),(-18.10,-4.65,z),.029,'Edge',8)
g.save('SM_UpperCondenser')
g=Batch()
tube((0,.08,0),(0,-.18,0),.43,'Oxide',28)
for j in range(9):
    angle=2*pi*j/9
    shape=[(.36,0),(.87,-.03),(2.24,.05),(2.18,.37),(1.63,.47),(.38,.24)]
    pts=[(r*cos(angle+t),-.06-.12*(r/2.3),r*sin(angle+t)) for r,t in shape]
    g.face(pts,'Edge');g.face(pts[::-1],'Edge')
g.save('SM_CondenserImpeller')

# The lower penstock arcade is built through, with relieved arches over the service level.
# Wedge-shaped voussoirs and a second recessed lining keep the openings readable in parallax.
g=Batch()
for bay in range(5):
    x=(bay-2)*8.6
    z=6.9
    for i in range(17):
        a=pi*i/17+.005
        b=pi*(i+1)/17-.005
        def archpoint(t,r,y):
            return (x+r*cos(t),y,z+r*1.22*sin(t))
        for y,depth,r0,r1,mat in [(-.45,1.2,3.26,4.25,'Concrete'),(.78,3.5,3.25,3.72,'Brick')]:
            pts=[archpoint(t,r,h) for h in [y,y+depth] for r,t in [(r0,a),(r0,b),(r1,b),(r1,a)]]
            for face in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
                g.face([pts[k] for k in face],mat)
    for side in (-1,1):
        chamfer((x+side*3.75,1.8,3.5),(1.0,4.9,7.0),'Concrete',.12)
        chamfer((x+side*3.75,1.9,6.85),(1.15,5.1,.35),'Stone',.085)
    chamfer((x,3.4,12.2),(8.6,7.6,1.45),'Stone',.16)
    chamfer((x,3,-9),(8.55,7,17.9),'Stone',.15)
    gallery(x,-.35,1.35,8.5)
    # The farther wall catches warm return from one lit service passage in three.
    chamfer((x,6.25,4.2),(8.5,.5,8.5),'Brick')
    if bay in (1,4):
        for dx in (-.99,0,.99):box((x+dx,5.9,5.3),(.64,.15,2.35),'Warm')
tube((-21.5,-1.05,-.2),(21.5,-1.05,-.2),.52,'Oxide',20)
for i in range(9):
    x=(i-4)*5
    tube((x-.09,-1.05,-.2),(x+.09,-1.05,-.2),.65,'Edge',18)
g.save('SM_PenstockArcade')

exec(compile((base/'Authoring/ward.py').read_text(),'ward.py','exec'))
