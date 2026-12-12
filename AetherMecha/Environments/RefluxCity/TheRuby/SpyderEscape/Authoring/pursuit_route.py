"""The mill bypass in centimetres. The distance clock drives steering, foot plants and cameras."""
import math
from bisect import bisect_right
from itertools import accumulate
FPS=24
N=972
SCRAPE_FRAME=547
STRIDE=208.
# Acceleration and braking marks follow the bass entries and breaks in Alien World FX.
CADENCE=[(-8,1.79),(0,1.79),(.84,1.89),(2.35,1.75),(3.6,1.61),(5.42,1.68),(7.48,1.65),(10,1.74),(13.4,1.54),(15.03,1.77),(18.6,1.51),(21.90,1.78),(23.59,1.91),(26.3,1.67),(29.0,1.85),(33.3,1.58),(36.12,1.95),(43,1.88)]
def primitive(t):
    if t<CADENCE[0][0]:return (t-CADENCE[0][0])*CADENCE[0][1]
    area=0.
    for (a,aa),(b,bb) in zip(CADENCE,CADENCE[1:]):
        d=min(b,t)-a;q=d/(b-a)
        area+=aa*d+(bb-aa)*(b-a)*(q**3-.5*q**4)
        if t<=b:return area
    return area+(t-CADENCE[-1][0])*CADENCE[-1][1]
# Anchor to the surveyed first junction. The cold open now starts farther
# up the entry bore at running speed; subsequent junctions stay on their marks.
def phase(t):return primitive(t)-primitive(7.48)+7.85
def distance(t):return STRIDE*phase(t)
# Tangent arcs keep the saddle, hoof marks, pursuers and rails in one coordinate system.
RADIUS=405.
segments=[];junctions=[];origin=(0.,-940.);h=0.;cursor=0.
def axes(angle):return (math.sin(angle),math.cos(angle)),(math.cos(angle),-math.sin(angle))
def delta(p,v,k):return tuple(a+b*k for a,b in zip(p,v))
def straight(length):
    global origin,cursor
    segments.append((cursor,length,origin,h,0));origin=delta(origin,axes(h)[0],length);cursor+=length
for sec,turn in [(8.95,1),(16.85,-1),(25.40,-1),(34.0,1)]:
    arc=math.pi*.5*RADIUS
    straight(distance(sec)-.5*arc-cursor)
    f,r=axes(h);corner=delta(origin,f,RADIUS);junctions.append((corner,h,turn,cursor))
    segments.append((cursor,arc,origin,h,turn))
    origin=delta(corner,r,turn*RADIUS);h+=turn*math.pi/2;cursor+=arc
straight(distance(N/FPS)+2400-cursor)
starts=[s[0] for s in segments]
def path(s,side=0):
    lo,length,p,angle,k=segments[max(0,bisect_right(starts,s)-1)];v=s-lo;f,r=axes(angle)
    if k:
        theta=v/RADIUS
        p=delta(delta(p,f,RADIUS*math.sin(theta)),r,k*RADIUS*(1-math.cos(theta)))
        angle+=k*theta
    else:p=delta(p,f,v)
    return (*delta(p,axes(angle)[1],side),angle)
def runner(f):
    t=f/FPS;s=distance(t);lane=6.*math.sin(s*.0013)
    return path(s,lane),s
def bend(s):
    return (path(s+65)[2]-path(s-65)[2])*RADIUS/130

