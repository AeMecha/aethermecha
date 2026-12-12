"""Foot contacts and linkage motion shared by the tunnel and the exchange (cm)."""
import math

# A longer distance per cycle slows the legs without retiming the chase edit.
CYCLE_DISTANCE=278.
SUPPORT=.54
PLANT=.277

def sample_curve(x, keys):
    """Cubic Hermite through (phase, value, derivative) marks."""
    for (a,ya,ma),(b,yb,mb) in zip(keys,keys[1:]):
        if x<=b:
            t=(x-a)/(b-a)
            return ya+(yb-ya)*t*t*(3-2*t)+(b-a)*t*(1-t)*(ma*(1-t)-mb*t)
    return keys[-1][1]

def foot_cycle(phase):
    cycle=math.floor(phase)
    swing=max(0.,(phase-cycle-SUPPORT)/(1-SUPPORT))
    # Heel lifts first. The foot folds up behind the knee before the shin
    # opens and carries it forward. It flattens on the next load-bearing pad.
    advance=sample_curve(swing,((0,0,0),(.20,.05,.64),(.53,.54,1.82),(.81,.91,.88),(1,1,0)))
    lift=sample_curve(swing,((0,0,0),(.19,22,147),(.42,47,0),(.66,34,-103),(.91,5,-84),(1,0,0)))
    toe=sample_curve(swing,((0,0,0),(.20,20,85),(.38,27,0),(.64,5,-110),(.82,-8,0),(1,0,0)))
    return cycle,swing,advance,lift,toe

def compression(phase):
    return sample_curve((phase*2)%1,((0,1.0,-11),(.23,-5.6,0),(.55,-1.1,18),(.80,2.8,0),(1,1.0,-11)))

def exchange_height(frame):
    return 145+compression(frame*14.5/CYCLE_DISTANCE)

def exchange_leg(frame, side, hip_z):
    sign=-1 if side=='Port' else 1
    offset=0. if sign<0 else .5
    cycle,swing,ease,lift,toe=foot_cycle(frame*14.5/CYCLE_DISTANCE+offset)
    def lane(f):return -259+24*math.sin(f/37)
    first=(cycle-offset+PLANT)*CYCLE_DISTANCE/14.5
    second=first+CYCLE_DISTANCE/14.5
    hip=(lane(frame)+sign*60,-1350+frame*14.5,hip_z)
    ankle=(lane(first)+(lane(second)-lane(first))*ease+sign*79,
           -1350+14.5*(first+(second-first)*ease),7.7+lift)
    delta=tuple(b-a for a,b in zip(hip,ankle))
    span=math.hypot(*delta)
    axis=tuple(d/span for d in delta)
    pole=(sign*.17,-1.,0.)
    projection=sum(p*q for p,q in zip(pole,axis))
    normal=tuple(p-projection*q for p,q in zip(pole,axis))
    bend=math.sqrt(86**2-(span*.5)**2)/math.hypot(*normal)
    knee=tuple((a+b)*.5+n*bend for a,b,n in zip(hip,ankle,normal))
    return dict(hip=hip,knee=knee,ankle=ankle,heading=0.,toe=toe,swing=swing)

