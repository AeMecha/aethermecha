"""Head-local liquid metal probes on the two walking rigs and the inspection-window double."""
from pathlib import Path
import numpy as np, math, sys
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
exec((here/'relief_flood_caches.py').read_text().split('def jet(')[0])
from relief_revenant_pose import HEAD, transform
from relief_revenant_gaits import pose
# The anchors meet the zygoma, temple and outer mandible. The negative-X orbit holds the eye.
probes=[
 ([-6.5,6.1,4.2],[-5.9,11.4,3.8],[-3.9,12.4,2.7],[-2.4,13.3,.6],.28,1.4),
 ([5.,7.4,3.6],[7.1,11.2,5.3],[7.6,12.8,6.9],[6.1,13.3,8.9],.33,1.58),
 ([3.7,10.2,1.1],[5.,13.7,-.5],[7.,13.9,-2.3],[7.4,14.4,-4.6],.31,2.2),
 ([-5.6,7.3,-1.2],[-7.4,11.4,-1.9],[-7.1,13.8,-3.1],[-6.1,14.7,-4.9],.24,1.54),
 ([5.5,5.9,8.8],[6.8,9.,10.3],[6.,10.5,11.8],[5.0,10.9,12.1],.17,.76)]
s=np.linspace(0,1,33);t=s[:,None];faces=[]
for label,period,crawling in [('Grille',96,None),('',30,False),('Crawl',30,True)]:
    frames=[]
    for f in range(period+1):
        phase=f/period;points=[];offset=0;ph=2*math.pi*phase
        for j,(a,b,c,d,r,reach) in enumerate(probes):
            curve=(1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d
            # Motion travels down the taper; a probe remains anchored while its tip searches.
            k=1 if period==30 else 2+j%2
            wave=ph*k-3.7*s+j*1.6
            curve+=reach*np.c_[np.cos(wave)*s**1.42,.57*np.sin(wave+.77)*s**1.62,
                                (.74*np.sin(wave)+.18*np.sin(2*wave+.4))*s**1.39]
            radius=r*(1-s)**.68+.026
            radius*=1+.14*s*np.sin(wave*2)
            verts=surface(curve,radius,12,.85)
            if crawling is not None:verts=transform(verts+HEAD,'head',pose(phase,crawling),phase)
            points.append(verts)
            if label=='Grille' and f==0:faces.extend(tuple(offset+i for i in ff) for ff in strip(len(s),12))
            offset+=len(verts)
        frames.append(np.concatenate(points))
    assert np.allclose(frames[0],frames[-1],atol=1.e-4)
    abc('GC_LockNine_'+(label or 'Walk')+'FaceProbes',frames,faces)
print('FACE PROBES BAKED')
