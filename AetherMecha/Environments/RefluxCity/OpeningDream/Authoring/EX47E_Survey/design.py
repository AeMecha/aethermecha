"""Carriage-space units are metres. Positive Y points toward the exhaust."""
from math import sin,cos,pi
PROJECTOR=(.301,-.675,.885)
OUTLET=(.417,.785,1.455)
DUCT_TILT=58.
SEAL=801
STEP=833
PATH=[(-.145,-.042,.083),(-.105,-.044,.089),(-.072,-.058,.112),(-.009,-.056,.118),
      (.018,-.069,.144),(.065,-.066,.149),(.086,-.084,.170),(.131,-.084,.174)]
def ease(t):
    t=max(0.,min(1.,t));return t*t*(3.-2.*t)
def power(frame):return ease((frame-SEAL)/13.)
def load(frame):return ease((frame-STEP)/25.)
def phase(frame):
    # Integrate the smooth change in speed analytically. Units are revolutions.
    t=max(0.,min(1.,(frame-STEP)/25.))
    ramp=(t**3-.5*t**4)*25.+max(0.,frame-STEP-25.)
    return (.38*(frame-648)+1.74*ramp)/24.
def marker(frame):
    progress=.10+.72*ease((frame-STEP)/126.)
    lengths=[sum((x-y)**2 for x,y in zip(a,b))**.5 for a,b in zip(PATH,PATH[1:])]
    left=progress*sum(lengths)
    for a,b,dist in zip(PATH,PATH[1:],lengths):
        if left<=dist:return tuple(x+(y-x)*left/dist for x,y in zip(a,b))
        left-=dist
    return PATH[-1]
