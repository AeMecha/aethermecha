"""Work in the EX-47E palm frame. Centre the captive lower foreleg between opposed pads."""
import json
from bisect import bisect_right
from pathlib import Path

from relief_grapple_motion import ramp,rig

def free_pose(d,j,f,sign,g):
    # Stagger the leading fingers, then let the thumb oppose them from the far side.
    catch=sign==1 and 350<=f<=424
    hold=ramp(f,363,375)*(1-ramp(f,398,403)) if catch else 0.
    delayed=rig(2,max(350,f-(d%3)))[-1] if catch else g
    bend=(8 if j==0 else 19)+(36 if j==0 else 54)*delayed
    if d==4:
        pitch=-sign*(37 if j==0 else bend)
        yaw=sign*46 if j==0 else 0.
        return (pitch+(67 if j==0 else 75)*hold,yaw-(58 if j==0 else 0)*hold)
    return -sign*(bend-(10 if j==0 else 15)*hold),0.


# Per-digit tangencies solved against the actual animated foreleg and the
# original industrial phalanges. Distances are in the palm's local centimetres.
pad_keys={int(k):v for k,v in json.loads((Path(__file__).resolve().parents[1]/'Source/Relief/ForelegPadContacts.json').read_text()).items()}
marks=sorted(pad_keys)
def pad(d,f,k):
    i=bisect_right(marks,f)
    if i==0:return pad_keys[marks[0]][d][k]
    if i==len(marks):return pad_keys[marks[-1]][d][k]
    a,b=marks[i-1:i+1]
    return pad_keys[a][d][k]+(pad_keys[b][d][k]-pad_keys[a][d][k])*(f-a)/(b-a)

def finger_pose(d,j,f,sign,g):
    pitch,yaw=free_pose(d,j,f,sign,g)
    if sign==1 and 358<=f<=409:
        blend=ramp(f,358,361)*(1-ramp(f,402,409))
        pitch+=(pad(d,f,j)-pitch)*blend
    return pitch,yaw

def knuckle_shift(d,f,sign):
    if sign!=1 or f<358 or f>409:return 0.
    return pad(d,f,3)*ramp(f,358,361)*(1-ramp(f,402,409))
