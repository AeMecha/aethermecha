"""Fit CMU 07_04, a 120 Hz slow human walk, to the flooded tunnel's marks.

Source: https://mocap.cs.cmu.edu/search.php?subjectnumber=7&trinum=4
The CMU Graphics Lab database was created with funding from NSF EIA-0196217.
The NPZ holds filtered local marker directions and motion from one flat foot
to the next. Positions stay in metres until conversion to Sequencer units.
"""
from pathlib import Path
import math
import numpy as np

def smooth(x):
    x=np.clip(x,0.,1.)
    return x*x*(3.-2.*x)

# Lift, contact, world ankle X/Y in metres, foot heading and swing height.
# The short first step clears the planted left boot before the longer second step.
approach=[
 ('R',.63,1.19,-.060,3.008,64,.050),('L',1.42,2.13,-.147,2.541,152,.064),
 ('R',2.33,2.93,.083,2.173,177,.052),('L',3.13,3.71,-.124,1.800,175,.061),
 ('R',3.87,4.40,.119,1.423,176,.048),('L',4.66,5.27,-.075,.989,177,.059),
 ('R',5.40,5.93,.151,.589,178,.053),('L',6.14,6.75,-.060,.199,177,.066),
 ('R',6.97,7.52,.165,-.165,178,.050),('L',7.73,8.59,-.047,-.400,180,.070),
 ('R',9.09,9.66,.175,-.740,180,.051),('L',9.85,10.40,-.027,-1.155,179,.058),
 ('R',10.58,11.12,.194,-1.570,178,.051),('L',11.30,11.88,.005,-2.012,177,.060),
 ('R',12.04,12.57,.230,-2.431,178,.049),('L',12.82,13.41,.038,-2.903,177,.061),
 ('R',13.59,14.14,.272,-3.351,178,.050),('L',14.33,14.87,.079,-3.86,178,.061),
 ('R',15.04,15.62,.305,-4.35,179,.055),('L',15.87,16.53,.110,-4.855,180,.046),
 ('R',16.77,17.22,.306,-4.647,180,.032)]
# Construct a short forward walk *toward* the threat, ending on his actual
# planted marks. Running its continuous capture backwards gives a toe-first
# careful retreat with the soles and upper body on the same contact clock.
return_steps=[
 ('L',.00,.49,.607,-3.572,197,.049),('R',.77,1.23,.683,-3.906,198,.048),
 ('L',1.43,1.92,.290,-4.260,197,.046),('R',2.20,2.80,.306,-4.647,187,.038),
 ('L',2.96,3.52,.110,-4.855,180,.033)]
capture=np.load(Path(__file__).resolve().parents[1]/'Source/SlowWalk_07_04.npz')

def curve(times,keys):
    """Monotone Hermite interpolation. Keep velocity through intermediate marks."""
    k,v=np.array(keys,dtype=float).T
    sec=np.diff(v)/np.diff(k)
    slopes=np.zeros(len(k))
    np.divide(2*sec[:-1]*sec[1:],sec[:-1]+sec[1:],out=slopes[1:-1],where=sec[:-1]*sec[1:]>0)
    i=np.clip(np.searchsorted(k,times,side='right')-1,0,len(k)-2)
    dt=k[i+1]-k[i];u=np.clip((times-k[i])/dt,0,1)
    return (1-smooth(u))*v[i]+smooth(u)*v[i+1]+dt*u*(1-u)*((1-u)*slopes[i]-u*slopes[i+1])

def captured(name,phase):
    data=capture[name]
    t=(phase%1)*len(data);i=int(t);v=t-i
    return data[i]*(1-v)+data[(i+1)%len(data)]*v

