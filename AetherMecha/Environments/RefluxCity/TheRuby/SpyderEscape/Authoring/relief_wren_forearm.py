"""Give Wren's elbow a hinge plane and share palm roll along the forearm."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as R
from relief_survivor_motion import fk, unit, weighted, toward, gate

def projected(v,axis):
    return unit(v-axis*np.sum(v*axis,axis=-1,keepdims=True))

def align_roll(axis,from_v,to_v):
    a=projected(from_v,axis);b=projected(to_v,axis)
    return np.arctan2(np.sum(axis*np.cross(a,b),axis=1),np.sum(a*b,axis=1))

def fit(sk,tr,part):
    for side in 'LR':
        k='J_Bip_'+side+'_'
        upper,lower,hand,mid=[k+b for b in ('UpperArm','LowerArm','Hand','Middle1')]
        root='J_Bip_C_UpperChest'
        pos,q=fk(sk,tr,[mid,root])
        wanted=q[hand]
        upper_axis=unit(pos[lower]-pos[upper]);fore=unit(pos[hand]-pos[lower])
        rest=lambda name:np.array(sk[name][2][:3])
        orient=lambda name:R.from_quat(sk[name][2][3:7])
        bind_upper=unit(rest(lower)-rest(upper));bind_fore=unit(rest(hand)-rest(lower))
        # The bent elbow points the crease toward the hand. On near-straight
        # frames, carry the reference crease with the chest to avoid pole flips.
        bend=projected(fore,upper_axis)
        ref_front=np.array([0.,-1.,0.])
        chest_turn=q[root]*orient(root).inv()
        carry=toward(chest_turn.apply(bind_upper),upper_axis)*chest_turn
        ref=projected(carry.apply(ref_front),upper_axis)
        angle=np.rad2deg(np.arccos(np.clip(np.sum(fore*upper_axis,axis=1),-1.,1.)))
        roll=align_roll(upper_axis,ref,bend)
        roll=gaussian_filter1d(np.unwrap(roll)*gate(angle,9.,29.),1.1)
        up=R.from_rotvec(upper_axis*roll[:,None])*carry
        fore_from_upper=up.apply(bind_fore)
        neutral=toward(fore_from_upper,fore)*up
        one=np.ones(len(fore));weighted(sk,tr,upper,up*orient(upper),one)
        # Retain the fingertip direction at contact, with a soft wrist elsewhere.
        base=neutral*orient(hand)
        refheading=base.apply(orient(hand).inv().apply(unit(rest(mid)-rest(hand))))
        oldheading=wanted.apply(orient(hand).inv().apply(unit(rest(mid)-rest(hand))))
        swing=toward(refheading,oldheading)
        mag=np.maximum(swing.magnitude(),1.e-8)
        offer=gate(np.arange(len(fore)),126,150) if part=='Exit' and side=='L' else np.zeros(len(fore))
        limit=np.deg2rad(22.+6.*offer)
        swing_amt=(1.-offer)*np.minimum(1.,limit/mag)+offer
        limited=R.from_rotvec(swing.as_rotvec()*swing_amt[:,None])
        raw=align_roll(refheading,base.apply(orient(hand).inv().apply(ref_front)),
                       swing.inv().apply(wanted.apply(orient(hand).inv().apply(ref_front))))
        raw=np.unwrap(raw)
        raw-=2*np.pi*np.round(np.median(raw)/(2*np.pi))
        desired=(1.-offer)*np.clip(raw,-np.deg2rad(85.),np.deg2rad(85.))+offer*raw
        twist=np.clip(gaussian_filter1d(desired*.85,1.),-np.deg2rad(73.),np.deg2rad(73.))
        arm_q=R.from_rotvec(fore*twist[:,None])*neutral*orient(lower)
        weighted(sk,tr,lower,arm_q,one)
        end=limited*R.from_rotvec(refheading*desired[:,None])*base
        # Once the clasp is set, rotate the forearm under the planted palm.
        weighted(sk,tr,hand,end,one)
        weighted(sk,tr,hand,wanted,offer)
        new,_=fk(sk,tr,[mid])
        print(part,side,'max wrist path change cm',round(np.linalg.norm(new[hand]-pos[hand],axis=1).max(),3))

