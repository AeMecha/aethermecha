"""Stepped curtain walls and service cores built in metres using the foundry mesh library."""

def perimeter(cx,cy,w,d,e):
    a,b=w/2,d/2
    return [(cx+x,cy+y) for x,y in [(-a+e,-b),(a-e,-b),(a,-b+e),(a,b-e),(a-e,b),(-a+e,b),(-a,b-e),(-a,-b+e)]]

def waist(cx,cy,w,d,z0,z1,e,skin,w2=None,d2=None):
    low=perimeter(cx,cy,w,d,e)
    high=perimeter(cx,cy,w2 or w,d2 or d,e)
    for i in range(8):
        j=(i+1)%8
        g.face([(*low[i],z0),(*low[j],z0),(*high[j],z1),(*high[i],z1)],skin)
    g.face([(*v,z1) for v in high],'Roof')
    g.face([(*v,z0) for v in reversed(low)],'Stone')

def floorstack(cx,cy,w,d,z,h,cut,skin):
    waist(cx,cy,w,d,z,z+h,cut,skin)
    for i in range(1,int(h/3.05)+1):
        # Split the volume at plant floors, with a real projecting drip and protected duct.
        if i%5==0:
            level=z+3.05*i
            waist(cx,cy,w+.55,d+.55,level-.60,level+.05,cut,'Panel')
            waist(cx,cy,w+.95,d+.95,level-.12,level+.11,cut,'Oxide')
    for xx in (-1,1):
        chamfer((cx+xx*(w/2-cut),cy-d/2-.08,z+h/2),(.30,.55,h),'Paint')

def circular_crown(x,y,z,r):
    for i in range(60):
        a,b=2*pi*i/60,2*pi*(i+1)/60
        def pt(t,ht):return (x+r*cos(t),y+r*.78*sin(t),z+ht)
        tube(pt(a,0),pt(b,0),.18,'Panel',8)
        if i%15 not in (0,1,12):
            tube(pt(a,.25),pt(b,.25),.09,'Arc',8)
        if i%5==0:tube(pt(a,-2.5),pt(a,0),.095,'Paint',8)

def screen_wall(x,y,z,w,h):
    chamfer((x,y+.4,z),(w+.82,1.48,h+.96),'Panel',.18)
    # Right of an approaching observer looking north is west. Print UV follows that sightline.
    g.face([(x-w/2,y-.37,z-h/2),(x+w/2,y-.37,z-h/2),(x+w/2,y-.37,z+h/2),(x-w/2,y-.37,z+h/2)],
           'Vesper',[(1,0),(0,0),(0,1),(1,1)])
    gallery(x,y-1.10,z-h/2-.50,w+1)
    for xx in (-w/2-.76,w/2+.76):
        for j in range(3):
            zz=z-h/2+j*h/3
            cable([(x+xx,y,zz),(x+xx,y+1.55,zz+1.1),(x+xx,y+1.55,zz+h/3)],.14,'Oxide',10)

g=Batch()
# The exchange steps up around an external lift. Two wings have different floor plates.
floorstack(0,0,30,21,0,45.8,3,'GlassA')
floorstack(-3,1.8,24,17.5,45.8,30.5,2.4,'GlassB')
floorstack(-5,3,18,15,76.3,16.0,2.0,'GlassA')
waist(-5,3,19,16,92.3,94.3,2.0,'Panel',17,14)
screen_wall(-2,-12.2,59.7,17.4,28.3)
for x in (-11.2,8.4):
    for z in (48.4,59.7,71.0):tube((x,-11.7,z),(x,-6.65,z+1.35),.30,'Oxide',12)
for z in range(8,85,10):
    gallery(11.9,-5.5,z,5.2)
chamfer((14.0,-1.9,44.3),(3.32,4.7,89),'Shell',.42)
for x in (13.1,14.9):
    tube((x,-4.34,1),(x,-4.34,88.1),.12,'Edge',12)
circular_crown(-5,3,97.4,9.3)
tube((-6,4,93),(-6,4,107),.26,'Paint',12,.10)
g.save('SM_VesperExchange')

g=Batch()
# The inhabited buttress descends through the ward. Its faceted prow is cut back in three terraces.
floorstack(0,0,26.4,18.6,0,36.6,4.5,'GlassB')
floorstack(2.1,1.2,21.6,16.2,36.6,24.4,3.6,'GlassA')
floorstack(4.5,2.4,16.3,13.8,61.0,14.0,3.4,'GlassB')
for x,z,w in [(-9.4,33.4,5.1),(-5.9,58.0,5.8),(3.8,74.1,10.4)]:
    chamfer((x,1.5,z+1.5),(w,9.8,3.1),'Panel',.35)
    for i in range(9):
        box((x-w*.38+i*w*.095,-3.50,z+1.6),(.11,.38,1.8),'Edge')
for i in range(8):
    z=4.4+i*7.1
    gallery(5,-9.72,z,6.5)
    box((5.5,-9.67,z+2.3),(3.1,.38,.14),'Arc' if i in (2,6) else 'Paint')
for y in (.8,1.7):
    cable([(-13.3,y,1),(-13.3,y,32),(-10,y,36.3),(-9.0,y,36.4)],.26,'Oxide',12)
