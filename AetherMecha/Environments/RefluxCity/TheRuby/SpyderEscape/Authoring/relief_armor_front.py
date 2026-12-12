"""Molded front tiles, inset hardware and a readable shift insignia for the keeper close-ups."""
import math
from math import sin,cos,pi
def dress_front(piece):
    chest='J_Bip_C_UpperChest';lower='J_Bip_C_Chest'
    def patch(name,points,skin,bone,mat,lift=.005):
        # Three radial bevel rings keep both corners and the broad planar face in the light.
        cx=sum(p[0] for p in points)/len(points);cz=sum(p[1] for p in points)/len(points)
        verts=[(cx,skin(cx,cz)-lift,cz)];faces=[];n=len(points)
        for factor,extrude in [(.80,lift),(.945,lift*.93),(.986,lift*.46),(1,0)]:
            for x,z in points:
                xx=cx+(x-cx)*factor;zz=cz+(z-cz)*factor;verts.append((xx,skin(xx,zz)-extrude,zz))
        for j in range(n):
            faces.append((0,1+j,1+(j+1)%n))
            for k in range(3):
                i=1+k*n;h=(j+1)%n;faces.append((i+j,i+h,i+h+n,i+j+n))
        return piece(name,verts,faces,bone,mat,smooth=False)
    def shell(x,z):return -.224+.070*(abs(x)/.175)**1.85+.28*(z-1.325)**2
    def tile(name,points,side,mat='Ceramic',bone=chest,lift=.006,offset=0.):
        pts=[(side*x,z) for x,z in points]
        if side<0:pts.reverse()
        return patch(name,pts,lambda x,z:shell(x,z)-offset,bone,mat,lift)
    def line(name,p,q,half,side,mat,bone=chest,offset=.009):
        x,z=p;xx,zz=q;length=math.hypot(xx-x,zz-z);dx=-(zz-z)*half/length;dz=(xx-x)*half/length
        return tile(name,[(x-dx,z-dz),(xx-dx,zz-dz),(xx+dx,zz+dz),(x+dx,z+dz)],side,mat,bone,.0008,offset)
    for side in (-1,1):
        tile('Clavicle deflector',[(.008,1.392),(.033,1.415),(.122,1.416),(.155,1.393),(.145,1.369),(.049,1.349),(.012,1.360)],side)
        line('Collarbone flash edge',(.043,1.402),(.124,1.402),.00135,side,'Nickel')
        for j in range(3):
            z=1.329-j*.049;w=.151-j*.009;bone=chest if j<2 else lower
            tile('Oblique pectoral guard',[(.012,z+.016),(.047,z+.017),(w-.009,z+.039),(w+.011,z+.018),(w,z-.008),(.048,z-.027),(.011,z-.020)],side,bone=bone)
            line('Chamfer highlight',(.061,z+.014),(w-.019,z+.029),.00095,side,'Nickel',bone)
            for px,pz in [(w-.009,z+.009),(.026,z+.005)]:
                poly=[(px+.0040*cos(i*2*pi/8),pz+.0040*sin(i*2*pi/8)) for i in range(8)]
                tile('Captive torx inset',poly,side,'Gasket',bone,.0012,.0093)
                line('Drive slot',(px-.0015,pz-.0008),(px+.0015,pz+.0008),.00039,side,'Nickel',bone,.0109)
        for k in range(4):
            line('Identification signal',(.058+.010*k,1.377),(.0635+.010*k,1.3785),.0016,side,'Signal' if side>0 and k<2 else 'Gasket')
    tile('Sternum service bridge',[(-.010,1.352),(.010,1.352),(.014,1.329),(.008,1.257),(0,1.245),(-.008,1.257),(-.014,1.329)],1,'Gasket')
    # A stitched ceramic ID insert on the shoulder, laid onto the curved shell with the same rest coordinates.
    tile('Ceramic identification tab',[(.086,1.371),(.122,1.381),(.123,1.396),(.085,1.389)],-1,'Gasket',offset=.009)
    seg=[(0,.007,.005,.007),(.005,.007,.005,0),(.005,0,.005,-.007),(.005,-.007,0,-.007),(0,-.007,0,0),(0,0,0,.007),(0,0,.005,0)]
    for j,idx in enumerate([(0,1,2,3,4,5),(0,1,2,3,5,6)]):
        for k in idx:
            x,z,xx,zz=seg[k];px=.094+j*.009;pz=1.383+j*.002
            line('Engraved shift 09',(px+x,pz+z*.72),(px+xx,pz+zz*.72),.00061,-1,'Rank',offset=.016)

