"""Exterior kit, at carriage datum. Passenger stock only. Retain the Azure Gate lead unit."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from forge import *
# Wide formed aluminium skins, inset loading panels, replaceable shoes.
for s in [-1,1]:
    def plate(x,y,z,w,h,r,d,m):plaque((x,s*y,z),X,Z,w,h,r,d,m)
    def edge(x,y,z,w,h,r,d,l,m):band((x,s*y,z),X,Z,w,h,r,d,l,m)
    def steel(x,y,z,w,h,r,m):
        rim((x,s*y,z),X,Z,w,h,r,[(k,-s*a) for k,a in [(0,-.039),(.013,.012),(.024,.022),(.042,.022),(.052,.009),(.062,-.041)]],m)
    def cap(x,y,z,r=.015):
        for d,t,mat,n in [(0,.008,'Black',14),(.006,.013,'Steel',6)]:
            fab.dial(x,(y+d)*s,z,r if not d else r*.69,t,mat,n)
    def label(t,x,y,z,h,w,m):letters(t,(x,s*y,z),s*X,h,w,m)
    for xx,w in [(-2.14,1.705),(0,2.54),(2.14,1.705)]:
        plate(xx,1.476,.36,w-.008,.705,.04,.038,'Bottle')
        steel(xx,1.496,1.45,w,1.524,.187,'Steel')
        edge(xx,1.461,1.45,w-.117,1.413,.132,.095,.023,'Gasket')
        edge(xx,1.474,1.45,w-.148,1.384,.112,.024,.011,'BrushedMetal')
        plate(xx,1.50,.372,w-.115,.481,.048,.028,'Frame')
        edge(xx,1.524,.372,w-.122,.471,.04,.014,.012,'RailSteel')
        for u1 in [-1,1]:
            for z in [.179,.565]:
                cap(xx+u1*(w/2-.129),1.52,z,.013)
        if xx:
            for j in range(16):
                x=xx+(j-7.5)*.081
                plate(x,1.518,.378,.05,.235,.023,.016,'Black')
                plate(x-.014,1.53,.378,.013,.216,.006,.017,'RailSteel')
        else:
            label('REFLUX   METRO',0,1.526,.408,.124,1.66,'Porcelain')
            label('LOWER  LINE    /    AZURE  GATE',0,1.527,.249,.039,.977,'Ochre')
            for i in range(3):
                x=1.014*s
                beam((x+(.011+i*.045)*s,s*1.54,.289),(x+(-.07+i*.045)*s,s*1.54,.497),.027,.023,'Ochre')
        for a in [-1,1]:
            x=xx+a*(w/2-.14)
            plate(x,1.533,.649,.19,.026,.009,.026,'Black')
            plate(x,1.548,.649,.133,.013,.006,.009,'Ember')
            for z in [.774,2.14]:cap(x,1.509,z,.013)
        for j in [-1,1]:
            x=xx+j*.25*w
            plate(x,1.479,2.336,w*.499-.014,.219,.025,.032,'Bottle' if j<0 or xx else 'Frame')
            for i in [-1,1]:cap(x+i*(.25*w-.048),1.503,2.346,.011)
        for z in [2.247,.114]:
            plate(xx,1.51,z,w-.042,.022,.009,.016,'Steel')
    for d in [-1,1]:
        x=d*3.753
        steel(x,1.487,1.206,1.552,2.442,.167,'Frame')
        for a in [-1,1]:
            t=x+a*.348
            steel(t,1.458,1.47,.62,1.218,.121,'Steel')
            edge(t,1.407,1.47,.51,1.112,.088,.117,.031,'Gasket')
            plate(t,1.432,.489,.684,.821,.039,.056,'Frame')
            plate(t,1.47,.458,.614,.62,.054,.038,'Bottle' if a==1 else 'Hull')
            edge(t,1.496,.458,.606,.609,.052,.017,.014,'RailSteel')
            plate(t,1.44,2.152,.674,.215,.043,.036,'Bottle')
            for k in [-1,1]:
                plate(t+k*.30,1.435,1.487,.084,1.215,.021,.045,'Frame')
            plate(t-a*.327,1.471,1.162,.042,2.119,.019,.027,'Black')
            plate(t,1.469,.806,.61,.039,.018,.02,'Ochre')
            for j in range(5):plate(t,1.496,.26+.052*j,.428,.022,.01,.013,'Steel')
            for j in [-1,1]:cap(t+j*.215,1.498,.677,.013)
            pipe([(t-a*.222,yy*s,z) for yy,z in [(1.46,.87),(1.512,.885),(1.529,.91),(1.529,1.128),(1.516,1.15),(1.46,1.175)]],.014,'Zinc')
        plate(x,1.494,2.302,1.226,.2,.041,.042,'Black')
        plate(x,1.52,2.305,1.16,.155,.029,.017,'Frit')
        label('AZURE  GATE' if s*d>0 else 'R  09',x,1.538,2.304,.082,.858 if s*d>0 else .466,'Ember')
        for k in range(3):plate(x,1.515,.095+k*.023,1.28,.011,.005,.055,'Steel')
        for z in [.59,2.028]:
            plate(4.501*d,1.501,z,.127,.221,.061,.053,'Black')
            plate(4.501*d,1.533,z,.067,.143,.026,.016,'Stop' if d<0 else 'Milk')
        for j in range(6):cap(d*2.986,1.517,.89+j*.217,.011)
    # conductive cap rail with interrupts and mount cleats
    for i in range(7):
        x=(i-3)*1.284
        cylinder((x-.629,1.509*s,2.446),(x+.629,1.509*s,2.446),.022,'Steel')
        for a in [-1,1]:
            cylinder((x+a*.547,1.509*s,2.446),(x+a*.582,1.509*s,2.446),.032,'Black')
        plate(x,1.482,-.041,1.27,.128,.029,.046,'DarkPlate')
    for d in [-1,1]:
        x=d*1.174
        plate(x,1.363,-.299,2.021,.423,.063,.105,'Gasket')
        plate(x,1.439,-.261,1.982,.31,.046,.056,'RunningGear')
        for a in [-1,1]:
            plate(x+a*.443,1.479,-.249,.812,.227,.035,.035,'RailSteel' if a==d else 'Frame')
            for j in range(9):plate(x+a*.443+.078*(j-4),1.496,-.253,.047,.156,.019,.022,'Black')
        for j in [-1,0,1]:cap(x+.91*j,1.472,-.284,.022)
        for j in range(3):
            cylinder((x-1.08,1.25*s,-.543-j*.045),(x+1.08,1.25*s,-.543-j*.045),.019,'Black' if j else 'Oxidized')
        for b in [-.65,.15,.76]:
            block((x+b,1.25*s,-.44),(.047,.08,.34),'Steel')
    # end roll posts and lower rub strip
    for x in [-4.539,-3.,-1.28,1.28,3.,4.539]:
        plate(x,1.47,1.456,.096,1.584,.039,.059,'Bottle')
        plate(x,1.515,1.456,.035,1.41,.017,.022,'RailSteel')
    for x in [-4.46,4.46]:block((x,1.367*s,1.296),(.156,.202,2.563),'Frame')
emit('Pressings',0)
# Roof silhouette. Joint laps, inspection covers, stacks, service harness and ceramic glands.
def crown(t):return 2.495+.333*sin(t)**.74
profile=[(1.519*cos(pi*i/36),crown(pi*i/36)+.087*sin(pi*i/36)**.43) for i in range(37)]
for i in range(5):
    x=(i-2)*1.832
    fab.section(profile,x,1.825,'RunningGear' if i!=3 else 'DarkRoof')
    for a in [-1,1]:
        pipe([(x+a*.891,y,z+.009) for y,z in profile],.018,'Steel',12)
for a in [-1,1]:
    for j in range(3):
        y=a*(.71+.118*j)
        z=2.85-.041*j
        cylinder((-4.414,y,z),(4.414,y,z),.033 if j==0 else .022,'Gasket' if j else 'RailSteel',18)
        for x in [-4.4,-2.57,-.745,1.08,2.91,4.4]:
            cylinder((x-.047,y,z),(x+.047,y,z),.044,'Steel')
            block((x,y,z-.085),(.054,.071,.158),'Frame')
    for x in [-3.74,-1.94,0,1.762,3.59]:
        for j in range(6):
            beam((x+(j-2.5)*.154,1.05*a,2.737),(x+(j-2.5)*.154,1.409*a,2.63),.091,.074,'Gasket')
    x=a*2.273
    for z,w,l,h,m in [(2.822,2.056,1.24,.13,'Black'),(2.933,1.983,1.204,.138,'Frame'),(3.012,1.856,1.153,.058,'Steel')]:
        plaque((x,0,z),X,Y,w,l,.082,h,m)
    for d in [-1,1]:
        xx=x+.46*d
        cylinder((xx,0,3.026),(xx,0,3.055),.412,"Black",60)
        for i in range(11):
            t=i*tau/11
            beam((xx,0,3.064),(xx+.367*cos(t),.367*sin(t),3.064),.068,.017,'Cast')
        cylinder((xx,0,3.055),(xx,0,3.099),.097,"RailSteel",32)
        for r in [.126,.17,.22,.28,.337,.38,.407]:
            pipe([(xx+r*cos(k*tau/48),r*sin(k*tau/48),3.103) for k in range(48)],.009 if r<.40 else .021,'Steel',8,True)
        for k in range(4):
            t=k*pi/2
            beam((xx,0,3.111),(xx+.419*cos(t),.419*sin(t),3.111),.019,.026,'Zinc')
        for k in range(18):
            block((x+(k-8.5)*.097,d*.604,2.94),(.057,.015,.077),'Black')
    for j in range(3):
        x=.574*a
        y=(j-1)*.337
        cylinder((x,y,2.798),(x,y,3.027),.039,'Frame')
        for k in range(5):cylinder((x,y,2.871+.029*k),(x,y,2.883+.029*k),.078,'Porcelain')
        if a==1:cylinder((-.585,y,3.033),(.585,y,3.033),.021,'Copper')
# Folded fabric gangway between successive cars.
for i in range(7):
    x=4.586+i*.064
    band((x,0,1.282),Y,Z,1.874,2.561,.213,.04,.153,'Gasket')
    band((x,0,1.282),Y,Z,1.903,2.59,.23,.018,.021,'Steel')
block((4.78,0,-.116),(.58,.965,.185),'Steel')
for s in [-1,1]:
    pipe([(x,s*y,z) for x,y,z in [(4.471,.624,.121),(4.635,.718,-.188),(4.755,.737,-.247),(4.885,.734,-.185),(5.054,.633,.123)]],.04,'Gasket')
emit('Crown',0)
# Running gear. Axle centres retain 10 mm rail head height above the datum.
for d in [-1,1]:
    x=3.161*d
    block((x,0,-.426),(1.61,1.608,.209),'RunningGear')
    for j in [-1,1]:
        a=x+.373*j
        cylinder((a,-1.193,-.615),(a,1.193,-.615),.084,'Cast',28)
        for s in [-1,1]:
            def disk(radius,y,width,mat,n=40):
                fab.dial(a,s*y,-.615,radius,width,mat,n)
            disk(.325,.86,.153,'RailSteel',64)
            disk(.338,.787,.021,'Steel',64)
            disk(.288,.944,.02,'Black')
            disk(.228,.972,.048,'Cast')
            disk(.178,1.008,.045,'DarkPlate')
            disk(.102,1.052,.094,'Steel')
            disk(.095,1.248,.083,'Cast')
            disk(.061,1.302,.024,'Zinc')
            for k in range(8):
                t=k*pi/4
                fab.dial(a+.071*cos(t),1.3*s,-.615+.071*sin(t),.011,.018,'Black',6)
            for w in [-1,1]:
                block((a+w*.119,1.167*s,-.509),(.049,.137,.246),'RailSteel')
            for pos in [1.127,1.232]:
                pipe([(a+.077*cos(t),s*pos+.077*sin(t),-.388+t*.006) for t in [k*tau/18 for k in range(109)]],.013,'Steel',8)
            beam((a+j*.237,s*1.247,-.541),(a+j*.043,s*1.247,-.231),.052,.054,'Cast')
            for z in [-.399,-.297]:cylinder((a,1.163*s,z),(a,1.163*s,z+.028),.126,'Gasket')
    for s in [-1,1]:
        plaque((x,1.16*s,-.538),X,Z,1.433,.269,.092,.147,'RunningGear')
        plaque((x,1.24*s,-.53),X,Z,.37,.163,.037,.026,'Steel')
        for i in [-1,1]:fab.dial(x+.134*i,1.27*s,-.529,.021,.037,'Zinc',6)
emit('Bogies',0)
save('Coachworks')
