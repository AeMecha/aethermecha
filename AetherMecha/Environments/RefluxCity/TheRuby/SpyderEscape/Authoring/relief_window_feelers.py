"""The four cache strands meet a sealed pane. Their anchored roots stay in the gums."""
from pathlib import Path
import math,sys,numpy as np
here=Path(__file__).resolve().parent
lib=here/'pursuit_caches.py'
env={'__file__':str(lib)}
exec(lib.read_text().split('def unit(')[0],env)
env['src']=here.parent/'Source/Relief'
sys.path.insert(0,str(here.parent.parent/'SpyderTunnel/Authoring'))
from crimstalker_fangs import tube,faces
def ease(f,a,b):
 v=np.clip((f-a)/(b-a),0.,1.);return v*v*(3-2*v)
def sample(f):
 near=ease(f,1120,1167)*(1-.88*ease(f,1308,1349))
 roll,pitch,yaw=np.deg2rad([-4+3*near,2-7*near,170-11*ease(f,1144,1172)])
 sy,cy=math.sin(yaw),math.cos(yaw);sp,cp=math.sin(pitch),math.cos(pitch);sr,cr=math.sin(roll),math.cos(roll)
 ax=cp*sy;ay=sr*sp*sy+cr*cy;az=-(cr*sp*sy-sr*cy)
 strands=[];s=np.linspace(0,1,39)
 for j in range(4):
  side=(-1,1)[j//2];outer=j%2;k=ease(f,1142+j*2,1171+j*3)*(1-ease(f,1307+j,1348))
  x=side*(10.7+2.65*outer+(3.5+5.0*k)*np.sin(s*np.pi*.87)+(3.8+1.2*np.sin(f*.069+j))*k*s*s)
  z=-2.4-(15.8-4*outer)*s-(3.4*k)*np.sin(s*np.pi)+(2.8+1.55*np.sin(f*.079+j-s*3))*s*s*k
  y=12.8-4.4*outer+(15.7-2.8*outer+8*k)*np.sin(s*np.pi*.54)
  # Convert the wired-glass plane to the skull's animated space. The polished tips
  # lay over sideways as their travel is exhausted. Allow for actual strand radius.
  r=.065+1.60*(1-s)**.82
  limit=((3830.15-(3880-31*near))/.91-ax*x-az*z+r)/ay
  y=-np.logaddexp(-y/.47,-limit/.47)*.47
  strands.append(tube(np.c_[x,y,z],r[:,None],14))
 return np.concatenate(strands)
env['abc']('GC_InspectionFeelers',[sample(1078+f) for f in range(0,293,2)],faces(39,14),step=2)
print('WINDOW PERFORMANCE SAVED')
