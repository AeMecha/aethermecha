"""Carve three inhabited floor-to-vault columns into the existing pendant formations."""
from pathlib import Path
from mathutils import noise,Vector
root=Path(__file__).resolve().parents[1]
shared=(root.parent/'DreamsTunnel/Authoring/tunnel.py').read_text()
exec(shared[:shared.index('def arch(')])
out=root/'Source'
cavern=Path(__file__).with_name('cavern.py').read_text()
exec(cavern[cavern.index('def field('):cavern.index('class Surface:')],globals())
def build(name,x,y,pendant,radius,phase,levels):
    global g
    g=Batch()
    # These are the XY centres of the principal ceiling pendants in cavern.py.
    # Carry the upper neck several metres into their mineral mass.
    tip=ceiling(x,y)+6.-pendant;top=tip+.68*pendant;bottom=-182.
    def section(z,a):
        h=(z-bottom)/(top-bottom)
        neck=radius*(.40+.76*(1.-h)**2+.23*math.exp(-((h-.61)/.16)**2))
        flutes=1.+.14*sin(5*a+phase+h)+.077*sin(9*a-.7*h)+.038*sin(13*a+2*h)
        shelf=.24*sin(z*.45+2*a)+.15*sin(z*.83+4*a)
        r=neck*flutes+shelf
        bend=(1.-h);return x+3.1*bend*sin(4.1*h+phase),y+2.4*bend*cos(3.6*h+phase),r
    def surf(z,a,offset=0):
        cx,cy,r=section(z,a);return (cx+(r+offset)*cos(a),cy+(.88*r+offset)*sin(a),z)
    prev=None
    for j in range(121):
        z=bottom+(top-bottom)*j/120
        row=[surf(z,k*2*pi/64) for k in range(64)]
        if prev:
            for k in range(64):
                g.face([prev[k-1],prev[k],row[k],row[k-1]],'Flowstone')
        prev=row
    def strip(z,bottom_off,top_off,h,a,span,mat):
        for j in range(24):
            s=a+span*j/24;e=a+span*(j+1)/24
            g.face([surf(z,s,bottom_off),surf(z,e,bottom_off),surf(z+h,e,top_off),surf(z+h,s,top_off)],mat)
    for i,(z,wing) in enumerate(levels):
        start=-2.50+.27*sin(i+phase);width=wing
        # Each gallery grows from the core: a haunched stone corbel, recessed
        # glazed facade and aged metal lip, ending in exposed ribs at both ends.
        strip(z-2.1,-.4,1.5,2.1,start,width,'CliffMasonry')
        strip(z,1.5,1.38,.32,start,width,'RailOxide')
        strip(z+.31,.49,.48,2.55,start+.09,width-.18,'TenementBrick')
        strip(z+2.85,1.32,1.26,.44,start+.045,width-.09,'CliffMasonry')
        strip(z+3.28,1.26,-.37,.72,start+.045,width-.09,'CliffMasonry')
        n=max(4,round(radius*width/2.6))
        for k in range(n):
            a=start+.14+(width-.28)*(k+.13)/n;b=start+.14+(width-.28)*(k+.83)/n
            window='SleepGlass' if (k*3+i)%6 in (0,1) else ('ShopGlass' if i==1 or (k+i)%9==2 else 'RoomGlass')
            corners=[surf(z+.94,a,.64),surf(z+.94,b,.64),surf(z+2.36,b,.64),surf(z+2.36,a,.64)]
            g.face(corners,window)
            # Sills, jambs and partly lowered shutters recess the glazing into the mineral wall.
            for theta in (a,b):tube(surf(z+.91,theta,.74),surf(z+2.40,theta,.74),.075,'RailOxide',8)
            for l in range((k+2*i)%4):
                zz=z+2.27-l*.153
                g.face([surf(zz,a,.69),surf(zz,b,.69),surf(zz+.125,b,.74),surf(zz+.125,a,.74)],'CliffMasonry')
            if k%2==0:tube(surf(z+.94,(a+b)*.5,.67),surf(z+2.36,(a+b)*.5,.67),.055,'Iron',6)
            if k%3==0:
                tube(surf(z+.4,a,1.43),surf(z+1.34,a,1.45),.063,'Oxide',7)
                tube(surf(z+1.36,a,1.45),surf(z+1.36,b,1.45),.061,'Iron',6)
        # Mains disappear through drilled sockets into the solid buttress.
        if i+1<len(levels):
            upper=levels[i+1][0]; a=start+.17
            cable([surf(z+2.7,a,.99),surf(z+3.5,a,1.52),surf((z+upper)/2,a,1.06),surf(upper+.7,a,.87)],.17,'Brass',12)
    # Ribs share the face of the rock and grow out over the balcony lips.
    for rib,bearing in enumerate((-2.28,-1.52,-.70)):
        last=None
        for j in range(181):
            z=bottom+(top-bottom)*j/180;h=j/180
            center=bearing+.13*sin(5.7*h+phase+rib)+.034*sin(19*h+phase)
            width=.16+.06*cos(9*h+rib)+.055*(1-h)
            prominence=(1.65+.58*cos(11*h+rib)+.27*sin(21*h+phase))*sin(pi*h)**.48
            row=[]
            for k in range(13):
                v=(k-6)/6;bulge=max(0,1-v*v)**1.55
                row.append(surf(z,center+width*v,-.26+bulge*prominence*(1+.07*sin(6*v+z*.15))))
            if last:
                for k in range(12):g.face([last[k],last[k+1],row[k+1],row[k]],'Flowstone')
            last=row
    g.save('SM_KG_'+name)
build('LanternTenements',-55,104,86,12.6,.8,[(-76,2.2),(-68,1.95),(-57,2.42),(-48,2.1),(-36,2.45),(-29,1.78),(-20,1.95),(-12,1.52),(-4,1.78)])
build('LiftCloister',70,170,91,14.1,2.9,[(-78,2.7),(-66,2.),(-57,2.7),(-45,2.12),(-35,2.85),(-25,1.95),(-14,2.20),(-5,1.72),(5,1.85)])
build('KilnArchive',-110,205,111,15.6,4.1,[(-71,2.6),(-60,2.88),(-49,2.75),(-38,2.45),(-30,2.7),(-22,2.03),(-12,2.48),(-4,1.75),(3,2.22)])
