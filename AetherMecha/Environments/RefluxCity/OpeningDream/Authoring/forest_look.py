"""Aim a return glance through the camera from the fitted footfall, in forest-local centimetres."""
import numpy as np
from scipy.spatial.transform import Rotation as R
def ease(x):
    x=np.clip(x,0,1)
    return x*x*(3-2*x)
def return_glance(t,route,rig,tracks):
    samples=[]
    for f,seconds in enumerate(t):
        x,y,z,yaw=route[f]; actor=R.from_euler('z',yaw,degrees=True)
        slide=ease((seconds-.22)/3.95)
        camera=np.array([-224.,320.,153.])*(1-slide)+np.array([-48.,133.,149.])*slide
        def joint(n):
            parent,rest,_=rig[n];row=tracks[n][f] if n in tracks else rest
            pos,rot=np.array(row[:3]),R.from_quat(row[3:7])
            if parent not in rig:return np.array([x,y,z])+actor.apply(pos),actor*rot
            pp,pq=joint(parent)
            return pp+pq.apply(pos*100),pq*rot
        def angle_to_lens(n):
            pos,q=joint(n);rest=R.from_quat(rig[n][2][3:7])
            facing=(q*rest.inv()).apply([0.,1.,0.]);target=camera-pos
            az=lambda v:np.degrees(np.arctan2(v[1],v[0]))
            el=lambda v:np.degrees(np.arctan2(v[2],np.linalg.norm(v[:2])))
            return (az(target)-az(facing)+180)%360-180,el(target)-el(facing),facing
        def swivel(n,az,el,forward):
            _,q=joint(n);_,parent=joint(rig[n][0])
            right=np.cross(forward,[0.,0.,1.]);right/=np.linalg.norm(right)
            delta=R.from_euler('z',az,degrees=True)*R.from_rotvec(right*np.radians(el))
            tracks[n][f][3:7]=(parent.inv()*delta*q).as_quat().round(8).tolist()
        head='J_Bip_C_Head'
        for n,portion,delay in [('J_Bip_C_Chest',.12,1.25),('J_Bip_C_UpperChest',.12,1.07),('J_Bip_C_Neck',.31,.91),(head,.87,.83)]:
            az,el,v=angle_to_lens(head)
            weight=portion*ease((seconds-delay)/1.83)
            swivel(n,az*weight,el*weight,v)
        for side in 'LR':
            n='J_Adj_'+side+'_FaceEye';az,el,v=angle_to_lens(n)
            weight=ease((seconds-.71)/.52)
            swivel(n,np.clip(az,-11.5,11.5)*weight,np.clip(el,-7,7)*weight,v)
        eyes=np.mean([joint('J_Adj_'+s+'_FaceEye')[0] for s in 'LR'],axis=0)
        opening=np.array([1.,-6.,142.])+(np.array([20.,12.,144.])-np.array([1.,-6.,142.]))*ease((seconds+.1)/2.98)
        center=ease((seconds-.53)/2.25);aim=opening*(1-center)+(eyes+[0,0,-1.3])*center
        samples.append([*camera,*aim,*eyes])
    return np.round(samples,6).tolist()

