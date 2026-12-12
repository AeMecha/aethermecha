"""Surface path for the ten wall performances. Distances and anchors use exchange centimetres."""
import math
from math import sin,cos,pi
OFFSETS=(3,9,40,24,16,0,-8,13,-17,-10)
END=198
BAYS=(-1209,-829,-283,259,827)
def location(d):
 # A low, rounded shoulder path lets the front claws find the floor while the rear claws still hold the wall.
 r=88.;start=-92.;end=start+r*pi/2
 if d<=start:return (-5.,0.,4.-d),(0.,0.,-1.),(-1.,0.,0.)
 if d<=end:
  a=(d-start)/r
  return (-5-r*(1-cos(a)),0.,96-r*sin(a)),(-sin(a),0.,-cos(a)),(-cos(a),0.,sin(a))
 flat=55.;k=d-end
 if k<flat:return (-5-r-k,0.,8.),(-1.,0.,0.),(0.,0.,1.)
 a=min(pi/2,(k-flat)/70);after=max(0.,k-flat-70*pi/2)
 return (-5-r-flat-70*sin(a),70*(1-cos(a))+after,8.),(-cos(a),sin(a),0.),(0.,0.,1.)
def distance(frame):return -505.+max(0.,frame)*(108./24)
def actor(i,t):
 frame=24*t+OFFSETS[i]
 # The floor stride carries the crawler onward from its last planted claw.
 (x,y,z),_,_=location(distance(frame));side=1 if i%2 else -1
 x=side*(1049+x);y=BAYS[i//2]+(106 if side>0 else 0)+y;yaw=0.
 if y>1790:
  distance_out=y-1790;r=185.;theta=min(pi/2,distance_out/r)
  x+=side*(r*(1-cos(theta))+max(0.,distance_out-r*pi/2));y=1790+r*sin(theta);yaw=-side*math.degrees(theta)
 return x,y,z,0,0,yaw,side,1,1
