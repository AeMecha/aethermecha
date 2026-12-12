"""Irregular raiding groups enter from the two service bends and spill across the market."""
import math
import random
from relief_cues import ramp,FEEDERS,CASUALTIES,citizen
WALL=10
BURN={0:448,1:456,4:464}
GROUND=34
rng=random.Random(29317)
routes=[]
for i in range(GROUND):
 origin,clock=rng.choice([(-550,2.4),(291,3.8),(564,6.8),(-278,10.1),(125,13.5),(-465,17.4),(385,20.8)])
 routes.append((max(-765,min(765,origin+rng.uniform(-278,278))),clock+rng.uniform(-2.6,2.6),rng.uniform(150,238),rng.uniform(69,167),rng.uniform(.24,.47),rng.uniform(-3.1,3.1)))
def ground(i,t):
 x0,at,speed,radius,omega,phase=routes[i]
 def side(s):return radius*math.sin(s*omega+phase)+47*math.sin(s*.67+phase*1.8)
 if i in BURN:
  at=BURN[i]/24;x0,y0={0:(-645,565),1:(-402,585),4:(-161,619)}[i]
 elif i in FEEDERS:
  victim,delay,bank=FEEDERS[i];at=(CASUALTIES[victim]+delay)/24
  x0,y0,_=citizen(victim,at);x0+=bank*42;y0-=65
 elif i in (3,6):
  at,y0=(21.92,902) if i==3 else (23.79,1001)
  x0=-240 if i==3 else 165
 else:y0=-320.
 return x0+side(t)-side(at),y0+speed*(t-at),5.
def sweep(t):
 f=t*24
 ids=list(BURN);times=[443,*BURN.values(),478]
 # Park the forearm on the rail outside the sweep as the floor hunters continue past.
 hits=[ground(i,max(443,min(478,f))/24) for i in ids]
 pts=[(hits[0][0]-125,hits[0][1]+1),*((x-7,y+35) for x,y,z in hits),(hits[-1][0]+270,hits[-1][1]+62)]
 j=next((j for j in range(len(times)-1) if f<times[j+1]),len(times)-2)
 v=max(0,min(1,(f-times[j])/(times[j+1]-times[j])));x,y=(a+(b-a)*v for a,b in zip(pts[j],pts[j+1]))
 return x,y,86+5*math.sin((f-445)*.037)
from relief_descent import actor as wall
