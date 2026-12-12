"""Planted runner steps on Lock Nine's straight market aisle, in UE centimetres."""
import math
from pursuit_route import STRIDE

def exchange_leg(frame, side, hip_z):
    sign=-1 if side=='Port' else 1
    offset=0. if sign<0 else .5
    phase=frame*14.5/STRIDE+offset
    cycle=math.floor(phase)
    swing=max(0.,(phase-cycle-.515)/.485)
    ease=swing**3*(10+swing*(-15+6*swing))
    def lane(f):return -259+24*math.sin(f/37)
    # A footprint is fixed in aisle space while the chassis moves past it.
    first=(cycle-offset+.2575)*STRIDE/14.5
    second=first+STRIDE/14.5
    hip=(lane(frame)+sign*60,-1350+frame*14.5,hip_z)
    ankle=(lane(first)+(lane(second)-lane(first))*ease+sign*79,
           -1350+14.5*(first+(second-first)*ease),
           7.7+30*math.sin(math.pi*swing)**1.85)
    delta=tuple(b-a for a,b in zip(hip,ankle))
    span=math.hypot(*delta)
    axis=tuple(d/span for d in delta)
    pole=(sign*.17,-1.,0.)
    projection=sum(p*q for p,q in zip(pole,axis))
    normal=tuple(p-projection*q for p,q in zip(pole,axis))
    bend=math.sqrt(86**2-(span*.5)**2)/math.hypot(*normal)
    knee=tuple((a+b)*.5+n*bend for a,b,n in zip(hip,ankle,normal))
    return dict(hip=hip,knee=knee,ankle=ankle,heading=0.,
                toe=13*math.sin(2*math.pi*swing)*math.sin(math.pi*swing),swing=swing)

