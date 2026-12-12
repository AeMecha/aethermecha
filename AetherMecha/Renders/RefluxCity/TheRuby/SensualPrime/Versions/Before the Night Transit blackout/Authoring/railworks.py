"""Fabricate the riveted night stock and three foreground buildings in metre units."""
from pathlib import Path
base=Path(__file__).resolve().parents[1]
lib=(base.parent/'DreamsTunnel/Authoring/tunnel.py').read_text()
exec(lib[:lib.index('def arch(')])
out=base/'Source'
# Formed panels are rounded in the X/Z plane, with a bevel running round the lip.
def contour(x,z,w,h,r):
    pts=[]
    for sx,sz,a in [(1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)]:
        for j in range(7):
            t=math.radians(a+90*j/6)
            pts.append((x+sx*(w/2-r)+r*cos(t),z+sz*(h/2-r)+r*sin(t)))
    return pts
def surround(x,y,z,w,h,r,rim,depth,side,outer,inner):
    rings=[]
    for inset,dy in [(0,0),(.011,depth*.82),(.022,depth),(rim-.009,depth),(rim,depth*.58)]:
        rings.append([(px,y+side*dy,pz) for px,pz in contour(x,z,w-2*inset,h-2*inset,max(.006,r-inset))])
    for k,(a,b) in enumerate(zip(rings,rings[1:])):
        for i in range(len(a)):
            j=(i+1)%len(a);face=[a[i],a[j],b[j],b[i]];g.face(face if side<0 else face[::-1],inner if k==3 else outer)
def imprint(x,y,z,w,h,slot,side):
    pts=[(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)]
    uv=[(0,0),(1,0),(1,1),(0,1)]
    g.face(pts if side<0 else pts[::-1],slot,uv if side<0 else uv[::-1])
g=Batch()
# The crown has a cambered cross-section. A shadow gap separates it from the fascia.
ys=[-1.49,-1.475,-1.435,-1.35,-1.19,-.92,-.59,0,.59,.92,1.19,1.35,1.435,1.475,1.49]
zs=[2.44,2.52,2.61,2.69,2.745,2.79,2.815,2.825,2.815,2.79,2.745,2.69,2.61,2.52,2.44]
for i in range(len(ys)-1):g.face([(-4.56,ys[i],zs[i]),(4.56,ys[i],zs[i]),(4.56,ys[i+1],zs[i+1]),(-4.56,ys[i+1],zs[i+1])],'Graphite')
for x in [-4.34,-2.01,.02,2.09,4.31]:
    cable([(x,y,z+.012) for y,z in zip(ys,zs)],.017,'Edge',8)
for x in (-2.75,1.66):
    box((x,0,2.87),(1.84,1.14,.16),'Carbon')
    for i in range(13):box((x-.79+i*.13,0,2.964),(.048,1.07,.052),'Edge')
for side in [-1,1]:
    y=1.478*side
    for z in (.099,.15,2.32,2.40):tube((-4.52,y,z),(4.52,y,z),.024,'Edge',12)
    for i,(a,b) in enumerate(zip([-4.49,-2.99,-1.28,1.28,3.0],[-3.,-1.28,1.28,3.,4.49])):
        x=(a+b)/2
        surround(x,y,1.466,b-a,1.51,.148,.068,.048,side,'Edge','Carbon')
        surround(x,y+side*.006,1.465,b-a-.085,1.43,.12,.040,.027,side,'Carbon','Carbon')
        for zz in [.211,2.345]:
            for xx in [a+.08,b-.075]:
                tube((xx,y,zz),(xx,y+side*.018,zz),.014,'Edge',8)
        if i in (0,4):
            for dx in [-.335,.335]:
                surround(x+dx,y+side*.025,1.248,.664,2.37,.11,.038,.049,side,'Graphite','Edge')
                box((x+dx,y+side*.026,.436),(.612,.048,.57),'Graphite')
                box((x+dx,y+side*.068,.995),(.027,.034,.265),'Edge')
                box((x+dx,y+side*.038,2.10),(.61,.047,.35),'Carbon')
            box((x,y+side*.021,1.258),(.058,.075,2.34),'Carbon')
        else:
            surround(x,y,.406,b-a-.024,.551,.069,.034,.043,side,'Graphite','Edge')
        if i==1 or i==3:
            imprint(x,y+side*.06,.385,1.23,.228,'Decal',side)
        if i not in (0,4):
            for yy in [.38,2.30]:box((x,y+side*.061,yy if yy>1 else .595),(b-a-.14,.016,.012),'Amber')
    tube((-4.4,y*.76,-.314),(4.4,y*.76,-.314),.052,'Oxide',12)
    for axle in [-3.48,-2.84,2.84,3.48]:
        tube((axle,side*1.06,-.60),(axle,side*1.23,-.60),.315,'Carbon',32)
        tube((axle,side*1.23,-.60),(axle,side*1.263,-.60),.192,'Edge',28)
        tube((axle,side*1.263,-.60),(axle,side*1.28,-.60),.085,'Graphite',16)
    for x in [-3.16,3.16]:
        box((x,side*1.17,-.4),(1.20,.12,.12),'Graphite')
        for j in [-1,1]:
            for k in range(4):
                tube((x+j*.40,side*1.14,-.45+k*.046),(x+j*.40,side*1.14,-.427+k*.046),.114,'Edge',12)
    for x in [-1.4,.82]:
        box((x,side*.99,-.34),(1.64,.40,.42),'Graphite')
        for k in range(13):box((x-.68+k*.114,side*1.20,-.35),(.041,.045,.32),'Carbon')
