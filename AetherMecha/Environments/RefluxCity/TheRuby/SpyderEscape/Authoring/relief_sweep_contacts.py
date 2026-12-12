"""Intersect the photographed arc with the moving cast's oriented chest, head and limbs."""
import math
from relief_traffic import GROUND,WALL,wall,sweep
from relief_cues import ramp,FEEDERS,CASUALTIES,MECH,DISCHARGE_FRAME
def contacts(rows):
 hits={};reach={}
 # The visible plasma has a hot fringe around the white core. Capsules approximate
 # the broad shoulders, head and planted forelegs of the production quadruped.
 parts=[(0,11,72,42),(-8,49,113,29),(0,35,88,34),(-40,45,66,23),(36,37,75,23),(-54,72,39,23),(43,62,46,23),(0,-22,48,34)]
 for q in range(445*4,478*4):
  f=q/4;t=f/24
  # Same root, pivot and moving aim as the integral forearm in the sequence.
  yaw=math.radians(1.28*math.sin(.83*t));x,y=MECH[0];roll=math.radians(.17*math.sin(.72*t));load=ramp(t,445/24,445/24+.08)*(1-ramp(t,478/24-.12,478/24));pitch=math.radians(.18*load)
  # Unreal Rotator applies local roll and pitch before yaw (X forward, Z up).
  yr=-90*math.cos(roll)+245*math.sin(roll);zr=90*math.sin(roll)+245*math.cos(roll)
  xr=152*math.cos(pitch)-zr*math.sin(pitch);z=152*math.sin(pitch)+zr*math.cos(pitch)
  metal=(x+.9*math.sin(.65*t)+xr*math.cos(yaw)-yr*math.sin(yaw),y+1.8*load+xr*math.sin(yaw)+yr*math.cos(yaw),4+.72*math.sin(.85*t)+z)
  end=sweep(t);dv=[v-u for u,v in zip(metal,end)];ln=math.sqrt(sum(v*v for v in dv));start=[u+172*v/ln for u,v in zip(metal,dv)];d=[v-u for u,v in zip(start,end)];extent=sum(v*v for v in d)
  for i in range(GROUND+WALL):
   if i in FEEDERS and f>CASUALTIES[FEEDERS[i][0]]+FEEDERS[i][1]+87:continue
   if i<GROUND:
    lo=int(f);fraction=f-lo;p=[v+(z-v)*fraction for v,z in zip(rows[lo][i],rows[lo+1][i])]
    p[5]=rows[lo][i][5]+((rows[lo+1][i][5]-rows[lo][i][5]+180)%360-180)*fraction
   else:p=wall(i-GROUND,t)
   theta=math.radians(p[5]);s=abs(p[6]);co,si=math.cos(theta),math.sin(theta)
   for dx,dy,dz,rad in parts:
    v=[p[0]+s*(dx*co-dy*si)-start[0],p[1]+s*(dx*si+dy*co)-start[1],p[2]+s*dz-start[2]]
    extension=ramp(f,DISCHARGE_FRAME-1,DISCHARGE_FRAME+2)
    k=max(0,min(extension,sum(u*z for u,z in zip(v,d))/extent))
    separation=math.sqrt(sum((u-k*z)**2 for u,z in zip(v,d)))-rad*s
    reach[i]=min(separation,reach.get(i,100000))
    if separation<=10.:hits.setdefault(i,math.ceil(f))
 return dict(sorted(hits.items(),key=lambda a:a[1])),reach
if __name__=='__main__':
 from relief_blocking import path_table
 result,reach=contacts(path_table());print(result);print(sorted(reach.items(),key=lambda p:p[1])[:20])
