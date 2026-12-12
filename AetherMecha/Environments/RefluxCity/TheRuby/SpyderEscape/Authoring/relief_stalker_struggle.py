"""Two-link claw poses in the production Stalker's anatomical frame (centimetres)."""
import numpy as np
from relief_captive_pose import rotation

def ease(t):
    t=np.clip(t,0.,1.);return t*t*(3.-2.*t)

def key_pose(frame,marks):
    if frame<=marks[0][0]:return np.array(marks[0][1:],float)
    for a,b in zip(marks,marks[1:]):
        if frame<=b[0]:
            u=ease((frame-a[0])/(b[0]-a[0]))
            return np.array(a[1:])*(1-u)+np.array(b[1:])*u
    return np.array(marks[-1][1:],float)

# Abduct at the shoulder/hip, then flex at the elbow/knee. Each limb misses
# the others' accents; a reaching foreclaw and tucked opposite foot read in silhouette.
beats=(
    [(0,0,0,0),(4,-44,40,91),(9,63,-32,5),(14,-10,51,86),(19,30,53,-32),(25,-37,-40,37),(32,19,27,52)],
    [(0,0,0,0),(3,23,-30,-17),(8,-58,35,77),(14,62,-22,-33),(19,-48,-21,87),(25,48,33,2),(32,-20,-12,56)],
    [(0,0,0,0),(5,37,39,85),(10,-48,15,-38),(16,55,-33,75),(22,-31,15,-25),(29,41,12,68),(34,17,8,36)],
    [(0,0,0,0),(3,-38,-22,-18),(8,49,-34,87),(13,-54,32,-31),(20,47,-21,72),(25,-32,-8,-13),(33,19,-21,57)])
def skin_weights(v,limbs):
    def d(a,b):
        a=np.array(a);ab=np.array(b)-a
        q=np.clip((v-a)@ab/(ab@ab),0,1)
        return np.sum((v-a-q[:,None]*ab)**2,axis=1)
    ds=[np.minimum(d([-5,-24,52],[-4,8,87]),d([-4,8,87],[-9,49,113]))*.7]
    for _,(a,b,c),_ in limbs:ds.extend((d(a,b),d(b,c),d(c,c+[0,20,-7])*.65))
    ds=np.stack(ds);w=np.exp(-np.clip((ds-ds.min(0))/(2*7.1**2),0.,60.))
    return w/w.sum(0)

def apply_joint(v,a,b,pad,angles,side):
    sweep,fan,curl=np.deg2rad(angles)
    upper=rotation((1,0,0),sweep)@rotation((0,1,0),side*fan)
    lower=upper@rotation((.88,side*.19,.31),curl)
    joint=a+upper@(b-a);wrist=joint+lower@(pad-b)
    tip=lower@rotation((0,0,1),side*(fan*.34+curl*.20))
    return a+(v-a)@upper.T,joint+(v-b)@lower.T,wrist+(v-pad)@tip.T

def caught_delta(v,limbs,w,f):
    amp=ease((f-368)/4.)*(1.-ease((f-399)/6.))
    if not amp:return np.zeros_like(v)
    delta=np.zeros_like(v)
    for j in (1,2,3):
        _,(a,b,c),_=limbs[j];side=(-1 if j in (0,2) else 1)
        angles=key_pose((f-370)*1.08,beats[j])*amp
        for k,p in enumerate(apply_joint(v,a,b,c,angles,side)):
            delta+=(p-v)*w[j*3+1+k,:,None]
    return delta


def landing_spasm(age,j):
    # Flexors kick once on loading, then release in diminishing, off-time pulses.
    delay=(0.,1.6,3.2,.8)[j]
    a=max(0.,age-delay)
    pulse=np.sin(a*1.02)*np.exp(-a*.225)*ease(a/.85)
    late=max(0.,a-6.4)
    settle=np.sin(late*1.27)*np.exp(-late*.50)*ease(late/.64)
    return np.array([15.,(-1)**j*12.,33.])*(pulse+.38*settle)