def make_walk(t,events,initial,turn,active,prewalk=False):
    yaw=np.radians(curve(t,turn))
    # An integer phase is left heel contact. Between heel strikes the captured
    # centre of mass keeps progressing even when both soles touch the floor.
    contacts=np.array([e[2] for e in events])
    phases=np.arange(len(events))*.5+(.5 if events[0][0]=='R' else 0.)
    keys=[(contacts[0]-1.6,phases[0]-1),(contacts[0]-.8,phases[0]-.5),
          *zip(contacts,phases),(contacts[-1]+.40,phases[-1]+.22),(contacts[-1]+.8,phases[-1]+.23)]
    phase=curve(t,keys);ankles={};marks=[];centre=[];last={s:np.array(p[:2]) for s,p in initial.items()}
    centre.append((contacts[0]-.78,(last['R']+last['L'])*.5))
    for e in events:
        last[e[0]]=np.array(e[3:5]);centre.append((e[2],(last['R']+last['L'])*.5))
    mid=np.stack([curve(t,[(at,xy[j]) for at,xy in centre]) for j in range(2)],1)
    if prewalk:
        # He is already walking when the first shot opens.
        extra=np.clip((centre[0][0]-t)*.52,0,.5)
        mid[:,1]-=extra
    posture=curve(t,active)
    for s in 'LR':
        pos=np.array(initial[s][:2]);angle=initial[s][2]
        track=np.tile([*pos,0.,0.,np.radians(angle)],(len(t),1))
        for e,contact in zip(events,phases):
            if e[0]!=s:continue
            _,lo,hi,x,y,head,height=e
            # Flat contact occurs roughly 0.2 cycles after heel contact in the capture.
            u=np.clip(phase-(contact-.80),0,1)
            samples=np.linspace(0,1,len(capture[s+'progress']))
            q,lift,roll,sway=[np.interp(u,samples,capture[s+n]) for n in ('progress','lift','pitch','out')]
            target=np.array([x,y]);distance=np.linalg.norm(target-pos)
            gain=np.clip(distance/1.28,.24,.93)
            mask=u>0
            right=np.stack([np.cos(yaw),-np.sin(yaw)],1)
            h=angle+(head-angle)*q
            track[mask,:2]=(pos+(target-pos)*q[:,None]+right*(sway*gain*.42)[:,None])[mask]
            track[mask,2]=np.maximum(0,lift[mask])*gain
            track[mask,3]=roll[mask]*np.clip(gain+.06,.30,.85)
            track[mask,4]=np.radians(h[mask])
            pos=target;angle=head
            marks.append([round(hi*24),100*x,100*y])
        # Turn on the ball of the loaded boot. Otherwise a planted sole can
        # still point down the old passage as the hips turn the other way.
        base=track[:,4].copy()
        limit=np.radians(31.)
        target_heading=yaw+limit*np.tanh((base-yaw)/limit)
        twist=target_heading-base
        lever=.105*(1.-.60*smooth(track[:,2]/.09))
        track[:,0]+=lever*(np.sin(base)-np.sin(target_heading))
        track[:,1]+=lever*(np.cos(base)-np.cos(target_heading))
        heel_release=smooth(np.abs(twist)/np.radians(48))
        track[:,2]+=.016*heel_release
        track[:,3]+=6.8*heel_release
        track[:,4]=target_heading
        ankles[s]=track
    feet_mid=(ankles['L'][:,:2]+ankles['R'][:,:2])*.5
    # Retain the actual support centres through tight pivots, where a straight
    # spline through the heel strikes would cut across the inside ankle.
    turning=smooth(np.abs(np.gradient(yaw,t))/.85)
    mid+=turning[:,None]*(feet_mid-mid)*.7
    route=np.column_stack([100*mid,np.zeros(len(t)),-np.degrees(yaw)])
    return route,ankles,yaw,posture,phase,sorted(marks)

initial={'L':(.021,2.788,0.),'R':(-.171,2.848,0.)}
start={'L':(.021,-1.66,0.),'R':(-.171,-1.19,0.)}
search_steps=[('L',0,.67,.021,-.72,0,.05),('R',0,1.44,-.175,-.25,0,.05),
              ('L',0,2.18,.014,.23,0,.05),('R',0,2.96,-.19,.67,0,.05),
              ('L',0,3.79,.002,1.08,0,.05),('R',0,4.56,-.177,1.49,0,.05),
              ('L',0,5.31,.025,1.91,0,.05),('R',0,6.05,-.166,2.29,0,.05),
              ('L',0,6.91,*initial['L'][:2],0,.05),('R',0,7.69,*initial['R'][:2],0,.05)]

def plan(times,part):
    if part=='Search':
        return make_walk(times,search_steps,start,[(0,0),(21,0)],[(0,1),(6.9,1),(7.63,.44),(8.13,0)],True)
    if part=='Recognition':
        reverse_time=38.06-times
        entered={'L':(.811,-2.884,198.),'R':(.912,-3.194,198.)}
        route,feet,yaw,motion,phase,marks=make_walk(reverse_time,return_steps,entered,
            [(-1,198),(1.55,198),(2.35,195),(3.1,184),(3.68,180),(14,180)],
            [(-1,1),(1.86,.93),(2.8,.70),(3.36,.43),(3.84,0),(14,0)])
        # A toe touching down in reverse occurs at the forward lift, not at
        # the forward heel strike or the old escape's authored beat.
        splashes=[]
        for side in 'LR':
            height=feet[side][:,2]
            for f in np.flatnonzero((height[1:]<.004)&(height[:-1]>=.004))+1:
                if motion[f]>.12:
                    splashes.append([round(times[f]*24),*(100*feet[side][f,:2])])
        return route,feet,yaw,motion,phase,sorted(splashes)
    return make_walk(times,approach,initial,[(0,0),(.48,0),(1.18,48),(1.48,74),(2.14,145),(2.89,176),(5.1,177),(7.5,179),(9.4,180),(13.4,176.5),(17.,180),(25,180)],
                     [(0,0),(.37,0),(1.13,.50),(2.62,.79),(3.61,1),(15.91,1),(16.64,.66),(17.12,.26),(17.55,0)])
