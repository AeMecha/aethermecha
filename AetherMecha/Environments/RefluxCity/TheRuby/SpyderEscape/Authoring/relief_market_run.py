"""Twenty-two evacuation paths, timed to each actor's own recorded running take."""
from relief_cues import CIV,ramp
import math
FRAMES=110
def routes():
    # The civilian whom we hear is the only person who first looks back.
    # Other runners approach the work lamps from staggered depths. At the
    # reaction-to-wide cut the listener is free to leave her opening mark.
    out={}
    lanes=[-617,-590,-483,425,459,-404,398,705,554,100,372,159,-291,668,230,-702,-324,642,-265,42,269,-475]
    for i,(_,x,y,_,speed) in enumerate(CIV):
        vx=(lanes[i]-x)/6.
        v=(249. if i==9 else speed)*(.89+.035*(i%4))
        delay=(.37+(.19*(i%5))) if i not in (3,10,13) else 0.
        if i==14:delay=-2.35
        frames=[]
        for f in range(FRAMES+1):
            t=f/24
            if i==7:
                # Preserve the shriek and the protective hand at the sound.
                run=max(0.,t-1.47);amount=run-.25*(1.-math.exp(-run/.25))
                px,py=x+vx*amount,y+v*amount
            else:
                px=x+vx*(t-delay)+9.*math.sin(.65*t+i)-9.*math.sin(i)
                py=y+v*(t-delay)
            frames.append([px,py])
        out[i]=frames
    # Choose the smallest side step that clears other bodies and the six-foot runner.
    # Keep y travel and its foot phase continuous. The broad bump allows a gradual steer.
    def hump(f,at,width):
        q=abs(f-at)/width
        return .5+.5*math.cos(math.pi*q) if q<1 else 0.
    for _ in range(5):
        for i in sorted(out):
            if i==7:continue
            path=out[i]
            actor_obstacles=[(other,58.) for j,other in out.items() if j<i or j==7]
            walker=[[-259+24*math.sin(f/37),-1350+f*14.5] for f in range(FRAMES+1)]
            actor_obstacles.append((walker,136.))
            for other,radius in actor_obstacles:
                dist=[math.hypot(x-ox,y-oy) for (x,y),(ox,oy) in zip(path,other)]
                at=min(range(len(dist)),key=dist.__getitem__)
                if dist[at]>=radius:continue
                dx=path[at][0]-other[at][0];dy=path[at][1]-other[at][1]
                target=math.sqrt(max(0.,radius**2-dy**2))+4.
                offset=math.copysign(target,dx or 1.)-dx
                for f in range(len(path)):path[f][0]+=offset*hump(f,at,55)
    return out

