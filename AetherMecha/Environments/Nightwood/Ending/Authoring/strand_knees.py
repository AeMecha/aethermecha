"""Soften the weight transfer in the beach detail shot with both foot transforms pinned."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation
from geography import shots

def ease(x):
    x=np.clip(x,0.,1.)
    return x**3*(10.-15.*x+6.*x*x)

def unit(v):
    return v/np.maximum(1.e-9,np.linalg.norm(v,axis=1))[:,None]

def refine(rows,ref,time):
    shot=next(i for i,(_,name) in enumerate(shots) if name=='feet')
    lo,hi=shots[shot][0]/24,shots[shot+1][0]/24
    mask=(time>=lo)&(time<=hi)
    t=time[mask]
    envelope=ease((t-lo)/.42)*ease((hi-t)/.42)
    n=len(t)
    memo={}
    def fk(b):
        if b not in memo:
            p,local,world=ref[b]
            if p not in ref:
                memo[b]=np.tile(world[:3],(n,1)),Rotation.from_quat(np.tile(world[3:],(n,1)))
            else:
                pos,rot=fk(p)
                v=rows[b][mask] if b in rows else np.tile(local,(n,1))
                memo[b]=pos+rot.apply(100*v[:,:3]),rot*Rotation.from_quat(v[:,3:])
        return memo[b]
    def rotate_world(b,r):
        rows[b][mask,3:]=(fk(ref[b][0])[1].inv()*r).as_quat()
        memo.pop(b,None)
    def aim(b,old,goal,rotation):
        a,c=unit(old),unit(goal)
        swing=Rotation.from_quat(np.c_[np.cross(a,c),1.+(a*c).sum(1)])
        rotate_world(b,swing*rotation)

    hips='J_Bip_C_Hips'
    phase=2*np.pi*(.527*t+.016*np.sin(.63*t)+.020*np.sin(.25*t+.3))
    chains=[]
    # Let the planted foot carry her mass while the free knee swings through.
    # Model hip travel in all three axes. The ankle and metatarsals keep their
    # captured transforms, including heel rise, toe-off and the sand contact.
    lateral=.83*np.cos(phase-1.82)
    forward=.88*np.sin(2*phase-.55)
    desired_heights=[]
    supports=[]
    for side,sign in [('L',1.),('R',-1.)]:
        bones=['J_Bip_'+side+'_'+j for j in ('UpperLeg','LowerLeg','Foot','ToeBase')]
        (hip,hr),(knee,kr),(ankle,fr),_=map(fk,bones)
        leg=knee-hip
        shin=ankle-knee
        a=np.linalg.norm(leg,axis=1)
        b=np.linalg.norm(shin,axis=1)
        angle=np.arccos(np.clip((unit(leg)*unit(shin)).sum(1),-1,1))
        local_phase=phase+(.0 if sign>0 else np.pi)
        support=.42+.34*np.cos(local_phase-1.38)
        # Broaden the small absorption after heel strike. Smoothing the bend
        # before reconstructing the knee keeps it from snapping at full reach.
        rounded=gaussian_filter1d(angle,3.25,mode='nearest')
        rounded+=np.deg2rad(4.7+3.35*np.cos(local_phase-.81))
        reach2=a*a+b*b+2*a*b*np.cos(rounded)
        dx=hip[:,0]+lateral-ankle[:,0];dy=hip[:,1]+forward-ankle[:,1]
        desired_heights.append(ankle[:,2]+np.sqrt(np.maximum(.1,reach2-dx*dx-dy*dy))-hip[:,2])
        supports.append(support)
        chains.append((bones,sign,hip,knee,ankle,hr,kr,fr,a,b,angle))
    dz=(desired_heights[0]*supports[0]+desired_heights[1]*supports[1])/(supports[0]+supports[1])
    dz=gaussian_filter1d(dz,2.4,mode='nearest')
    shift=np.c_[lateral,forward,np.clip(dz,-2.65,1.)]*envelope[:,None]
    # Stay safely inside the IK reach of both legs without flattening the knee.
    for _ in range(3):
        for _,_,h,_,ankle,_,_,_,a,b,_ in chains:
            v=h+shift-ankle
            excess=np.maximum(0,np.linalg.norm(v,axis=1)-(a+b-.08))
            shift-=unit(v)*excess[:,None]
    rows[hips][mask,:3]+=.01*fk(ref[hips][0])[1].inv().apply(shift)
    memo.clear()
    for bones,sign,h,k,ankle,hr,kr,fr,a,b,oldbend in chains:
        upper,knee,foot,toe=bones
        start=fk(upper)[0]
        line=ankle-start
        axis=unit(line)
        length=np.linalg.norm(line,axis=1)
        old_axis=unit(ankle-h)
        oldpole=unit((k-h)-old_axis*((k-h)*old_axis).sum(1)[:,None])
        # A slight outward arc of the swinging knee clears the stance leg.
        angle=np.deg2rad(sign*(2.2+3.4*np.cos(phase+(.0 if sign>0 else np.pi)+.92)))*envelope
        pole=Rotation.from_rotvec(axis*angle[:,None]).apply(oldpole)
        side=unit(pole-axis*(pole*axis).sum(1)[:,None])
        adjacent=(a*a-b*b+length*length)/(2*length)
        leg=axis*adjacent[:,None]+side*np.sqrt(np.maximum(0.,a*a-adjacent*adjacent))[:,None]
        aim(upper,k-h,leg,hr)
        aim(knee,ankle-k,line-leg,kr)
        rotate_world(foot,fr)
        actual=fk(foot)[0]
        error=np.linalg.norm(actual-ankle,axis=1).max()
        bend=np.arccos(np.clip((unit(leg)*unit(line-leg)).sum(1),-1,1))
        before,after=[np.percentile(np.abs(np.diff(np.rad2deg(b),n=2)),95) for b in (oldbend,bend)]
        print(upper,'maximum ankle drift cm',error,'95th percentile knee acceleration deg/sample^2',before,after)
        assert error<.012 and np.all(np.isfinite(rows[knee][mask]))
    return [hips]+[b for c in chains for b in c[0][:3]]
