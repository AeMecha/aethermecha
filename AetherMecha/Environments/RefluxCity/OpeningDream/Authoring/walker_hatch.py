"""Carriage-space hard points and canopy-local glass surface, in metres."""
from math import sin,pi

PIVOT=(0.,-.36,1.64)
RAM_X=.675
LUG_V=.27

def pane(u,v):
    width=.495+.065*sin(pi*v)-.09*v
    return (u*width,-.04-.38*v-.11*sin(pi*v)-.104*(1-u*u),-1.02*v+.045*u*u*v)

def lower_pin(side):
    return (side*RAM_X,-.52,.595)

def upper_pin(side):
    _,y,z=pane(side,LUG_V)
    return (side*RAM_X,y,z)
