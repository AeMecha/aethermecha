"""Carry the palm on the forearm, with a small wrist bend and forearm pronation."""
import numpy as np
from scipy.spatial.transform import Rotation as R
def natural_hand(fore,fore_ref,hand_ref,rest_palm,distal,gesture,roll_degrees,limit_degrees):
 distal=distal/np.linalg.norm(distal);gesture=gesture/np.linalg.norm(gesture)
 roll=R.from_rotvec(distal*np.deg2rad(roll_degrees))
 fore=roll*fore
 carried=fore*fore_ref.inv()
 palm=carried.apply(rest_palm);palm/=np.linalg.norm(palm)
 # A forearm may have a slight resting angle relative to the metacarpals.
 cross=np.cross(distal,gesture);angle=np.arccos(np.clip(distal@gesture,-1,1))
 bend=R.from_rotvec(cross/max(np.linalg.norm(cross),1.e-8)*min(angle,np.deg2rad(limit_degrees)))
 goal=bend.apply(distal);axis=np.cross(palm,goal)
 arc=R.from_rotvec(axis/max(np.linalg.norm(axis),1.e-8)*np.arccos(np.clip(palm@goal,-1,1)))
 return fore,arc*carried*hand_ref
