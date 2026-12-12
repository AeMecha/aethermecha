"""Cab-local heel hinge, in centimetres relative to the train nose."""
from math import sin,pi
def ease(x):
    x=min(1.,max(0.,x))
    return x*x*(3.-2.*x)
def lift(t):
    return 18.*ease((t-48.)/.86)*(1.-ease((t-49.66)/.565))
def cab_vibration(t):
    envelope=ease((t-49.)/.13)*(1.-ease((t-50.07)/.18))
    return .095*envelope*(sin(2*pi*3.15*t)+.30*sin(2*pi*6.3*t))
# The heel stays in its cup as the tread rotates against its lower stop.
PIVOT=(-85.7,-20.4,106.6)
