"""Register the captive foreleg in the moving palm coordinate system."""
import math
import numpy as np
from relief_grapple_motion import rig

def rotation(axis,angle):
    a=np.array(axis,dtype=float);a/=np.linalg.norm(a);x,y,z=a
    k=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return np.eye(3)+math.sin(angle)*k+(1-math.cos(angle))*(k@k)

# Register the animal's left foreleg along the row of knuckles. Its trunk hangs
# below the coupler; during the throw its weight can still pendulum about that limb.
forearm=np.array([-5.,33.,-40.])
along=forearm/np.linalg.norm(forearm)
mass=np.array([64.,-45.,22.])
down=mass-along*np.dot(mass,along);down/=np.linalg.norm(down)
basis=np.stack([np.cross(along,-down),along,-down])
anchor=np.array([-71.1,67.8,47.9])
socket=np.array([-10.7,-.5,-30.1])

def hand_frame(f):
    _,wr,_,_,yaw,pitch,_=rig(2,f)
    return np.asarray(wr),rotation([0,0,1],math.radians(yaw))@rotation([1,0,0],math.radians(-pitch))

