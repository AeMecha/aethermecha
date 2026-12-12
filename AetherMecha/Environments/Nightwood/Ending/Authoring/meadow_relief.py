"""Shared coordinates for the turf and all plants on the moonward side of the meadow."""
from math import sin, cos, exp
from geography import strand
from littoral_ground import terrain_surface

origin = (435, 4275)
def ground_point(u, v):
    x = origin[0] + .891*u - .454*v
    y = origin[1] + .454*u + .891*v
    return x, y, terrain_surface(x, y)

def slope(u, v):
    # Shallow crescent-shaped rises overlap in the lens without closing the sky.
    x, y, z = ground_point(u, v)
    soft = min(1., max(0., (u-2100.)/1600.))
    relief = 0.
    for center, width, height, bend in [(5100,1250,196,610),(9000,1900,325,-1510),
                                         (15700,2760,555,2070),(26800,4100,865,-2930),
                                         (41300,5300,1320,3500)]:
        crest = center + bend*sin(v/(width*2.)+.4) + .12*v
        relief += height*exp(-((u-crest)/width)**2)*(.84+.16*cos(v/(width*1.5)))
    rise = soft*(36.+relief+11*sin(u*.0018+v*.0008)) - (1.-soft)*64.
    # Feather the ground down into the actual beach on its ocean-facing side.
    coast = max(0.,min(1.,(x-strand(y)-600.)/2300.))
    return x,y,z+rise*coast-100.*(1.-coast)

def outer_ground(u, v):
    x, y, z = slope(u,v)
    fade = min(1., max(0., (u-49000.)/6500.))
    fade = fade*fade*(3.-2.*fade)
    high = 0.
    for dist, width, height, sway in ((63200.,6300.,2930.,5100.),
                                       (91500.,10900.,4730.,8200.),
                                       (131000.,16000.,7250.,12800.)):
        crest = dist + sway*sin(v/(width*1.6)+dist*.00009)+.07*v
        high += height*exp(-((u-crest)/width)**2)*(.88+.12*cos(v/(width*2.)+.47))
    return x, y, z + fade*high - 36.*(1.-fade)
