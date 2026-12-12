"""Kiln Gate cab glazing and driver equipment in train space, in metres."""
from math import cos,sin,pi
def build_cab(g,face,sign,width,cut_depth,body_ring,box,tube,cable,sprung=False):
    def point(depth,y,z):return (face+sign*depth,y,z)
    def between(a,b,r,mat,n=16,r2=None):tube(point(*a),point(*b),r,mat,n,r2)
    def box_at(d,y,z,w,b,h,mat):box(point(d,y,z),(w,b,h),mat)
    # The equator replaces the front bulkhead. The outer collar fits the
    # existing carriage section; no opaque end plate lies behind the dome.
    segments=96;center_z=1.79;radius_y=width*.972;radius_z=1.24
    equator=-cut_depth+.19;depth=1.54 if width<1.2 else 1.72
    def at(theta,phi):
        return point(equator+depth*sin(phi),radius_y*cos(theta)*cos(phi),center_z+radius_z*sin(theta)*cos(phi))
    def surface(verts,material):
        if sign<0:verts=verts[::-1]
        g.curved.add(len(g.faces))
        g.face(verts,material,[(.5+p[1]/(2.03*radius_y),.5+(p[2]-center_z)/(2.03*radius_z)) for p in verts])
    def shell_point(theta):
        # Intersect the ray in the YZ cross section with the last body ring.
        dy,dz=cos(theta),sin(theta)
        for a,b in zip(body_ring,body_ring[1:]+body_ring[:1]):
            y,z=a[1],a[2]-center_z;ey,ez=b[1]-y,b[2]-a[2];den=dy*ez-dz*ey
            if abs(den)<1.e-8:continue
            dist=(y*ez-z*ey)/den;fraction=(y*dz-z*dy)/den
            if dist>0 and -.000001<=fraction<=1.000001:return point(-cut_depth,dist*dy,center_z+dist*dz)
        raise ValueError(theta)
    # Include each exact carriage corner in the collar seam.
    from math import atan2
    angles=sorted(set([round(2*pi*k/segments,7) for k in range(segments)]+[round(atan2(v[2]-center_z,v[1])%(2*pi),7) for v in body_ring]))
    outer=[shell_point(a) for a in angles];rim=[at(a,0.) for a in angles]
    for k in range(len(angles)):
        h=(k+1)%len(angles);surface([outer[k],outer[h],rim[h],rim[k]],'TrainLivery')
    rings=[[at(a,(pi/2)*j/36) for a in angles] for j in range(36)]
    for r0,r1 in zip(rings,rings[1:]):
        for k in range(len(angles)):
            h=(k+1)%len(angles);surface([r0[k],r0[h],r1[h],r1[k]],'Windshield')
    apex=point(equator+depth,0,center_z)
    for k in range(len(angles)):surface([rings[-1][k],rings[-1][(k+1)%len(angles)],apex],'Windshield')
    cable(rim+[rim[0]],.047,'RailSkirt',12)
    bezel=[at(a,.035) for a in angles];cable(bezel+[bezel[0]],.020,'TrainNickel',12)
    for k in range(32):
        a=2*pi*k/32;p=at(a,0.);v=(0,cos(a),sin(a))
        tube(p,(p[0],p[1]+v[1]*.053,p[2]+v[2]*.053),.016,'TrainNickel',10)
    # Keep the projecting headlights on narrow side pods and the coupling below the glass.
    for hand in [-1,1]:
        y=hand*(width+.010)
        between((-cut_depth-.22,y,1.26),(equator+.46,y,1.26),.186,'RailSkirt',32,.208)
        between((equator+.43,y,1.26),(equator+.51,y,1.26),.203,'TrainNickel',36,.191)
        lens=[];uv=[]
        for k in range(40):
            a=sign*2*pi*k/40;lens.append(point(equator+.517,y+.147*cos(a),1.26+.147*sin(a)));uv.append((.5+.5*cos(a),.5+.5*sin(a)))
        g.face(lens,'HeadlampLens' if sign>0 else 'Signal',uv)
        between((equator+.23,y,1.04),(equator+.38,y,1.04),.050,'Amber',18)
        between((-cut_depth-.18,hand*width*.61,.49),(equator+.35,hand*.22,.36),.059,'TrainNickel',12)
    box_at(equator+.27,0,.40,.35,.56,.15,'RailSkirt')
    between((equator+.35,0,.36),(equator+.69,0,.36),.100,'Iron',18)
    # A recessed floor catches the pedals and keeps the driving compartment grounded.
    box_at(-.88,0,.974,1.43,width*1.49,.05,'RailSkirt')
    # Workstation is open between the driver's knees. These grips register to his hands.
    box_at(-1.59,0,1.92,.08,width*1.74,1.64,'CabLining')
    box_at(-1.29,0,1.85,.15,.46,.63,'CabLining')
    box_at(-1.24,0,2.18,.14,.33,.18,'RailSkirt')
    box_at(-1.08,0,1.51,.48,.51,.12,'CabLining')
    # Recessed equipment-bay doors and a padded shoulder cradle break up the rear bulkhead.
    for h in [-1,1]:
        box_at(-1.521,h*width*.50,1.96,.025,width*.42,1.08,'RailSkirt')
        box_at(-1.502,h*width*.50,1.99,.014,width*.39,1.00,'CabLining')
        for k in range(7):
            box_at(-1.485,h*width*.50,2.18+k*.034,.025,width*.25,.012,'Iron')
        for k in [-1,1]:
            box_at(-1.489,h*width*.50+k*width*.155,1.715,.025,.033,.031,'TrainNickel')
        box_at(-1.47,h*width*.50,1.92,.03,.21,.090,'RailSkirt')
        for k in range(4):box_at(-1.45,h*width*.50+(k-1.5)*.039,1.92,.012,.016,.025,'Amber' if k==0 else 'Iron')
        # Canted cheek panels reflect the rail lights inside the pressure shell.
        y=h*width*.80
        g.face([point(-1.51,y,1.28),point(-.34,y,1.42),point(-.56,y,2.46),point(-1.51,y,2.55)],'CabLining')
        for k in range(4):
            between((-1.44+k*.22,y-h*.021,1.53),(-1.50+k*.22,y-h*.021,2.32),.012,'TrainNickel',8)
        box_at(-.74,h*.317,1.62,.53,.155,.105,'RailSkirt')
        between((-.64,h*.304,1.66),(-.585,h*.268,1.844),.022,'Iron',16)
        between((-.625,h*.297,1.712),(-.594,h*.270,1.814),.038,'RailSkirt',20,.029)
        between((-.592,h*.269,1.81),(-.579,h*.264,1.852),.032,'TrainNickel',20)
        between((-.579,h*.264,1.852),(-.572,h*.263,1.858),.019,'Amber',16)
        for k in range(5):
            z=1.70+k*.023
            between((-.64+(z-1.66)*.31,h*(.304-(z-1.66)*.20),z),(-.637+(z-1.66)*.31,h*(.304-(z-1.66)*.20),z+.011),.036,'Cable',12)
        # Pedal face and transverse tread are tilted up towards the boot.
        y=h*.19
        if not (sprung and h==-1):
            ped=[point(-.76,y-.082,1.029),point(-.47,y-.082,1.12),point(-.47,y+.082,1.12),point(-.76,y+.082,1.029)]
            g.face(ped if sign>0 else ped[::-1],'TrainNickel')
            between((-.69,y,1.01),(-.53,y,1.105),.025,'Iron')
            for k in range(5):
                d=-.70+.045*k;z=1.057+.014*k
                between((d,y-.076,z),(d,y+.076,z),.011,'RailSkirt',10)
        for k in range(4):
            box_at(-.59+k*.061,h*.46,1.76,.041,.045,.025,'CabDial' if k!=2 else 'Amber')
        # Two cantilevered HUD combiner plates. Central sightline stays clear.
        y=h*width*.43
        corners=[point(-.38,y-.22,1.89),point(-.38,y+.22,1.89),point(-.475,y+.22,2.14),point(-.475,y-.22,2.14)]
        g.face(corners,'CabHUD' if h>0 else 'CabRoute',[(0,1),(1,1),(1,0),(0,0)])
        cable(corners[:2],.014,'TrainNickel',12)
        between((-.51,y,1.72),(-.385,y,1.895),.026,'Iron')
    for z,mat in [(2.32,'RailSkirt'),(2.35,'CabDial')]:
        box_at(-1.54,0,z,.04,width*.94,.012,mat)
    return equator
