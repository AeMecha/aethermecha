"""Centimetre-space, foot-planted shamble for the humanoids in the exchange."""
import math
import numpy as np

CYCLE = 30
STRIDE = 103.
HEAD = np.array([0., 0., 147.3])
PELVIS = np.array([0., 0., 82.])
CHEST = np.array([0., 0., 131.])
TAU = 2 * math.pi

def rotation(axis, angle):
    x,y,z=np.array(axis)/np.linalg.norm(axis)
    k=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return np.eye(3)+math.sin(angle)*k+(1.-math.cos(angle))*(k@k)

def between(a,b):
    u=a/np.linalg.norm(a);v=b/np.linalg.norm(b);axis=np.cross(u,v)
    if np.linalg.norm(axis)<1e-8:return np.eye(3)
    return rotation(axis,math.atan2(np.linalg.norm(axis),np.dot(u,v)))

def chain(root, target, pole, a, b):
    delta=target-root;u=delta/np.linalg.norm(delta)
    distance=np.clip(np.linalg.norm(delta),abs(a-b)+.001,a+b-.001)
    along=(a*a-b*b+distance*distance)/(2*distance)
    v=pole-u*np.dot(u,pole);v/=np.linalg.norm(v)
    return root+along*u+v*math.sqrt(max(0,a*a-along*along)), root+distance*u

def anchors(side):
    s=side
    return [np.array(p,dtype=float) for p in (
        (8*s,1,82),(9.1*s,0,40.3),(8.4*s,0,6.1),
        (16*s,0,133.3),(22*s,0,104.8),(24.7*s,2.1,82.2))]

def motion(phase):
    ang=TAU*phase
    pelvis=PELVIS+[2.9*math.sin(ang+.47),0,-7.3+1.65*math.cos(2*ang+.18)+.86*math.sin(ang-.3)]
    hips=rotation([0,1,0],.038*math.sin(ang+.32))@rotation([0,0,1],.065*math.cos(ang))
    rib=rotation([0,0,1],-.12*math.cos(ang-.18))@rotation([0,1,0],.042+.071*math.sin(ang-.12))@rotation([1,0,0],-.19+.034*math.sin(ang+.62))
    neck=rotation([0,0,1],.105+.072*math.sin(ang-.83))@rotation([0,1,0],-.115+.026*math.sin(ang-.78))@rotation([1,0,0],-.11+.044*math.cos(ang-.4))
    chest=pelvis+rib@(CHEST-PELVIS)
    head=chest+rib@(HEAD-CHEST)
    transforms={'pelvis':(PELVIS,pelvis,hips),'trunk':(PELVIS,pelvis,rib),'head':(HEAD,head,neck)}
    jaw_pivot=HEAD+[0.,.8,3.5]
    opened=.29+.065*math.sin(ang-.37)
    transforms['jaw']=(jaw_pivot,head+neck@(jaw_pivot-HEAD),neck@rotation([1,0,0],-opened))
    for s in (-1,1):
        hip,knee,ankle,shoulder,elbow,wrist=anchors(s)
        suffix=str(s)
        q=(phase+(0 if s<0 else .54))%1.
        stance=.60 if s<0 else .56
        swing=np.clip((q-stance)/(1-stance),0,1)
        lift=math.sin(math.pi*swing)
        if q<=stance:
            y=STRIDE*(stance*.5-q)
        else:
            # Continue the plant tangent into toe-off and heel-strike.
            smooth=swing*swing*(3-2*swing)
            # Hermite from the rear plant to the front plant at ground speed.
            y=STRIDE*(-stance*.5+smooth-(1-stance)*swing)
        ankle_target=ankle+[s*(1.+1.3*lift),y,(6.2 if s<0 else 2.4)*lift**1.45]
        foot_pitch=.18*math.sin(math.pi*min(1.,q/.16)) if q<.16 else -.52*math.sin(math.pi*np.clip((q-.39)/.36,0,1))
        if s>0:foot_pitch*=.57
        foot_rot=rotation([0,0,1],-.085*s)@rotation([1,0,0],foot_pitch)
        # Rotate about the sole contact so neither the toe nor heel digs through the floor.
        sole=float(min((foot_rot@np.array([0.,dy,-5.9]))[2] for dy in (-5.,17.)))
        ankle_target[2]+=max(0,-sole-5.9)
        h=pelvis+hips@(hip-PELVIS)
        k,end=chain(h,ankle_target,np.array([s*.10,1.,.02]),np.linalg.norm(knee-hip),np.linalg.norm(ankle-knee))
        sh=chest+rib@(shoulder-CHEST)
        sh[2]+=(-2.0 if s>0 else .7)+.7*math.sin(ang+.66)*s
        delay=ang-(.51 if s<0 else 1.02)
        # One arm leads low while the other hangs off the dropped shoulder.
        swing_y=6.6*s*math.cos(delay)
        wrist_pos=sh+[s*(6.8+2.8*math.sin(delay-.4)),(13. if s<0 else 8.)+swing_y,-48.3+(2.7 if s<0 else .9)*math.sin(delay)]
        el,wr=chain(sh,wrist_pos,np.array([s*.59,-.95,-.15]),np.linalg.norm(elbow-shoulder),np.linalg.norm(wrist-elbow))
        for label,first,last,now,then in (
            ('thigh',hip,knee,h,k),('shin',knee,ankle,k,end),
            ('arm',shoulder,elbow,sh,el),('fore',elbow,wrist,el,wr)):
            transforms[label+suffix]=(first,now,between(last-first,then-now))
        transforms['foot'+suffix]=(ankle,end,foot_rot)
        transforms['hand'+suffix]=(wrist,wr,rotation([1,0,0],-.20+.13*s*math.cos(delay-.34))@rotation([0,1,0],s*.14))
    return transforms

