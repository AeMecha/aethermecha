"""The runner releases the tin from her animated grip; its rolled edge carries it into the insert."""
import math,json
import unreal as u
from relief_cues import ramp
def build(g):
 mesh,sample,light,intensity,D,local=(g[k] for k in ('mesh','sample','light','intensity','D','local'))
 grip=json.loads((local/'LunchTinGrip.json').read_text())
 def tin(t):
  f=t*24
  if f<=107:
   lo=min(107,max(0,int(f)));a=grip[lo];b=grip[min(lo+1,107)];return (*[p+(q-p)*(f-lo) for p,q in zip(a,b)],0,0,-19+6*math.sin(f*.14))
  x,y,z=grip[-1];d=f-107;theta=-19+6*math.sin(107*.14)
  if d<9:
   k=d/9;return (x+25*k,y+52*k,z+(18-z)*(.17*k+.83*k*k),72*k,0,theta+74*k)
  k=max(0,min(1,(f-116)/20));dist=1-(1-k)**2.3
  tilt=72*(1-ramp(f,122,135))+8*math.sin((f-116)*1.17)*(1-k)
  spin=theta+74+dist*331;ang=math.radians(tilt)
  height=4.0+7.1*abs(math.cos(ang))+12.2*abs(math.sin(ang))
  return (x+25+74*dist,y+52+36*dist,height,tilt,0,spin)
 prop=mesh('Evacuee 16 | dented latch-top lunch tin',D+'/SM_Shift_LunchTin');sample(prop,tin,1)
 x,y,z,*_=tin(136/24)
 ob=light('Market | enamel across the drain',(x+32,y-34,75),(.85,.51,.24),0,186,(x-2,y+4,11))
 intensity(ob,[(0,0),(98,0),(107,41),(116,67),(135,76),(142,39),(150,0),(719,0)])
 return tin
