"""Shared rail centerlines in metres, in the level's coordinates."""
from math import sin,cos,pi,atan2,degrees
def highline(y):
    # Branch off the straight outer line with a continuous tangent at the junction.
    q=max(0.,min(1.,(y-165.)/218.))
    return 65.-104.*(.5-.5*cos(pi*q)), y, -71.9+39.*(.5-.5*cos(pi*q))
def heading(y):
    x0,_,_=highline(y-.1);x1,_,_=highline(y+.1)
    return degrees(atan2(.2,x1-x0))
def gallery(x):
    return x,146.,-23.3

# Arc length in metres lets the coupled cars keep the same spacing on bends.
from bisect import bisect_right
from math import dist,hypot
_ys=list(range(128,401))
_arc=[0.]
for lo,hi in zip(_ys,_ys[1:]):
    _arc.append(_arc[-1]+dist(highline(lo),highline(hi)))
def branch_car(metres):
    i=max(0,min(len(_ys)-2,bisect_right(_arc,metres)-1))
    y=_ys[i]+(metres-_arc[i])/(_arc[i+1]-_arc[i])
    a,b=highline(y-.1),highline(y+.1)
    pitch=degrees(atan2(b[2]-a[2],hypot(b[0]-a[0],b[1]-a[1])))
    return highline(y),heading(y),pitch
