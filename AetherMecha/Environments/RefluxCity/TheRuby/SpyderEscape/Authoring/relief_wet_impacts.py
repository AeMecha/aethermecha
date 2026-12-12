"""Two different scales of fluid photographed in the exchange and cockpit."""
from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent
exec((here/'relief_flood_caches.py').read_text().split('def jet(')[0])
rng=np.random.default_rng(56126)
az=np.arange(8)*np.pi/4
lat=np.array([-1.52,-.79,0.,.79,1.52])
bead=np.array([[np.cos(h)*np.cos(v),np.cos(h)*np.sin(v),np.sin(h)] for h in lat for v in az])
bf=strip(len(lat),len(az))
def export(name,count,pieces):
    frames=[];faces=[]
    for i in range(count+1):
        verts=[];offset=0
        for pts,tri in pieces(i/24):
            if i==0:faces.extend(tuple(offset+j for j in face) for face in tri)
            verts.append(pts);offset+=len(pts)
        frames.append(np.concatenate(verts))
    abc(name,frames,faces)
def ballistic(t,p,v,delay,r,life,gravity,elong):
    dt=max(0,t-delay)
    c=p+dt*v+[0,0,-.5*gravity*dt*dt]
    vel=v+[0,0,-gravity*dt]
    axis=vel/max(1.,np.linalg.norm(vel))
    wt=np.clip(dt/.024,0,1)*np.clip((life-dt)/.06,0,1)
    return c+max(.0008,wt)*r*(bead+np.outer(bead@axis,axis)*elong)
def drops(water):
    desc=[]
    for j in range(330 if water else 390):
        phi=rng.uniform(-np.pi,np.pi)
        if water:
            speed=rng.uniform(140,365);dz=rng.uniform(75,325)
            p=np.array([32*np.cos(phi),21*np.sin(phi),2.])
            v=np.array([speed*np.cos(phi)+70,speed*.85*np.sin(phi)-38,dz])
            delay=rng.uniform(.003,.095);r=np.clip(rng.lognormal(.02,.56),.38,2.65)
            life=2*dz/960.;gravity=960.;elong=rng.uniform(.2,1.6)
        else:
            # Fine disconnected droplets leave in short fans at the point of contact.
            p=rng.normal(0,[1.02,.72,.80]);speed=rng.uniform(61,187)
            v=np.array([speed*np.cos(phi)*.52+32,-speed*.71,rng.uniform(-23,75)])
            delay=rng.uniform(.09,.22) if j%4==0 else rng.uniform(0,.095);r=np.clip(rng.lognormal(-.95,.67),.13,1.10)
            life=rng.uniform(.19,.43);gravity=670.;elong=rng.uniform(.25,1.46)
        desc.append((p,v,delay,r,life,gravity,elong))
    return desc
sheet=[]
for j in range(11):
    start=j*2*np.pi/11+rng.uniform(-.13,.09)
    width=rng.uniform(.45,1.09);phi=np.linspace(start,start+width,19)
    amp=np.sin(np.linspace(0,np.pi,len(phi)))**.62
    sheet.append((phi,amp,rng.uniform(49,104),rng.uniform(20,43),rng.uniform(.36,.58),rng.uniform(.0,.025)))
wet=drops(True)
def displaced(t):
    for i,(phi,amp,radius,height,life,delay) in enumerate(sheet):
        age=max(0,t-delay);phase=min(1.,age/life)
        advance=1-np.exp(-4*phase)
        rise=4*phase*(1-phase)
        rows=[]
        for k in np.linspace(0,1,6):
            rim=(17+radius*advance*(.68+.32*k)+7*np.sin(phi*3.1))*(1+.045*np.sin(phi*11+i)*k)
            # Broader, lower sheets fold outward, then fragment beneath the droplets.
            fold=1.-.67*np.clip((phase-.38)/.36,0.,1.)*k
            rim+=10.*k*k*np.sin(phase*np.pi)*amp
            h=rise*height*k*fold*(.10+.90*amp)*(.9+.1*np.sin(phi*22+i*1.9))
            rows.extend(np.c_[rim*np.cos(phi)+42*age,rim*.78*np.sin(phi)-30*age,1.5+h])
        yield np.array(rows),strip(6,len(phi),False)
    for args in wet:yield ballistic(t,*args),bf
export('GC_LockNine_WaterFan',20,displaced)
def rings(t):
    for j in range(3):
        age=max(0.,t-.018-j*.072)
        s=np.linspace(0,2*np.pi,121)
        radius=17+183*age/(1+1.2*age)+3*np.sin(3*s+j)
        width=(1.6+2.4*age)*min(1.,age/.03)
        strength=2.1*np.exp(-3*age)*min(1.,age/.04)
        rows=np.concatenate([np.c_[(radius+k*width)*np.cos(s)+22*age,(radius+k*width)*.78*np.sin(s),np.full(len(s),1.65+strength*(1-abs(k)))] for k in (-1.,0.,1.)])
        yield rows,strip(3,len(s),False)
export('GC_LockNine_WaterWake',20,rings)
flecks=drops(False)
export('GC_LockNine_CabFlecks',23,lambda t:((ballistic(t,*args),bf) for args in flecks))
print('WET IMPACT EXPORT OK')
