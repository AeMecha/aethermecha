"""Shared prop and wrist marks on the bar set, in centimetres and 24 fps frames."""
import math
from functools import lru_cache
import numpy as np

def ease(start,end,frame):
    t=np.clip((frame-start)/(end-start),0.,1.)
    return t*t*(3.-2.*t)

RAIL_Z=128.55  # The black service slab tops out at 128.50 cm.

def glass_at(f):
    t=np.clip((f-208)/27.,0.,1.)
    slide=(1-(1-t)**2)*ease(0,.19,t)
    y=1169-27*ease(124,134,f)-109.5*slide
    z=102+(RAIL_Z-102)*ease(112,125,f)+1.8*math.sin(math.pi*ease(118,134,f))+4*ease(240,258,f)
    return np.array([-17+1.5*slide,y,z])

FLOW_START=134.3
FLOW_END=164.8
def bottle_pose(f):
    approach=ease(117,132.8,f);retire=ease(165.0,191,f)
    service=np.array([-10.95,1144.98,RAIL_Z+15.45])
    tip=np.array([19.,1151.,148.05])*(1-approach)+service*approach
    tip=tip*(1-retire)+np.array([26.,1153.,148.05])*retire
    tip[2]+=3.5*math.sin(math.pi*approach)+4.1*math.sin(math.pi*retire)
    pitch=117*ease(120,137,f)-117*ease(161,179,f)
    yaw=27.;a,b=math.radians(pitch),math.radians(yaw)
    axis=np.array([-math.sin(a)*math.cos(b),-math.sin(a)*math.sin(b),math.cos(a)])
    return tip,pitch,yaw,axis

def discharge(f):
    return float(ease(FLOW_START-.28,FLOW_START+.94,f)*(1-ease(161.7,FLOW_END,f))*(1+.032*math.sin(.91*f)))

def packet(f0,f):
    tip,_,_,ax=bottle_pose(f0);q=discharge(f0)
    dt=(f-f0)/24;vel=(44+23*min(q,1.))*ax
    return tip+vel*dt+np.array([0.,0.,-490.5*dt*dt])

@lru_cache(maxsize=1)
def arrivals():
    # Accumulate the discharged volume in its order of arrival. Re-evaluate transit
    # against the rising surface and include the displaced volume of the three ice cubes.
    emitted=np.arange(FLOW_START,FLOW_END+.001,.025)
    charge=np.array([discharge(t) for t in emitted]);volume=np.cumsum(charge);volume/=volume[-1]
    levels=np.zeros_like(volume)
    poses=[bottle_pose(f) for f in emitted]
    for _ in range(4):
        vz=np.array([(44+23*min(q,1.))*pose[3][2] for pose,q in zip(poses,charge)])
        dz=np.array([pose[0][2] for pose in poses])-RAIL_Z-1.53-6.18*levels
        arrival=emitted+24*(vz+np.sqrt(vz*vz+1962.*dz))/981.
        order=np.argsort(arrival);times=arrival[order];v=np.cumsum(charge[order]);v/=v[-1]
        levels=np.interp(arrival,times,v)
    return np.r_[times[0]-.025,times],np.r_[0.,v]

def fraction(f):
    times,v=arrivals();return float(np.interp(f,times,v,left=0.,right=1.))

def service_at(f):
    tip,pitch,yaw,up=bottle_pose(f);b=math.radians(yaw)
    # The control wrist lies on the far side of the neck wrap, leaving the glass visible.
    radial=np.array([-math.sin(b),math.cos(b),0.])
    tangent=np.cross(radial,up)
    wrist=tip-12.4*up+4.45*radial-4.5*tangent
    fill=fraction(f)
    return dict(tip=tip.tolist(),pitch=pitch,yaw=yaw,wrist=wrist.tolist(),center=(tip-12.4*up).tolist(),axis=up.tolist(),radial=radial.tolist(),tangent=tangent.tolist(),fill=float(fill),
                outflow=discharge(f))
