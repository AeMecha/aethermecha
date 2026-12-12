"""Rebuild the ushering arm from its own bind pose, with one consistent elbow plane."""
import numpy as np
from scipy.spatial.transform import Rotation as R
from relief_elbow import pose,read
from relief_vroid_motion import toward,mix,axes
from relief_cues import citizen,soldier,ramp
def solve(sk,tr,changed):
    cs,_,_,ct=read('Sample3','Resident9')
    arm,elbow,hand=['J_Bip_L_'+k for k in ('UpperArm','LowerArm','Hand')]
    yaw=R.from_euler('z',176,degrees=True)
    for f in range(105,202):
        strength=ramp(f,105,128)*(1-ramp(f,178,202))
        c,rot=pose(sk,tr,f);a=c[arm];original={n:tr[n][f,3:7].copy() for n in (arm,elbow,hand)}
        wrist=yaw.inv().apply(np.array(citizen(9,f/24))+pose(cs,ct,f)[0][elbow]+[10,-1.5,0]-soldier(1,f/24))
        # Keep the elbow beside the ribs as the hand eases off the near elbow. The open palm then describes one shallow arc.
        wave=ramp(f,141,157)
        target=(1-wave)*wrist+wave*(a+[12,6,-43]);target[2]+=7.0*np.sin(wave*np.pi);target[1]-=8.0*np.sin(wave*np.pi)
        axis=target-a;dist=np.linalg.norm(axis);axis/=dist
        upper=np.linalg.norm(c[elbow]-a);lower=np.linalg.norm(c[hand]-c[elbow])
        dist=np.clip(dist,abs(upper-lower)+2,upper+lower-2)
        along=(dist*dist+upper*upper-lower*lower)/(2*dist)
        pole=np.array([.28,-.57,-.93]);pole-=axis*np.dot(axis,pole);pole/=np.linalg.norm(pole)
        joint=a+along*axis+np.sqrt(max(0,upper*upper-along*along))*pole
        rest={n:R.from_quat(sk[n][2][3:7]) for n in (arm,elbow,hand)}
        axis0=np.array(sk[elbow][2][:3])-sk[arm][2][:3];axis1=np.array(sk[hand][2][:3])-sk[elbow][2][:3]
        q0=toward(axis0,joint-a)*rest[arm]
        arm_swing=q0*rest[arm].inv()
        q1=toward(arm_swing.apply(axis1),a+axis*dist-joint)*arm_swing*rest[elbow]
        # Keep the wrist in line with the forearm rather than inheriting the previous point pose.
        direction=(a+axis*dist-joint)/lower
        invite=ramp(f,124,139)*(1-ramp(f,145,157))
        direction=direction+np.array([.08,-.12-.48*invite,-.06+.26*invite]);direction/=np.linalg.norm(direction)
        finger=np.array(sk['J_Bip_L_Middle1'][2][:3])-sk[hand][2][:3]
        across=np.array(sk['J_Bip_L_Index1'][2][:3])-sk['J_Bip_L_Little1'][2][:3]
        q2=R.from_matrix(axes(direction,[.10,.88,.28+.32*wave])@axes(finger,across).T)*rest[hand]
        for n,target_q,parent in [(arm,q0,rot[sk[arm][0]]),(elbow,q1,q0),(hand,q2,q1)]:
            tr[n][f,3:7]=mix(original[n],(parent.inv()*target_q).as_quat(),strength);changed.add(n)
