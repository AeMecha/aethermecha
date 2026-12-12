"""Add the performance accents to the existing native takes without moving either planted foot."""
import numpy as np
from scipy.spatial.transform import Rotation as R
from relief_cues import rounds
from relief_elbow import read,turn,store
def perform(i):
 sk,f,d,tracks=read('ShiftWatch','Watch'+str(i));bones=['J_Bip_C_UpperChest','J_Bip_C_Neck','J_Bip_R_Hand','J_Bip_L_Hand']
 hits=rounds(i)
 for j in range(min(hits)-1,max(hits)+9):
  impulse=sum(np.exp(-(j-h)*.72) for h in hits if 0<=j-h<8)
  if impulse<.001:continue
  for b,deg in zip(bones,[2.0,-.85,.65,.43]):turn(sk,tracks,j,b,R.from_euler('x',deg*impulse,degrees=True))
 store(f,d,tracks,bones)
if __name__=='__main__':
 for i in range(6):perform(i)