# Bellows bridge the 48 cm clearance between cars. Car floor at 95 cm in the scene.
for k in range(7):
    x=4.59+k*.064
    box((x,0,2.23),(.045,1.82,.11),'Carbon')
    for side in [-1,1]:box((x,side*.88,1.20),(.045,.095,2.11),'Carbon')
g.save('SM_NightCarMetalwork')
def balcony(x,y,z,w):
    box((x,y-.69,z),(w,1.48,.15),'Graphite')
    for j in range(5):
        xx=x+w*(j/4-.5)
        tube((xx,y-1.35,z),(xx,y-1.35,z+1.12),.039,'Edge',6)
    for h in [.45,1.08]:tube((x-w/2,y-1.35,z+h),(x+w/2,y-1.35,z+h),.045,'Edge',8)
    for xx in [x-w*.4,x+w*.4]:tube((xx,y,z-1.12),(xx,y-1.28,z-.08),.073,'Oxide',6)
def chimney(x,y,z,r,h):
    tube((x,y,z),(x,y,z+h),r,'Oxide',28)
    for v in [.1,.28,.81,1.0]:tube((x,y,z+h*v-.06),(x,y,z+h*v+.07),r+.08,'Edge',24)
for model in range(3):
    rng=random.Random(911+model);g=Batch()
    # Asymmetric terraced cores. Each facade bay has a reveal, deep sill and divided lights.
    for col,(x,y,w,d,stories) in enumerate([(-5.6,.85,6.7,12.4,12+model),(.2,-.64,4.65,11.2,15-model),(5.20,1.84,5.2,12.,11+2*model)]):
        h=stories*3.22;front=y-d/2;box((x,y,h/2),(w,d,h),'TenementBrick' if (model+col)%2 else 'CliffMasonry')
        for lev in range(1,stories):
            z=lev*3.22;phase=col+lev+model
            box((x,front-.12,z-.34),(w+.15,.28,.18),'Concrete')
            for j in [-1,1]:
                xx=x+j*w*.225;rz=z+.87;ww=w*.34;hh=1.82 if col!=1 else 1.39
                box((xx,front-.104,rz),(ww+.28,.24,hh+.27),'Graphite')
                box((xx,front-.234,rz),(ww,.035,hh),rng.choice(['SleepGlass','SleepGlass','RoomGlass','ShopGlass','BlueSteel']))
                box((xx,front-.316,rz-hh/2-.14),(ww+.39,.59,.19),'Concrete')
                box((xx,front-.30,rz),(.073,.10,hh),'Edge')
                if (lev+j+col)%3!=0:box((xx,front-.31,rz+.19),(ww,.115,.07),'Graphite')
                if phase%6==1:
                    for sl in range(5):box((xx,front-.38,rz+.68-sl*.18),(ww,.15,.06),'Graphite')
            if phase%4==0:balcony(x,front-.32,z-.2,w*.91)
            if col==1 and lev%3==1:
                for jj in range(7):
                    box((x+w*.40,front-.45,z-.17+jj*.43),(.64,.48,.108),'Edge')
            if lev%5==2:
                box((x+w*.36,front-.52,z-.04),(.9,.72,.64),'Graphite')
                for jj in range(4):box((x+w*.36,front-.89,z-.25+jj*.13),(.75,.04,.047),'Edge')
        for xx in [-.46,.46]:
            tube((x+w*xx,front-.30,.4),(x+w*xx,front-.30,h+.34),.093,'Oxide',10)
        box((x,y,h+.09),(w+.46,d+.53,.25),'Concrete')
        box((x+.42,y,h+.71),(w*.54,d*.48,1.25),'Graphite')
        if col!=1:chimney(x-.61,y-.72,h+.21,w*.17,2.8+model)
        else:
            tube((x,y,h),(x,y,h+5.2),.051,'Edge',12)
            tube((x,y,h+5.18),(x,y,h+5.39),.083,'Signal',12)
    g.save('SM_LowerWard_'+str(model))