def helmet(g,tube,cable):
    # Helmet shell local +X points through the visor. Origin is the mid-eye point.
    def dome(a,b,k=1.):
        return (.166*cos(b)*cos(a)*k-.017,.132*cos(b)*sin(a)*k,.172*sin(b)*k-.011)
    def panel(a,b,c,d,mat,k=1.):
        pts=[dome(a,b,k),dome(c,b,k),dome(c,d,k),dome(a,d,k)]
        g.curved.add(len(g.faces));g.face(pts,mat)
    for j in range(20):
        b=-1.34+j*2.90/20;d=b+2.90/20
        for i in range(56):
            a=-pi+2*pi*i/56;c=a+2*pi/56
            face=(abs((a+c)/2)<1.36 and -.44<(b+d)/2<.47)
            mat='PilotVisor' if face else 'TrainNickel' if (b+d)/2>.69 else 'RailSkirt'
            panel(a,b,c,d,mat,1.018 if face else 1.)
    for b in [-.46,.50]:
        line=[dome(-1.32+k*2.64/36,b,1.025) for k in range(37)]
        cable(line,.006,'RailSkirt',10)
    for h in [-1,1]:
        tube((-.018,h*.128,-.025),(-.018,h*.150,-.025),.060,'RailSkirt',36)
        tube((-.018,h*.149,-.025),(-.018,h*.159,-.025),.045,'TrainNickel',36)
        tube((-.018,h*.159,-.025),(-.018,h*.163,-.025),.021,'CabDial',24)
        cable([dome(h*(.74+k*.040),.26,1.035) for k in range(13)],.0037,'CabDial',8)
        cable([dome(h*1.15,-.26,1.035),dome(h*.89,-.52,1.04),dome(h*.41,-.67,1.04)],.009,'TrainNickel',10)
    for k in [-2,-1,0,1,2]:
        g.face([dome(k*.12+i*.038,b,1.017) for i,b in [(-1,-.70),(1,-.70),(1,-.54),(-1,-.54)]],'Iron')