def transform(vertices, name, transforms, phase):
    if name.startswith('flex|'):
        _,first,last,seed=name.split('|');seed=int(seed)
        # The radial ring order is established by the eight-sided tube emitter.
        u=np.repeat(np.linspace(0.,1.,len(vertices)//8),8)[:,None]
        a=transform(vertices,first,transforms,phase);b=transform(vertices,last,transforms,phase)
        belly=np.sin(np.pi*u);delay=TAU*phase+seed*.78-u*1.76
        drag=np.hstack((.78*belly*np.sin(delay),.84*belly*np.cos(delay-.42),.23*belly*np.sin(delay-.88)))
        return (1-u)*a+u*b+drag
    if name.startswith('skin:'):
        group={'chest':'trunk','flank':'trunk','hip':'pelvis','thigh':'thigh-1','shoulder':'arm-1'}[name.split(':')[1]]
        p=vertices.copy()
        low=p[:,2].min();high=p[:,2].max()
        h=np.clip((high-p[:,2])/max(1.,high-low)-.12,0,1)**1.6
        p[:,1]+=h*(.46*np.sin(TAU*phase+p[:,2]*.19)+.11*np.sin(TAU*phase+p[:,0]*.52))
        p[:,0]+=h*.34*np.cos(TAU*phase-.74+p[:,2]*.14)
        return transform(p,group,transforms,phase)
    if name=='hair':
        p=vertices.copy()
        lag=np.clip((HEAD[2]+13.-p[:,2])/31.,0,1)**1.4
        p[:,0]+=lag*(1.75*np.sin(TAU*phase-.9+(p[:,2]-147.)*.085)+.64*np.sin(2*TAU*phase+p[:,0]*.14))
        p[:,1]+=lag*(1.55*np.cos(TAU*phase-.7+p[:,2]*.079))
        vertices=p;name='head'
    start,end,rot=transforms[name]
    return (vertices-start)@rot.T+end

