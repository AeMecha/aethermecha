"""Nightwood bank contours in Unreal centimetres. The floor actor has a -0.5 cm offset."""
from math import atan2, cos, hypot, sin

CENTER = (70., -495.)
RADII = (428., 251.)
WATER_Z = -8.


def contour(a):
    return 1. + .074*sin(3*a+.4) + .041*cos(5*a-.9) + .027*sin(7*a+1.1)


def shore(x, y):
    u, v = (x-CENTER[0])/RADII[0], (y-CENTER[1])/RADII[1]
    return hypot(u, v)/contour(atan2(v,u))


def rim(a, radial):
    k = radial*contour(a)
    return CENTER[0]+RADII[0]*k*cos(a), CENTER[1]+RADII[1]*k*sin(a)


def bed(x, y, old):
    r = shore(x,y)
    if r >= 1.33:
        return old
    # The water line is flat. The lip above it merges gently with the original forest floor.
    bank = WATER_Z + .5 + (r-1.)*119. if r > .74 else WATER_Z - 31. - 29.*(1-r/.74)**2
    t = max(0., min(1., (r-1.045)/.285))
    return bank + (old-bank)*t*t*(3.-2.*t)
