"""Ballistic deck fragments, in centimetres. The material layers use different masses and launch angles."""
from pathlib import Path
import bpy, numpy as np, math
from mathutils import Euler
here=Path(__file__).resolve().parent
exec((here/'pursuit_caches.py').read_text().split('def unit(v)')[0])
src=here.parent/'Source/Relief'
for metal in (False,True):
    rng=np.random.default_rng(1049+int(metal));frames=[[] for _ in range(40)];faces=[]
    for i in range(62 if metal else 78):
        bearing=rng.uniform(0,2*math.pi);out=np.array([math.cos(bearing),math.sin(bearing)])
        speed=rng.uniform(68,260);vz=rng.uniform(110,365);origin=out*rng.uniform(3,29);spin=rng.normal(0,6,3)
        dims=rng.uniform(.55,2.25,3)*([2.7,.56,.32] if metal else [1.4,1,.7])
        shape=np.array([[-1,-1,0],[1,-.7,.1],[.8,1,0],[-.5,1,-.1],[.4,-.4,1.],[-.2,.2,-.7]])*dims
        off=6*i
        faces.extend(tuple(off+j for j in p) for p in ((0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,5),(2,1,5),(3,2,5),(0,3,5)))
        start=int(rng.choice([0,0,0,1,1,2]));hit=2*vz/970;orient=rng.uniform(-3,3,3)
        for f,frame in enumerate(frames):
            t=max(0,(f-start)/24);b=max(0,t-hit);h=max(0.,vz*t-485*t*t) if b==0 else max(0.,.28*vz*b-485*b*b)
            distance=speed*(min(t,hit)+.41*min(b,.32))
            center=np.r_[origin+out*distance,1+h]
            k=max(0,min(1,(f-start+0.25)*1.5))*max(0,min(1,(39-f)/9))
            spin_time=min(t,hit)+min(b,.32)*.6
            rotation=np.array(Euler(orient+spin*spin_time).to_matrix())
            frame.append((shape@rotation.T)*k+center)
    abc('GC_LockNine_Deck'+('Metal' if metal else 'Grit'),[np.concatenate(x) for x in frames],faces)
print('SPALL OK',flush=True)