g.save('SM_CisternLeases')

g=Batch()
# A narrower paired return shaft with a crowned industrial beacon and brick machine level.
floorstack(-4,0,11.8,14.6,0,72.3,2.2,'GlassA')
floorstack(6,2.5,8.0,11.4,0,55,1.6,'GlassB')
for z in (15,34,51):
    chamfer((2.8,1,z),(6.2,5,2.50),'Shell')
    gallery(2.8,-1.8,z-.37,5.9)
for z in (63,66.2,69.4):
    waist(-4,0,13.3,16.1,z,z+.42,2.5,'Panel')
    box((-4,-7.99,z+.46),(7.6,.13,.27),'Warning')
for x,z in ((-6.2,80),(-2,75.2)):
    drum(x,1.4,72,1.35,z-72)
g.save('SM_TwinReturn')

# River-level service railway. Tie spacing and crossfall follow the actual curve.
def path(y):
    return -24.0+2.5*sin(y/30.)+14.*sin(y/64.), -4.+.025*y
g=Batch()
def trackpoint(x,lateral,up):
    y,z=path(x)
    deriv=2.5/30*cos(x/30)+14./64*cos(x/64)
    norm=math.hypot(1,deriv)
    return x-lateral*deriv/norm,y+lateral/norm,z+up
for j in range(88):
    x=-132+j*3.
    for a,b,h,mat in [(-2.2,2.2,-.28,'Roof'),(-2.33,-2.06,.08,'Panel'),(2.06,2.33,.08,'Panel')]:
        pts=[trackpoint(xx,l,h+zz) for zz in (-.54,0) for xx,l in ((x,a),(x+3.,a),(x+3.,b),(x,b))]
        for indices in ((4,5,6,7),(3,2,1,0),(0,1,5,4),(2,3,7,6)):g.face([pts[k] for k in indices],mat)
    for side in (-1,1):
        tube(trackpoint(x,side*.82,.01),trackpoint(x+3,side*.82,.01),.07,'Edge',6)
        tube(trackpoint(x,side*2.29,-1.33),trackpoint(x+3,side*2.29,-1.33),.14,'Paint',8)
        tube(trackpoint(x,side*2.29,-1.32),trackpoint(x+3,side*2.29,-.50),.085,'Oxide',8)
        if j%3!=1:
            tube(trackpoint(x+.3,side*2.29,.15),trackpoint(x+2.4,side*2.29,.15),.052,'Arc',8)
    if j%8==4:
        X,Y,Z=trackpoint(x,0,-1.20)
        chamfer((X,Y,Z-21),(1.68,2.9,42),'Concrete',.18)
        chamfer((X,Y,Z-.2),(2.2,4.9,.72),'Concrete')
        for side in (-1,1):tube((X,Y+side*.8,Z-3.5),(X,Y+2.2*side,Z-.35),.22,'Paint',10)
g.save('SM_ReturnViaduct')

# Lower ward: staggered blocks cut into the rock base, divided by real service alleys.
g=Batch()
for j,(x,y,w,h,deep) in enumerate([(-22,2.5,15.8,16.4,11.2),(-4,-1,17.9,24.2,13.3),(13,4,13.4,20.0,10.5),(25,8,9.5,27.2,9.0)]):
    chamfer((x,y,-12),(w+.4,deep+.4,24.5),'Stone',.28)
    waist(x,y,w,deep,0,h,1.05,'GlassB')
    for k in range(4,int(h),4):
        chamfer((x,y-deep/2-.36,k),(w-.9,1.45,.3),'Concrete')
        if k%8==0:rail(x-w*.43,x+w*.43,y-deep/2-.96,k+.15)
    for side in (-1,1):
        tube((x+w*.46*side,y-deep/2-.24,0),(x+w*.46*side,y-deep/2-.24,h+.4),.16,'Oxide',10)
    waist(x,y,w+.5,deep+.5,h,h+.35,1.1,'Concrete')
    chamfer((x+w*.17,y+.4,h+1.2),(w*.49,deep*.54,2.3),'Shell',.18)
    for k in range(10):box((x+w*.17-2.+k*.44,y+.4-deep*.27-.06,h+1.36),(.13,.17,1.29),'Paint')
    for xx in (-1.6,1.6):
        tube((x+xx,y-2,h+.35),(x+xx,y-2,h+2.1),.45,'Oxide',16)
        tube((x+xx,y-2,h+2.1),(x+xx,y-2,h+2.25),.58,'Panel',16)
g.save('SM_LeaseSteps')

# A civic pressure display, bolted to a machine hall instead of mounted on separate poles.
g=Batch()
chamfer((0,1.4,0),(11.9,2.8,7.3),'Panel',.24)
w,h=10.85,6.45
g.face([(-w/2,-.04,-h/2),(w/2,-.04,-h/2),(w/2,-.04,h/2),(-w/2,-.04,h/2)],'Dial',[(1,0),(0,0),(0,1),(1,1)])
gallery(0,-1.0,-3.66,12.0)
for xx in (-4.7,0,4.7):
    for zz in (-2.5,2.5):tube((xx,1.8,zz),(xx,4.0,zz+.23),.27,'Oxide',12)
g.save('SM_PressureBoard')
