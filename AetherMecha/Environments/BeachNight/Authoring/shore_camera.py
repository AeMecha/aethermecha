"""The camera route in centimetres. Positive y follows the beach and positive x leads inland."""
from math import sin, cos, radians, dist, exp
from coast import shore, height
from flight import location

JAY=(22.8,1.6)
NEOMA=(-36.8,-3.6)
SHOTS=((0,162,'01 | Between the sea oats'),(162,318,'02 | Along the breakers'),(318,2112,'03 | Faces to the horizon'))
def eased(x):
    x=min(max(x,0.),1.)
    return x*x*x*(10.+x*(6.*x-15.))
def blend(a,b,k):return a+(b-a)*k
def mix(a,b,k):return tuple(blend(x,y,k) for x,y in zip(a,b))
def travel(t,start,end):return eased((t-start)/(end-start))
def approach_focus(p,target,eye):
    return sum((v-u)*(a-u) for v,u,a in zip(eye,p,target))/dist(p,target)
def seaside_camera(shot,t):
    if shot==0:
        # Travel between the seed heads, then clear the seaward lip of the foredune.
        u=t/(162./24.)
        x=blend(704.,286.,u);y=blend(-502.,-388.,u)+23.*sin(u*3.14159)
        z=height(x,y)+blend(47.,94.,eased(u))
        p=(x,y,z)
        target=(x-1050.,y-195.+35.*u,z-132.+28.*u)
        return p,target,32.+2.*u,blend(185.,1500.,travel(t,.8,5.6)),4.5
    if shot==1:
        # A low lateral move follows the crests. A little lift reveals the bend in the sand.
        u=(t-162./24.)/6.5
        y=blend(-1020.,-554.,u)
        p=(shore(y)-blend(220.,100.,eased(u)),y,blend(25.,64.,eased(u)))
        along=y+870.
        target=(shore(along)-291.,along,p[2]-92.+54.*eased(u))
        return p,target,35.+2.*u,blend(500.,1350.,eased(u)),7.1

    # The same camera makes the approach, passes on the water side, and settles behind both shoulders.
    push=travel(t,12.,20.3)
    turn=travel(t,18.85,34.65)
    follow=travel(t,44.,56.2)
    rad=blend(567.,264.,push)+turn*124.
    bearing=radians(blend(-39.,-155.,turn))
    p=(rad*sin(bearing),rad*cos(bearing),blend(95.,91.,push)+turn*33.+18.*sin(3.14159*turn))
    settle=travel(t,31.3,44.)
    p=(p[0]+14.*settle,p[1]+21.*settle,p[2]-3.2*settle)
    p=mix(p,(-86.,-72.,272.),follow)
    sky_t=max(0.,t-53.5)
    flight=5.4e6*(sky_t-3.2*(1.-exp(-sky_t/3.2)))/31.3
    az=-.258;el=radians(47.5)
    axis=(sin(az)*cos(el),cos(az)*cos(el),sin(el))
    p=tuple(v+axis[j]*flight for j,v in enumerate(p))

    target=(-7.,-1.,blend(66.,78.5,push)-12.*turn)
    close_lens=blend(47.,64.,push)
    # Ease the gaze up to their sightline once the back of the nearer shoulder enters frame.
    reveal=travel(t,25.6,35.2)
    heading=blend(.345,.328,settle)
    direction=(heading,1.,blend(.015,.021,settle))
    point=location(max(44.,t-.32))
    orbital=tuple((point[j]-p[j])/(point[1]-p[1]) for j in range(3))
    direction=mix(direction,orbital,travel(t,44.,48.35))
    sky_target=tuple(p[j]+2000.*direction[j] for j in range(3))
    # Blend normalized sightlines. Interpolating near and far aim points directly creates a whip pan.
    close_ray=tuple((v-u)/dist(p,target) for v,u in zip(target,p))
    far_ray=tuple((v-u)/dist(p,sky_target) for v,u in zip(sky_target,p))
    final_ray=mix(close_ray,far_ray,reveal)
    target=tuple(v+1000.*d for v,d in zip(p,final_ray))
    mm=blend(close_lens,31.8,travel(t,22.0,34.8))+1.1*settle+16.3*travel(t,44.7,54.7)+25.*(sky_t-2.7*(1.-exp(-sky_t/2.7)))/31.8
    near=approach_focus(p,target,(NEOMA[0]-2.8,NEOMA[1]+5.8,76.3))
    far=approach_focus(p,target,(JAY[0]-3.7,JAY[1]+7.6,84.2))
    eye=blend(near,far,travel(t,19.7,24.8))
    # Focusing in inverse distance keeps the distant orb from snapping into focus.
    infinity=travel(t,27.,36.5)
    focus=1./((1.-infinity)/max(30.,eye)+infinity/300000.)
    return p,target,mm,focus,blend(3.1,8.,travel(t,24.,35.8))
