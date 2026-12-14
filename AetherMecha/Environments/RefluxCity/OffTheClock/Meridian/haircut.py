"""Extend the cloud groom's original part and bangs down to the off-duty collar."""

from pathlib import Path

here = Path(__file__).resolve().parent
code = (
    here.parents[1] / "OpeningDream/Authoring/Grooms/CloudWind/feather_jay.py"
).read_text()
start, last_stage = code.split("p=np.concatenate(points);")
# Retain the original random sequence (including widths) and all forehead
# guides. Vary only the posterior guide flow, breaking the heavy round perimeter.
start=start.replace("    n=len(p)","""    if globals().get('name','').startswith('Occipital layer') and width in (.025,.017):
        k=int(name.split()[-1])
        lane=0.5+0.5*np.sin(2.17*k+.55)
        sweep=np.sin(k*1.34)
        d=p[:,:,:2]-np.array([0,.003])
        a=np.arctan2(d[:,:,0],d[:,:,1])
        r=np.linalg.norm(d,axis=2)
        a+=.115*np.sin(t*np.pi*1.4)+(.21*sweep-.03)*t**2.5
        r+=-.010*np.sin(np.pi*t)**2+(.007+.031*lane)*t**3
        p[:,:,0]=r*np.sin(a)
        p[:,:,1]=r*np.cos(a)+.003
        p[:,:,2]+=(.018*sweep+.013*lane)*t**2
    n=len(p)""")
# Preserve original bangs, comb in the space between adjacent rear groups.
# Change only the height above the upper ridge and taper the last 30 mm.
start=start.replace("    n=len(p)", """    if not (globals().get('name','').startswith('Fringe') and width in (.025,.017)):
        f=np.clip((p[:,:,2]-1.70)/.093,0,1)
        p[:,:,2]-=.0088*f*f*(3-2*f)
        tail=np.clip((1.617-p[:,:,2])/.098,0,1)
        p[:,:,:2]*=(1-.046*tail**2)[:,:,None]
    n=len(p)""")
exec(start)
name="Posterior veil"
# Preserve all dream cards, especially the asymmetrical fringe. Fill only
# the roots underneath. No second external shell above the parietal ridge.
for band in range(120):
    n=43
    az=(band+rng.random((n,1)))/120
    p=sample(cap,0.002+t*(0.89-0.045*np.cos(az*2*np.pi)),az-0.046*(1-t)**2,True)
    write(p,0.026)
# Three staggered rows follow the occipital bone, projecting into loose,
# offset points behind the ears. The upper veil has a small outward kick.
for layer,count in enumerate((22,17,12)):
    for j,a in enumerate(np.linspace(-1.84,1.84,count)):
        n=(186,151,84)[layer]
        s=rng.uniform(-1,1,(n,1))
        v=rng.uniform(-1,1,(n,1))
        u=t*(1+rng.normal(0,0.013,(n,1))-.045*s*s)
        def curve(a,b,c,d):
            return a*(1-u)**3+3*b*u*(1-u)**2+3*c*u**2*(1-u)+d*u**3
        turn=np.sin(j*1.9+layer)+.25*np.cos(j*1.4)
        kick=.006*turn
        direction=a+.03*np.sin(4*j)+.16*turn*u**2+.15*np.sin(4*u-.9)+s*(2.9/count)*(1-.93*u**2)
        thick=.0025*v*(1-.75*u**2)+.0012*np.sin(6*u+4*s)*u
        x=curve(.062,.134+.005*layer,.090+.011*layer,.059+.016*layer+kick)+thick
        y=curve(.076,.156+.007*layer,.106+.013*layer,.083+.019*layer+kick)+thick
        z=curve(1.711,1.674,1.581+.018*layer,1.517+.023*layer+.012*np.sin(2.52*j+layer)+.019*(abs(a)/1.84)**3)
        p=np.stack([x*np.sin(direction),y*np.cos(direction)+.007+.015*u**2,z],-1)
        write(p,.024-.0025*layer)
# Smaller breaks in the perimeter above and behind each ear. Offset the
# Fill the breaks beneath the upper rear cards. Spread through the roots
# and comb diagonally into distinct ends above the longer layers.
for j in range(49):
    n=87
    u=t*rng.normal(1,.024,(n,1))
    side=(j-24)/24
    r=curve(.018,.102,.145,.111)+rng.normal(0,.0018,(n,1))
    b=1.27*side-.157*(1-u)+rng.uniform(-.064,.064,(n,1))*(1-.91*u**3)+.1*np.sin(j*2)*u**2
    p=np.stack([r*np.sin(b),.006+r*1.046*np.cos(b),curve(1.767,1.766,1.668,1.617+.018*np.sin(j*1.66))],-1)
    write(p,.020)
# top layer so the last centimetres of each wisp clear the layer beneath.
for side in (-1,1):
    for j in range(14):
        n=76
        u=t*(1+rng.normal(0,.021,(n,1)))
        a=1.76-j*.100+.017*side
        r=curve(.088,.157,.115,.102+.016*np.sin(j*2.26+side))+.003*rng.normal(0,.41,(n,1))
        b=a+curve(.015,.13,-.055,-.33+.12*np.sin(j*1.77))+.085*rng.uniform(-1,1,(n,1))*(1-.94*u*u)
        p=np.stack([side*r*np.sin(b),.006+1.08*r*np.cos(b),curve(1.699,1.648,1.604,1.563+.024*np.cos(2.4*j+side))],-1)
        write(p,.020)
# Inset, crossed fibers over the partings. A separate random stream keeps the
# original silhouette, fringe guides and hair widths repeatable.
for block in range(54):
    n=86
    u=t*rng.uniform(.945,1.025,(n,1))
    q=(block+rng.random((n,1)))/54-.5
    b=3.83*q-.17*np.sin(3.62*u)+.06*np.sin(1.45*block)*u**2
    r=curve(.047,.131,.108,.092)+rng.normal(0,.0012,(n,1))
    z=curve(1.748,1.690,1.645,1.546+.014*np.cos(block*1.6)+.044*(2*q)**4)
    write(np.stack([r*np.sin(b),.008+1.07*r*np.cos(b),z],-1),.019)
exec("p=np.concatenate(points);" + last_stage)
