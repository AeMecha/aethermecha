"""RM lower line. Modular carriage from seat datum +0.579, gauge and rake unchanged."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from forge import *

def seat(x,y):
    def p(a,b,d):return (a+x,b+y,d)
    # pressed pedestal with a rubber floating base, seat pan and sprung links
    for z,w,l,h,m in [(.047,.385,.5,.035,"Steel"),(.075,.32,.414,.028,"Gasket"),(.233,.22,.318,.295,"Hull"),(.396,.34,.48,.038,"Black"),(.449,.48,.61,.066,"Frame")]:
        plaque(p(0 if z<.4 else .064,0,z),X,Y,w,l,.058,h,m)
    for s in [-1,1]:
        for a in [-.135,.135]: cylinder(p(a,.20*s,.064),p(a,.20*s,.074),.015,'Zinc',6)
        beam(p(-.03,.14*s,.16),p(.187,.22*s,.421),.035,.039,'Steel')
        pipe([p(.254,s*.295,.434),p(-.12,s*.295,.434),p(-.184,s*.295,.473),p(-.29,s*.295,1.055),p(-.29,s*.295,1.126)],.022,'BrushedMetal')
        for b,r,m in [(.3,.041,'Black'),(.324,.029,'Steel'),(.331,.013,'Zinc')]:
            cylinder(p(-.186,s*(b-.015),.53),p(-.186,s*b,.53),r,m)
    outline=rounded(.53,.589,.073,8)
    fab.loft([[p(.08+a*k,b*k,z-d*(1-(a/.28)**2)*(1-(b/.3)**2)) for a,b in outline]
              for z,k,d in [(.466,.92,0),(.481,.99,0),(.507,1,0),(.543,.995,0),(.567,.958,.005),(.578,.86,.009),(.582,.55,.016),(.58,.1,.018)]],"Wool",True)
    pipe([p(.08+a,b,.524) for a,b in outline],.0035,'Welt',10,True)
    # lumbar and crown with rolled margins, pressed rear shell and grab slot
    def bck(a,b,z):return p(a-.155-(z-.57)*.138,b,z)
    plaque(bck(-.075,0,.813),Y,Z,.593,.62,.086,.042,"Hull")
    for i in range(5):block(bck(-.106,0,.884+i*.024),(.015,.36,.009),"Black")
    ring=rounded(.59,.601,.077,9)
    fab.loft([[bck(a+.012*(b/.29)**2+.011*cos(d*9+1.1),b*k,.834+d*k) for b,d in ring] for a,k in [(-.069,.91),(-.038,.998),(.011,1),(.038,.945),(.046,.85),(.055,.70),(.053,.35),(.051,.05)]],'Wool',True)
    for sign in [-1,1]:
        for j in range(2):
            pts=[bck(.049+.011*cos(d*9+1.1),sign*(.201+.005*j-.019*cos(d*10)),.834+d) for d in [-.209+i*.02 for i in range(23)]]
            pipe(pts,.0015,'Welt' if j==0 else 'Twine',6)
    for dx,m in [(-.004,'Welt'),(.005,'Twine')]:
        pipe([bck(dx+.011*cos(d*9+1.1),b,.834+d) for b,d in ring],.0022,m,8,True)
    for s in [-1,1]:
        plaque(bck(.002,s*.21,1.077),Y,Z,.065,.091,.022,.128,'Frame')
        for z in (1.053,1.102):cylinder(bck(.065,s*.21,z),bck(.068,s*.21,z),.004,"Steel",10)
        for q in [-1,1]:
            pipe([bck(.068,s*.21+q*.012*sin(t),1.077+.014*cos(t)) for t in [i*pi/12 for i in range(13)]],.00155,"Zinc",6)
        for d in [-1,1]:beam(bck(.068,s*.21-.015,1.077+d*.004),bck(.068,s*.21+.015,1.077+d*.004),.003,.002,"Zinc")
    pipe([p(-.285,.295*cos(t),1.113+.078*sin(t)**.53) for t in [i*pi/24 for i in range(25)]],.015,'BrushedMetal',16)
    cylinder(p(-.285,-.116,1.19),p(-.285,.116,1.19),.019,'Gasket')
seat(0,0)
emit("Jumpseat",0)
for x in [-2.90,-.48,2.15]:
    for s in [-1,1]:seat(x,.86*s)
emit("Saloon",0)
# The load-bearing ribs and floor cassettes
block((0,0,-.19),(9.2,2.91,.37),"DarkPlate")
block((0,0,.003),(9.11,2.87,.021),'Gasket')
block((0,0,2.58),(9.16,2.90,.23),'Hull')
for i in range(-5,6):
    for j in range(-1,2):
        block((.82*i,j*.91,.020),(.816,.906,.016),'Tread' if i!=3 else 'Gasket')
for s in [-1,1]:
    y=s*1.41
    block((0,y,.345),(9.16,.11,.703),"Frame")
    block((0,y,2.337),(9.16,.11,.27),"Frame")
    for z,w,m in [(.71,.058,'Steel'),(2.178,.059,'Black')]:
        block((0,y,z),(9.14,.158,w),m)
        block((0,s*1.313,z),(9.1,.034,.019),'BrushedMetal')
    for x in [-4.50,-3,-1.28,1.28,3,4.50]:
        block((x,y,1.447),(.125,.139,1.47),'Steel')
        block((x,s*1.312,1.359),(.146,.06,1.93),"Frame")
        block((x,s*1.276,1.47),(.087,.022,1.557),"Hull")
        block((x,s*1.263,1.47),(.012,.011,1.545),"BrushedMetal")
        fab.section([(s*a,z) for a,z in [(1.345,2.065),(1.235,2.108),(.852,2.394),(.81,2.462),(1.39,2.492)]],x,.129,'Frame')
    for x,w in [(-2.14,1.56),(0,2.40),(2.14,1.56)]:
        for i in [-1,1]:
            xx=x+i*w/4
            block((xx,s*1.332,.388),(w/2-.011,.041,.536),'Hull' if xx<1 else 'Spare')
            block((xx,s*1.304,.312),(w/2-.084,.02,.322),'Frame')
            for j in range(8):
                block((xx,s*1.29,.207+j*.029),(w/2-.146,.014,.014),'Black')
        block((x,s*1.294,.668),(w+.028,.125,.05),'Frame')
        block((x,s*1.235,.68),(w-.017,.019,.013),'Zinc')
        block((x,s*1.321,.086),(w+.024,.083,.111),'Gasket')
    # Paired pocket doors seated in the end bays
    for d in [-1,1]:
        for t in [-1,1]:
            x=3.75*d+.342*t
            block((x,s*1.32,.485),(.668,.059,.88),"Hull")
            block((x,s*1.32,2.098),(.668,.059,.163),"Hull")
            for i in [-1,1]:
                block((x+i*.289,s*1.32,1.47),(.09,.059,1.097),"Hull")
            block((x-t*.332,s*1.276,1.125),(.018,.035,2.133),"Gasket")
            block((x,s*1.281,.485),(.562,.014,.635),"Steel")
            block((x,s*1.27,.768),(.54,.01,.035),"Ochre")
        block((d*3.75,s*1.24,2.218),(1.46,.141,.144),"Frame")
        block((d*3.75,s*1.148,2.202),(.528,.047,.048),"Black")
    # Bulkhead, passage service riser and speaker
    block((s*4.52,0,2.352),(.116,2.76,.236),"Frame")
    for t in [-1,1]:
        block((s*4.52,t*.946,1.13),(.116,.865,2.26),'Frame')
        block((s*4.435,t*.951,1.11),(.06,.71,1.988),'Hull')
        block((s*4.399,t*.951,1.5),(.029,.601,.813),'Black')
        for j in range(15):
            block((s*4.374,t*.951,1.231+j*.042),(.037,.546,.021),'Steel')
        block((s*4.376,t*.951,.605),(.051,.62,.793),'Spare')
        block((s*4.39,t*.483,1.105),(.085,.131,2.194),'Steel')
        block((s*4.502,t*.204,.455),(.04,.404,.881),'Hull')
        block((s*4.502,t*.204,2.069),(.04,.404,.32),'Hull')
        for i in [-1,1]:block((s*4.502,t*.204+.169*i,1.406),(.04,.064,1.02),'Hull')
        block((s*4.466,t*.013,1.105),(.055,.022,2.17),'Gasket')
    # faceted coves and HVAC trunk
    for j in range(-3,4):
        x=j*1.302
        fab.section([(s*a,z) for a,z in [(1.35,2.164),(1.172,2.183),(.85,2.409),(.82,2.476),(1.37,2.477)]],x,1.293,'Hull' if j!=-2 else 'Spare')
        block((x,s*.485,2.436),(1.295,.643,.057),'Spare')
        block((x,s*.612,2.392),(1.133,.161,.048),'Black')
        block((x,s*.612,2.363),(1.021,.085,.014),('Pearl' if j==0 else 'Milk') if (j*s) not in (-1,3) else 'Frit')
        for d in [-1,1]:block((x+.506*d,s*.612,2.36),(.051,.158,.033),'Steel')
        block((x,s*1.167,2.21),(1.21,.125,.058),'Frame')
        block((x,s*1.104,2.206),(1.11,.013,.012),'BrushedMetal')
        block((x,s*.77,2.396),(.807,.085,.04),'Gasket')
    block((0,s*.131,2.406),(9,.034,.099),'Steel')
    for i in range(41):
        block((-4.4+i*.22,.0,2.377),(.028,.226,.076),'Black')
    block((s*4.351,0,2.233),(.127,1.202,.194),'Black')
    block((s*4.28,0,2.233),(.017,1.117,.148),'Frit')
    block((s*4.36,0,2.112),(.108,.85,.019),'Milk')
emit('Shell',.0024)
# shadow lips, sill drains, inner pinch weld and kneeling seals
for s in [-1,1]:
    for x,w in [(-2.14,1.645),(0,2.473),(2.14,1.645)]:
        for y,width,rad,th,m in [(1.388,w,.158,.047,'Frame'),(1.35,w-.046,.133,.024,'BrushedMetal'),(1.395,w-.086,.107,.026,'Gasket')]:
            band((x,s*y,1.446),X,Z,width,1.469+width-w,rad,.095 if m=='Frame' else .048,th,m)
        for j in range(9):
            block((x+(j-4)*w*.096,s*1.277,.693),(.087,.025,.004),'Black')
        for i in [-1,1]:
            for d in [-1,1]:
                fab.dial(x+i*(w*.5-.162),1.321*s,1.446+d*.692,.008,.014,'Zinc',8)
    for x in [-3.75,3.75]:
        for t in [-1,1]:
            band((x+t*.342,s*1.318,1.47),X,Z,.557,1.164,.098,.084,.064,'Gasket')
            band((x+t*.342,s*1.275,1.47),X,Z,.551,1.158,.093,.009,.009,'BrushedMetal')
        block((x,s*1.122,2.202),(.45,.008,.017),'Stop' if x*s>0 else 'Ember')
        block((x,s*1.195,.029),(1.367,.168,.012),'Steel')
        for j in range(5):block((x,s*(1.136+j*.03),.036),(1.35,.011,.005),"Black")
        for d in [-1,1]:
            t=x+.689*d
            pipe([(t,s*y,z) for y,z in [(1.29,.848),(1.226,.848),(1.166,.877),(1.154,.91),(1.154,1.862),(1.169,1.89),(1.215,1.91),(1.29,1.91)]],.016,'BrushedMetal')
            for z in [.848,1.91]:fab.dial(t,s*1.26,z,.035,.054,"Black")
    band((4.455*s,0,1.131),Y,Z,1.08,2.218,.138,.171,.104,'Gasket')
    band((4.36*s,0,1.131),Y,Z,1.088,2.226,.14,.018,.018,"Zinc")
    letters('AZURE GATE',(s*4.268,0,2.234),s*Y,.071,.808,'Ember')
    for t in [-1,1]:
        band((4.474*s,.204*t,1.406),Y,Z,.31,1.1,.105,.048,.034,'Black')
        letters("09",(s*4.346,t*.95,.737),s*Y,.138,.226,"Porcelain")
        for j in range(4):cylinder((s*4.353,t*(.8+.08*j),1.972),(s*4.327,t*(.8+.08*j),1.972),.014,("Stop","Gasket","Mint","Black")[j],14)
        for j in [-1,1]:
            pipe([(s*x,t*(.645+j*.016),z) for x,z in [(4.306,.122),(4.306,1.941),(4.311,2.056),(4.375,2.09),(4.463,2.102)]],.01,"Black" if j<0 else "Copper")
    cable_y=.832*s
    cylinder((-4.4,cable_y,2.162),(4.4,cable_y,2.162),.018,'BrushedMetal',24)
    for i in range(-3,4):
        xx=1.302*i
        for j in range(27):
            block((xx+(j-13)*.028,s*.77,2.374),(.009,.087,.012),"Steel")
        for y in (.945,.977,1.009):
            cylinder((xx-.645,s*y,2.293-(y-.945)*.71),(xx+.645,s*y,2.293-(y-.945)*.71),.012,'Black' if y!=.977 else 'Steel',12)
        for j in [-1,1]:
            cylinder((xx-.61,j*.075,2.341),(xx+.61,j*.075,2.341),.01,'Black')
        for j in range(3):
            cylinder((xx+.39,s*.37,2.41-.005*j),(xx+.39,s*.37,2.405-.005*j),.089-.013*j,('Steel','Black','Frit')[j],32)
        for j in range(7):
            block((xx+.39,s*.37+(j-3)*.013,2.393),(.097,.004,.005),"Zinc")
        xx+=.343
        cylinder((xx,cable_y,2.16),(xx,cable_y,2.417),.015,"Steel")
        for z,r in [(2.162,.026),(2.364,.04)]:
            cylinder((xx,cable_y,z-.019),(xx,cable_y,z+.019),r,"Black")
        if i!=0 and i!=1:
            for shift in [.19,.67]:
                xx=i*1.302+shift-.67
                cylinder((xx-.019,cable_y,2.162),(xx+.019,cable_y,2.162),.028,"Gasket")
                block((xx,cable_y,2.107),(.035,.013,.091),"Black")
                band((xx,cable_y,1.995),X,Z,.153,.148,.051,.021,.019,"Spare")
# vestibule grab rail sockets
for z in [.04,2.383]:
    cylinder((-1.8704,.1657,z-.03),(-1.8704,.1657,z+.03),.058,"Steel")
    cylinder((-1.8704,.1657,z-.054),(-1.8704,.1657,z+.054),.035,"Gasket")
emit("Fascia",0)
# single transmitting surface seated inside a solid encapsulated edge
for s in [-1,1]:
    for x,w in [(-2.14,1.598),(0,2.438),(2.14,1.598),*[(t*3.75+q*.342,.49) for t in [-1,1] for q in [-1,1]]]:
        z,h=(1.446,1.399) if w>1 else (1.47,1.091)
        y=s*(1.404 if w>1 else 1.318)
        a=len(fab.verts)
        fab.verts.extend(fab.point((x+u,y,z+v)) for u,v in rounded(w,h,.08,8))
        fab.face(list(range(a,len(fab.verts)))[::s],"Pane")
    for y in [-.204,.204]:
        a=len(fab.verts)
        fab.verts.extend(fab.point((s*4.51,y+u,1.406+v)) for u,v in rounded(.269,1.063,.079))
        fab.face(list(range(a,len(fab.verts))),"Pane")
emit('Laminate',0)
save("LowerLine")
