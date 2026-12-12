"""Mouth-local menisci, stretching saliva and detached drops for the inspection-window insert."""
from pathlib import Path
import numpy as np, math
here=Path(__file__).resolve().parent
exec((here/'relief_flood_caches.py').read_text().split('def jet(')[0])
# abc() resides in the original pursuit exporter.
frames=[];faces=[];period=96
def bead(center,r,h):
    t=np.linspace(.015,math.pi-.015,13);b=np.arange(12)*math.tau/12
    rr=r*np.sin(t)*(.92-.25*np.cos(t))
    v=np.stack((rr[:,None]*np.cos(b),rr[:,None]*np.sin(b),np.broadcast_to((h*np.cos(t))[:,None],(13,12))),2)
    return center+v.reshape(-1,3),strip(13,12)
for f in range(period+1):
    parts=[];off=0
    def add(v,ff):
        global off
        if f==0:faces.extend(tuple(off+int(i) for i in row) for row in ff)
        parts.append(v);off+=len(v)
    for j,(period_j,phase,x,y,z,length) in enumerate([(48,8,-1.75,12.4,-1.35,12.7),(32,17,2.21,12.8,-1.1,8.8),(96,48,-3.65,12.1,-1.85,18.3)]):
        t=((f+phase)%period_j)/period_j
        smooth=lambda v:max(0,min(1,v))**2*(3-2*max(0,min(1,v)))
        stretch=.42+.58*smooth(t/.74)-.97*smooth((t-.79)/.16)+.39*smooth((t-.95)/.05)
        u0=np.linspace(0,1,27);swing=.35*math.sin((f%96)/96*math.tau+j)
        v=np.c_[x+(swing+.23*j)*u0**1.55, y+.23*np.sin(u0*math.pi)+.18*u0, z-length*stretch*u0]
        r=(.114+.031*j)*(1-.36*np.sin(u0*math.pi))*(1-.72*smooth((t-.57)/.20)*np.exp(-((u0-.86)/.11)**2))
        add(surface(v,r,10),strip(len(v),10));R=.11+.20*smooth(t/.72)*(1-smooth((t-.775)/.04))
        add(*bead(v[-1],R,R*1.62))
        # The previous drop crosses the following cycle. Decouple its path from strand recoil.
        age=((t-.785)%1.)*period_j/24
        age=min(age,.54)
        birth=np.array([x+.23*j+swing,y+.18,z-length])
        center=birth+np.array([age*(.8+j*.35),-.23*age,-6.*age-255.*age*age])
        k=max(.001,min(1,age/.021,(.53-age)/.052))
        add(*bead(center,.29*k,(.36+min(.40,age*.78))*k))
    frames.append(np.concatenate(parts))
abc('GC_Revenant_GrilleSaliva',frames,faces)
print('DRIP CACHE OK')

