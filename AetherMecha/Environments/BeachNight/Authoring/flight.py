"""Down-coast ground position and a continuous accelerating climb to the celestial vanishing point."""
import math
from coast import shore,height
def ease(x):
    u=min(1,max(0,x))
    return u*u*(3-2*u)
launch=44.
distant_y=9650.
origin=(shore(distant_y)+555.,distant_y,height(shore(distant_y)+555.,distant_y)+6)
summit=(origin[0],distant_y,1450.)
az0=math.atan2(summit[0],summit[1])
r0=math.hypot(summit[0],summit[1])
alt0=math.atan2(summit[2],r0)
def location(t):
    if t<=launch:
        rise=ease((t-12)/22)
        return (origin[0],origin[1],origin[2]+(summit[2]-origin[2])*rise)
    u=min(1,(t-launch)/9.5)
    arc=ease((t-44.7)/8.6)
    bearing=az0+(-.258-az0)*ease((t-44)/5.2)
    altitude=alt0+(math.radians(47.5)-alt0)*arc
    distance=r0*(1.+.9*u*u+13.2*u**3)+1.2e7*ease((t-53.5)/5.5)
    return (distance*math.sin(bearing),distance*math.cos(bearing),distance*math.tan(altitude))
