"""Local corrections in actor space. No edits to either imported skeleton."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as R

def normalize(a):
    return a/np.maximum(1.e-6,np.linalg.norm(a,axis=1)[:,None])

def elbow_plane(pole,shoulder,wrist,metacarpal,fraction):
    # For a fixed shoulder and wrist the admissible elbows lie on a circle.
    # Rotate its pole toward the palm tangent only as far as the ribs permit.
    axis=normalize(wrist-shoulder)
    def project(v):
        return v-(v*axis).sum(1)[:,None]*axis
    u=normalize(project(pole))
    v=normalize(project(-metacarpal))
    side=np.cross(axis,u)
    angle=np.arctan2((side*v).sum(1),(u*v).sum(1))
    # Suppress unstable pole rotations near a straight arm or an opposing pole.
    gain=np.clip((2.92-abs(angle))/.85,0,1)
    delta=np.clip(angle,-1.10,1.10)*gain*fraction
    delta=gaussian_filter1d(delta,1.3)
    return u*np.cos(delta[:,None])+side*np.sin(delta[:,None])

def pronate(fk,bind,replace,n,palm):
    # Least twist swing from the elbow, followed by pronation about the
    # actual elbow/wrist axis. Restore the hand in component space after it.
    arm=n+'LowerArm'
    wrist=n+'Hand'
    axis=normalize(fk(wrist)[0]-fk(arm)[0])
    lower=fk(arm)[1]
    q=(palm*bind(wrist).inv()*bind(arm)*lower.inv()).as_quat()
    a=2*np.arctan2((q[:,:3]*axis).sum(1),q[:,3])
    a=(a+np.pi)%(2*np.pi)-np.pi
    a=np.clip(a,-1.58,1.58)*np.clip((np.pi-abs(a))/.69,0,1)
    twist=gaussian_filter1d(a,1.65)*.64
    replace(arm,R.from_rotvec(axis*twist[:,None])*lower)
    replace(wrist,palm)
