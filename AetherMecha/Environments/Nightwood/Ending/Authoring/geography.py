"""Shore positions and the editorial clock, in Unreal centimeters."""
from pathlib import Path
import json, math, sys
from bisect import bisect_left
from itertools import accumulate
from math import sin, cos, radians, degrees, atan2, sqrt
ROOT=Path(__file__).resolve().parents[1]
NW=ROOT.parent
SETS=NW.parent
sys.path.insert(0,str(SETS/'BeachNight/Authoring'))
from coast import height,shore
timing=json.loads((NW/'Source/timing.json').read_text())
N=math.ceil(24*timing['duration'])
def mark(t):return round(24*min(timing['beats'],key=lambda b:abs(b-t)))
# Camera changes follow arrivals in the original performance.
editorial=[(0,'gladeopen'),(10,'gladedance'),(18,'shorematch'),(29,'profile'),(40,'feet'),(50,'threequarter'),(61,'plants'),(66,'shelllife'),(72,'gladeturn'),(83,'gladehands'),(94,'profile'),(108,'threequarter'),(119,'birds'),(130,'face'),(137,'surfbridge'),(141,'waterwide'),(153,'waterface'),(165,'waterlow'),(172,'watertouch'),(178,'waterfull'),(191,'waterface'),(204,'watertop'),(217,'cliffwide'),(230,'cliffface'),(241,'offshoreshelf'),(254,'cliffside'),(262,'archwide'),(266,'floodwide'),(279,'cliffface'),(293,'returnwide'),(304,'returnface'),(315,'moonwalk'),(326,'returnface'),(337,'meadowwide'),(346,'moonsky')]
shots=[(0 if i==0 else 254*24 if name=='cliffside' else mark(t),name) for i,(t,name) in enumerate(editorial)]
FLOAT=mark(141);CLIFF=mark(217);RETURN=mark(293)
GROVES=[(0,mark(18)),(mark(72),mark(94))]
SEAMS=(mark(18),mark(72),mark(94),FLOAT,CLIFF,RETURN)
GROVE_X,GROVE_Y,GROVE_Z=200000.,-220000.,2800.
def grove(f):return any(a<=f<b for a,b in GROVES)
def strand(y):return shore(-y)
def ground(x,y):return height(x,-y)
def cliff_z(x,y):return 515+.021*(x-160)+.015*(y-3110)+2.5*sin(x*.014+y*.009)
def wave(x,y,t):
 d=x-strand(y)
 return 5.5*sin(.043*d-.86*t+.9*sin(-.006*y+t*.12))+2.9*sin(.027*d-.65*t-.01*y)+1.15*sin(.094*d-.019*y-1.24*t)
# The recorded leg solve comes with a planted-foot root path. Transfer its arc length
# onto the tide line so the beach does not slide underneath the stance foot.
donor=json.loads((SETS/'DistantSoulTakeTwo/Source/Lhaeira.json').read_text())
stride=json.loads((SETS/'DistantSoul/Source/speeds.json').read_text())['Lhaeira']
lengths=[0.,*accumulate(math.dist(a[:2],b[:2]) for a,b in zip(donor,donor[1:]))]
def donor_distance(source_t):
 f=min(len(lengths)-1,max(0,source_t*24/stride));j=int(f)
 return lengths[j]+(lengths[min(j+1,len(lengths)-1)]-lengths[j])*(f-j)
def progress(t):
 # Continuous, unhurried forward travel. The lyrical phrasing changes tempo gently.
 return 34.0*t+3.2*sin(t*.18)+1.7*sin(t*.32+.3)
shore_y=range(-6100,2501);shore_arc=[0.,*accumulate(math.hypot(1,strand(y+1)-strand(y)) for y in range(-6100,2500))]
def walk(t):
 # The two forest cutaways give us clean geographical edits along the same beach.
 if t<72:d=progress(t)-progress(18)+3160.
 else:d=progress(t)-progress(94)+3850.
 j=max(1,min(len(shore_y)-1,bisect_left(shore_arc,d)));y=shore_y[j-1]+(d-shore_arc[j-1])/(shore_arc[j]-shore_arc[j-1])
 x=strand(y)+81;return x,y,ground(x,y),degrees(atan2(-(strand(y+1)-strand(y)),1))
def current(t):
 return -1090+36*sin(t*.054),680+36*cos(t*.063)
# The last heel contact lands on "yet". Ease the body into double support while
# the song, facial performance, groom and environment continue on their own clocks.
LAST_HEEL=345.08
def settled_time(t):
 start,end=LAST_HEEL-.54,LAST_HEEL+.62
 if t<=start:return t
 u=min(1.,(t-start)/(end-start))
 return start+(end-start)*(u-u**3+.5*u**4)
def retreat(t):
 dt=settled_time(t)-RETURN/24;distance=(progress(dt)-progress(0))*.76
 x=435+distance*.891;y=4275+distance*.454
 return x,y,ground(x,y),-63.
def body(f):
 t=f/24
 if grove(f):
  return GROVE_X,GROVE_Y,GROVE_Z-.5,-15,0,0
 if f<FLOAT:return (*walk(t),0,0)
 if f<CLIFF:
  x,y=current(t)
  # Feet and shoulders skim the same wave; the nose stays above water.
  tilt=-87.8+1.1*sin(t*.35)
  return x,y,wave(x+34,y-89,t)*.54+1.5,18+2.5*sin(t*.09),tilt,1.7*sin(t*.36)
 if f<RETURN:
  x,y=-430,3110
  return x,y,cliff_z(x,y),66.,0,0
 return (*retreat(t),0,0)
def pose_mode(f):return 'float' if FLOAT<=f<CLIFF else 'cliff' if CLIFF<=f<RETURN else 'walk'
