"""The stump socket, restored industrial forearm and load share a single set of marks."""
from math import sin, cos, radians, exp
CONTACT=405
def ramp(t,lo,hi):
    u=min(1.,max(0.,(t-lo)/(hi-lo)));return u*u*(3.-2.*u)
def timing(f,points):
    v=points[0][1]
    for (a,x),(b,y) in zip(points,points[1:]):
        v+=(y-x)*ramp(f,a,b)
    return v
def angles(unit,f):
    sign=1. if unit==2 else -1.
    beats=[(340,0.,0.,.19),(352,0.,0.,.19),(362,13.,-15.,.06),(369,7.,-11.,.15),
           (374,9.,-10.,.76),(381,41.,-3.,.97),(390,110.,31.,.99),(394,114.,33.,.99),
           (398,90.,20.,.95),(403,3.,-23.,.11),(405,-7.,-28.,.20),(409,1.,-21.,.10),
           (415,15.,-11.,.16),(423,0.,0.,.19)]
    def component(j):return timing(f,[(b[0],b[j]) for b in beats])
    if unit==2:
        angle=23.+component(1);yaw=sign*(13.+component(2));grip=component(3)
        blow=ramp(f,704,727)-1.7*ramp(f,727,735)+.7*ramp(f,735,752)
        angle+=58.*blow;yaw-=52.*blow;grip+=.43*ramp(f,705,726)*(1-ramp(f,736,751))
        # In the last exterior the operator braces the free fist against the attack.
        guard=ramp(f,806,830)-ramp(f,850,870)
        angle+=29.*guard;yaw-=34.*guard;grip+=.47*guard
    else:
        strike=.56*ramp(f,485,516)-1.08*ramp(f,517,539)+.52*ramp(f,542,566)
        strike+=.70*ramp(f,353,372)-1.3*ramp(f,372,382)+.6*ramp(f,382,394)
        angle=24.+58*strike;yaw=sign*(12.-57*strike);grip=.32+.49*abs(strike)
    return angle,yaw,grip
def rotate(xyz,pitch,yaw):
    p=radians(-pitch);y=radians(yaw);x,b,c=xyz
    yy=cos(p)*b-sin(p)*c;zz=sin(p)*b+cos(p)*c
    return (cos(y)*x-sin(y)*yy,sin(y)*x+cos(y)*yy,zz)
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def rig(unit,f):
    sign=1 if unit==2 else -1
    el=(sign*152.,-90.,245.)
    p,y,g=angles(unit,f)
    wrist=add(el,rotate((0.,0.,-74.4),p,y))
    # The load rides inside the opposed fingers and thumb, beneath the palm.
    hand_pitch=p*.69+7.
    grab=add(wrist,rotate((-sign*11.,-2.,-33.),hand_pitch,y))
    return el,wrist,grab,p,y,hand_pitch,g

