"""Bake forward travel, the two civilian overruns and the keepers' contact performances."""
import math
from relief_cues import IMPACTS,PREDATORS,FEEDERS,CASUALTIES,citizen,N,ramp
from relief_breach_stage import attack
from relief_traffic import GROUND,BURN,ground
def feeding(i,f):
 v,lag,bank=FEEDERS[i];h=CASUALTIES[v]+lag
 return h,h+87
def active(i,f):
 return (i not in BURN or f<BURN[i]) and (i not in FEEDERS or f<feeding(i,f)[1])
def raw(i,f):
 scale=.91+.043*(i%5);t=f/24
 if i in PREDATORS:return list(attack(i,t,scale))
 tt=min(f,BURN.get(i,9999))/24;x,y,z=ground(i,tt);yaw=0
 if i in FEEDERS:
  hit,end=feeding(i,f);v,lag,sg=FEEDERS[i];d=f-hit
  # Approach from opposing quarters, then pull the caught runner towards the gutter.
  tx,ty,_=citizen(v,min(f,hit+25)/24);yaw=sg*(49 if lag else 34)
  az=math.radians(yaw);reach=64+max(0,-d)*6.9
  tx+=math.sin(az)*reach+sg*(18 if lag else 4);ty-=math.cos(az)*reach
  w=ramp(d,-34,-10);x+=(tx-x)*w;y+=(ty-y)*w
  pull=ramp(d,8,27);z+=1.6*math.sin(d*.17)*pull;scalez=scale*(1-.14*pull)
 else:scalez=scale
 if y>1780 and i not in FEEDERS:
  # Turn out into the service arcades well upstream of the closing refuge shutter.
  side=1 if ground(i,12)[0]>=0 else -1
  dist=y-1780;r=260.;theta=min(math.pi/2,dist/r);after=max(0.,dist-r*math.pi/2)
  x+=side*(r*(1-math.cos(theta))+after);y=1780+r*math.sin(theta)
 return [x,y,z,0.,0.,yaw,scale,scale,scalez]
def locked(i,f):
 if i in PREDATORS:return f>=IMPACTS[PREDATORS[i]]-18
 if i in FEEDERS:return f>=feeding(i,f)[0]-18
 return i in BURN and f>=BURN[i]-24
def path_table():
 table=[[raw(i,f) for i in range(GROUND)] for f in range(N)]
 # Project crossing trajectories apart over a short time window so the lateral move starts before contact.
 for repeat in range(5):
  correction=[[[0.,0.] for i in range(GROUND)] for f in range(N)]
  for f,rows in enumerate(table):
   for i,p in enumerate(rows):
    if not active(i,f):continue
    for j,q in enumerate(rows[:i]):
     if not active(j,f):continue
     dx,dy=p[0]-q[0],p[1]-q[1];d=math.hypot(dx,dy)
     gap=(96 if i in FEEDERS and j in FEEDERS and FEEDERS[i][0]==FEEDERS[j][0] else 170)-d
     if gap<=0:continue
     a,b=int(not locked(i,f)),int(not locked(j,f))
     if a+b==0:continue
     # Prefer lateral clearance; both beasts keep driving forward.
     side=(1 if dx>=0 else -1);sx=side*max(.62,abs(dx)/max(1,d));sy=.42*dy/max(1,d)
     for k,m in ((i,a),(j,-b)):
      correction[f][k][0]+=m*gap*sx/(a+b);correction[f][k][1]+=m*gap*sy/(a+b)
  for f,rows in enumerate(table):
   for i,p in enumerate(rows):
    if locked(i,f):continue
    mark=IMPACTS[PREDATORS[i]]-18 if i in PREDATORS else feeding(i,f)[0]-18 if i in FEEDERS else BURN.get(i,10000)-24
    free=1-ramp(f,mark-22,mark)
    for axis in range(2):
     p[axis]+=free*sum(correction[min(N-1,max(0,f+off))][i][axis]*w for off,w in ((-8,.10),(-4,.2),(0,.4),(4,.2),(8,.1)))
 # Ease each avoidance shift over both sides of a crossing. Scripted contact marks take priority.
 for i in range(GROUND):
  for axis in (0,1):
   original=[row[i][axis] for row in table];smoothed=original[:]
   for direction in (range(1,N),range(N-2,-1,-1)):
    step=direction.step
    for f in direction:smoothed[f]=smoothed[f-step]+.115*(smoothed[f]-smoothed[f-step])
   for f,row in enumerate(table):
    hit=IMPACTS[PREDATORS[i]]-18 if i in PREDATORS else feeding(i,0)[0]-18 if i in FEEDERS else BURN.get(i,10000)-24
    keep=max(1-ramp(f,0,18),ramp(f,N-21,N-1),ramp(f,hit-18,hit))
    row[i][axis]=original[f]*keep+smoothed[f]*(1-keep)
 for f,rows in enumerate(table):
  for i,p in enumerate(rows):
   if locked(i,f):continue
   a=table[max(0,f-3)][i];b=table[min(N-1,f+3)][i]
   yaw=-math.degrees(math.atan2(b[0]-a[0],b[1]-a[1]))
   mark=IMPACTS[PREDATORS[i]]-18 if i in PREDATORS else feeding(i,f)[0]-18 if i in FEEDERS else BURN.get(i,10000)-24
   p[5]=yaw+((p[5]-yaw+180)%360-180)*ramp(f,mark-14,mark)
 return table
def gait_sections(rows,i,start,end):
 # Match the travelled length of each plant to the cache's authored ground stride.
 phase=(i*3)%16
 for lo in range(start,end,12):
  hi=min(lo+12,end);distance=sum(math.dist(rows[k][i][:2],rows[k+1][i][:2]) for k in range(lo,min(hi,N-1)))
  scale=rows[lo][i][6];rate=distance*24/(max(1,min(hi,N-1)-lo)*235*scale)
  yield lo,hi,phase,rate
  phase=(phase+(hi-lo)*rate)%16
