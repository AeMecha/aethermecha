"""Position the two contact performances and follow their body landmarks through the edit."""
import json,math
from pathlib import Path
from relief_cues import IMPACTS,PREDATORS,approach,ramp
root=Path(__file__).resolve().parents[1]/'Source/Relief'
marks={i:json.loads((root/('WatchMarks%d.json'%i)).read_text()) for i in IMPACTS}
marks[1]=json.loads((root/'StruggleMarks.json').read_text())
def mix(a,b,h):return tuple(x+(y-x)*h for x,y in zip(a,b))
def mark(i,k,t):
 rows=marks[i][k];f=min(max(0,t*24),len(rows)-1);lo=int(f);return mix(rows[lo],rows[min(lo+1,len(rows)-1)],f-lo)
def attack(i,t,scale):
 victim=PREDATORS[i];hit=IMPACTS[victim];f=t*24;d=f-hit
 # Each beast crosses the rail from a different side. Claws lead the skull on approach.
 yaw=-36 if victim==0 else 39;ang=math.radians(yaw);dx,dy=-math.sin(ang),math.cos(ang)
 x,y,z=approach(i,t);sx,sy,sz=mark(victim,'shoulder',t)
 forward=62+max(0.,-d)*6.55;lateral=7.5
 target=(sx-dx*forward+lateral*math.cos(ang),sy-dy*forward+lateral*math.sin(ang))
 k=ramp(d,-50,-12);x,y=mix((x,y),target,k)
 pin=ramp(d,13,34);tug=sum(math.exp(-((d-p)/5.5)**2) for p in (36,55,93,132,173))*pin
 if victim==1:
  grab=ramp(d,-5,4)*(1-ramp(d,7,18));drag=ramp(d,12,28)*(1-ramp(d,37,52));pull=ramp(d,24,32)*(1-ramp(d,37,49))
  return (x+dx*(7*grab-9*drag)+5*pull,y+dy*(7*grab-9*drag),4+3*grab,2.5*drag,-2*grab,yaw*k+7*pull-4*grab,scale,scale,scale*(1-.20*pin))
 return (x-dx*4*tug,y-dy*4*tug,4+1.3*tug,0,0,yaw*k+3*math.sin(i+1.6*t)*(1-k),scale,scale,scale*(1-.16*pin))
def clear_lane(i,t,x,y):
 for hunter,victim in PREDATORS.items():
  f=t*24-IMPACTS[victim];sx,sy,_=mark(victim,'hip',t);k=ramp(f,-51,-11)
  if abs(x-sx)<185 and abs(y-sy)<215:x+=(-1 if x<sx else 1)*k*(185-abs(x-sx))*(1-ramp(abs(y-sy),120,215))
 # The rear ranks bunch at the drainage lip while these two break through.
 # Leave room on both sides of the foreground action for the rescue crew and camera.
 compress=ramp(t,19.9,21.5)*(1-ramp(t,26.7,28.7))
 if abs(x)<620:
  limit=667+32*(i%5);y-=max(0,y-limit)*compress
 return x,y
def breach_camera(lo,t,v):
 victim=0 if lo==517 else 1
 shoulder=mark(victim,'shoulder',t);hip=mark(victim,'hip',t)
 f=t*24;delta=f-IMPACTS[victim];origin=mark(victim,'hip',IMPACTS[victim]/24)
 x,y,_=origin
 if lo==517:
  p=(x-223-7*v,y-53+65*v,112+12*v)
  target=mix(hip,shoulder,.61);return p,(target[0]-6,target[1]-29+16*v,108-44*ramp(delta,1,31))
 if lo==587:
  e=mark(1,'eye',t);return (e[0]+24+3*v,e[1]+24-2*v,e[2]+83-3*v),(e[0]-1,e[1]+1,e[2]-1)
 if lo==562:
  fall=ramp(delta,1,18);weight=max(0,(delta-16)/24);j=math.sin(40*weight)*math.exp(-10*weight)
  p=(x+225-22*v+1.6*j,y+112+25*v,145-25*fall+1.7*j);target=mix(hip,mark(victim,'eye',t),.70)
  return p,(target[0]+4,target[1]-9+7*v,111*(1-fall)+(target[2]+5)*fall+1.2*j)
 sx,sy,sz=shoulder
 drive=ramp(f,604,613);settle=ramp(f,613,623);eye=mark(1,'eye',t)
 j=math.sin((f-612)*.9)*math.exp(-max(0,f-612)*.31) if f>=612 else 0.
 return (sx+145-29*drive+3*settle,sy+83-8*drive+1.6*j,80-12*drive+1.5*j),(eye[0]+2+3*settle,eye[1]-3,eye[2]+3+j)
def lights(g):
 light,intensity=g['light'],g['intensity']
 x,y,_=mark(1,'hip',594/24)
 spill=light('Rail breach | broken reflection under the forearm',(x-72,y+33,85),(.36,.54,.66),0,286,(x+5,y,23));spill.light_component.set_lighting_channels(True,True,False)
 intensity(spill,[(0,0),(563,0),(578,179),(589,330),(590,55),(593,135),(601,91),(608,165),(624,0)])
 for i,h in IMPACTS.items():
  s=mark(i,'shoulder',(h+32)/24);x,y,z=s
  for label,p,col,power,beasts in [('watchman shoulder fill',(x-49 if i==0 else x+71,y+25,183),(.68,.55,.42),220,False),('drain return',(x-75,y+75,122),(.29,.50,.58),143,True),('shaft pilot light',(x+81,y-55,105),(1,.16,.055),112,True)]:
   o=light('Rail breach %d | '%i+label,p,col,0,261)
   o.light_component.set_lighting_channels(True,beasts,False);intensity(o,[(0,0),(h-30,0),(h-14,power*.72),(h+10,power),(h+34,power*.71),(h+69,power*.74),(h+95,power*.42),(719,power*.38)])
