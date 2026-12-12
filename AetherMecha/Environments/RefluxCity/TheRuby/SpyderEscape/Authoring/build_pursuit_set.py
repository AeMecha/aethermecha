"""Cut traversable cross-passages into the sump. Both the chosen and blind outlets have depth."""
from pathlib import Path
import sys,json,math,random
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
import pursuit_route as route
src=here.parent/'Source'
base=here.parents[1]/'SpyderTunnel/Authoring/bore.py'
exec(compile(base.read_text().split('b=Mesh()')[0],str(base),'exec'))
r=random.Random(3912);stone=Mesh();water=Mesh();lights=[];arrows=[]
def face(pts,m):stone.poly(pts,m)
def local(p,h,x,y,z):
    f,rt=route.axes(h);return (p[0]/100+rt[0]*x+f[0]*y,p[1]/100+rt[1]*x+f[1]*y,z)
def box(p,h,x,y,z,w,l,t,m):
    v=[local(p,h,x+i*w/2,y+j*l/2,z+k*t/2) for k in (-1,1) for j in (-1,1) for i in (-1,1)]
    for ids in ((0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(2,6,7,3),(0,4,6,2)):face([v[i] for i in ids],m)
def beam(p,h,a,b,radius,m,n=10):stone.tube([local(p,h,*a),local(p,h,*b)],radius,m,n)
def pool(p,h,w,l,off=0):
    water.poly([local(p,h,x,y+off,.115) for x,y in [(-w/2,-l/2),(w/2,-l/2),(w/2,l/2),(-w/2,l/2)]],'Flood')
def lamp(p,h,x,y,z,side,hue):
    box(p,h,x+side*.08,y,z+.03,.20,.44,.40,'Iron')
    beam(p,h,(x-side*.08,y-.17,z),(x-side*.08,y+.17,z),.082,'RedGlass' if hue=='red' else 'ColdLens',16)
    for i in range(5):
        o=y-.17+i*.085
        stone.tube([local(p,h,x-side*.08+.105*math.cos(k*math.pi/8),o,z+.105*math.sin(k*math.pi/8)) for k in range(17)],.009,'Iron',6)
    lights.append([*[v*100 for v in local(p,h,x-side*.26,y,z)],hue])
def tube(p,h,l,kind='main'):
    if l<.1:return
    width=3.15;height=2.34;spring=1.42
    def arch(k,y,rad):
        t=k*math.pi/19;return local(p,h,rad*math.cos(t),y,spring+height*(rad/width)*math.sin(t))
    slope=math.ceil(l/.86);step=l/slope
    for j in range(slope):
        y=j*step
        for i in range(20):
            k=max(0,i-(j%2)*.5);v=min(19,i+1-(j%2)*.5)
            if k>=v:continue
            rad=width+r.uniform(.0,.018)
            pts=[arch(k,y,rad),arch(v,y,rad),arch(v,y+step,rad),arch(k,y+step,rad)]
            face(pts,r.choice(['Concrete','Paving','Concrete','GreyChip']))
    for j in range(math.ceil(l/2.55)):
        y=j*2.55
        for k in range(19):
            pts=[arch(k,y,width-.085),arch(k+1,y,width-.085),arch(k+1,min(y+.10,l),width-.085),arch(k,min(y+.10,l),width-.085)]
            face(pts,'Iron');face([pts[0],pts[1],arch(k+1,y,width+.03),arch(k,y,width+.03)],'Oxide')
        for sg in (-1,1):box(p,h,sg*3.08,y+.05,.72,.16,.12,1.46,'Iron')
    for sg in (-1,1):
        box(p,h,sg*3.19,l/2,.72,.12,l,1.49,'Concrete')
        for j,z in enumerate([.55,1.08,1.54]):
            x=sg*(2.88+.07*j)
            beam(p,h,(x,0,z),(x,l,z),(.13,.071,.038)[j],'Oxide' if j!=1 else 'Iron',14)
            for i in range(math.ceil(l/2.55)):
                y=i*2.55+.12
                beam(p,h,(x,y,z),(x,min(l,y+.046),z),(.16,.087,.051)[j],'Iron')
        for j in range(int(l/4.6)):
            y=j*4.6
            stone.tube([local(p,h,sg*2.03,y+k*.285,3.10-.16*math.sin(k*math.pi/16)) for k in range(17)],.023,'Cable',6)
    box(p,h,0,l*.5,-.15,6.3,l,.29,'Ballast');pool(p,h,6.32,l,l/2)
    for j in range(max(1,round(l/5.7))):
        y=(j+.45)*l/max(1,round(l/5.7));sg=[1,-1][j%2];lamp(p,h,sg*2.91,y,1.92,sg,'red' if j%4!=2 else 'cold')
H=5.5
nodes=[j[0] for j in route.junctions]
start=(0.,-5600.);end=route.path(route.distance(route.N/24)+1700)[:2]
points=[start,*nodes,end]
for i,(p,q) in enumerate(zip(points,points[1:])):
    angle=math.atan2(q[0]-p[0],q[1]-p[1]);forward=route.axes(angle)[0]
    lo=H if i else 0;hi=H if i<len(points)-2 else 0
    tube(route.delta(p,forward,100*lo),angle,math.dist(p,q)/100-lo-hi)
for index,(p,h,turn,s) in enumerate(route.junctions):
    pool(p,h,2*H,2*H);box(p,h,0,0,-.18,2*H,2*H,.35,'Paving');box(p,h,0,0,4.85,2*H+.3,2*H+.3,.42,'Coal')
    for arm in range(4):
        angle=h+arm*math.pi/2
        for sg in (-1,1):
            box(p,angle,sg*(H+3.15)/2,H,2.32,H-3.15,.30,4.8,'Concrete')
            box(p,angle,sg*3.22,H-.13,1.82,.21,.56,3.64,'Iron')
            for z in (.65,2.75):box(p,angle,sg*3.25,H-.45,z,.46,.12,.07,'Alloy')
        box(p,angle,0,H,4.18,6.32,.34,1.10,'Iron')
        for off in [-2.4,-1.6,-.8,0,.8,1.6,2.4]:
            beam(p,angle,(off-.18,H-.215,3.83),(off+.05,H-.215,4.01),.035,'Ivory',6)
        if arm in (0,(-turn)%4):
            length=[8.5,11.2,9.4,10.1][index];forward=route.axes(angle)[0]
            tube(route.delta(p,forward,H*100),angle,length,'spur')
            box(p,angle,0,H+length,1.93,6.45,.27,4.12,'Coal')
            for k in range(-7,8):
                beam(p,angle,(k*.42,H+length-.5,.02),(k*.42,H+length-.5,3.6),.043,'Iron')
        lamp(p,angle,3.61,H-.25,2.55,-1,'cold' if arm==(turn%4) else 'red')
    for sg in (-1,1):
        box(p,h,sg*3.75,0,4.41,.25,11,.44,'Iron')
        beam(p,h,(sg*3.75,-H,4.14),(sg*3.75,H,4.14),.13,'Oxide')
    # Inset exit chevrons painted onto the side pier, legible from the incoming bore.
    for j in range(3):
        x=turn*(3.45+j*.43)
        beam(p,h,(x,H-.20,1.85),(x+turn*.21,H-.20,2.09),.055,'Ivory')
        beam(p,h,(x+turn*.21,H-.20,2.09),(x,H-.20,2.32),.055,'Ivory')
    # Give each transfer a distinct working purpose at rider scale.
    if index==0:
        for i in range(4):
            box(p,h,-2.9+i*.36,2.8,4.13,.18,5.1,.24,'Oxide')
        for y in (-3.7,3.7):
            box(p,h,-4.63,y,2.09,.75,.43,4.18,'Iron')
            for k in range(5):box(p,h,-4.22,y,.58+k*.31,.045,.38,.13,'Ivory')
    if index==1:
        for x,rad in ((-1.6,.20),(-.93,.14),(-.41,.093)):
            beam(p,h,(x,-H,3.91),(x,H,3.91),rad,'Oxide',20)
            for y in (-4.6,-2.2,.3,2.9,4.7):beam(p,h,(x,y,3.91),(x,y+.074,3.91),rad+.055,'Alloy',18)
        for sg in (-1,1):box(p,h,sg*1.3,.51,4.26,1.72,.20,.16,'Iron')
    if index==2:
        # Abandoned flood-door crank and column on the blind passage face.
        for x in (-4.1,4.15):
            box(p,h,x,H-.21,1.58,1.12,.37,3.06,'Iron')
            ring=[local(p,h,x+.52*math.cos(i*math.tau/32),H-.49,1.61+.52*math.sin(i*math.tau/32)) for i in range(33)]
            stone.tube(ring,.064,'Oxide',12)
            for i in range(5):
                th=math.tau*i/5;beam(p,h,(x,H-.49,1.61),(x+.52*math.cos(th),H-.49,1.61+.52*math.sin(th)),.046,'Oxide')
            for i in (-1,1):beam(p,h,(x+i*.43,H-.41,.11),(x+i*.43,H-.41,3.02),.038,'Alloy')
    if index==3:
        for y in (-3.5,0,3.5):
            box(p,h,0,y,4.22,10.8,.21,.22,'Iron')
            for i in range(-6,6):
                beam(p,h,(i*.78,y,4.08),((i+.55)*.78,y,4.48),.028,'Oxide')
                beam(p,h,((i+.55)*.78,y,4.48),((i+1)*.78,y,4.08),.028,'Oxide')
stone.save('SM_Pursuit_Vault');water.save('SM_Pursuit_Flood')
(src/'PursuitLights.json').write_text(json.dumps(lights))

