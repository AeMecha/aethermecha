"""Film-space blocking for Unit Two's pickup. Positions are cm in the marked hull's bay."""
from pathlib import Path
import json
import math
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation
from relief_grapple_motion import ramp

# Hip travel and chassis angles. Brace on the left foot, widen the right stance,
# unload the knees, then drive the load over the planted right foot.
marks=np.array([
 (350, 0,  0,  0,   0,  0,  0),
 (355,-5, -2, -3,   2, -1, -2),
 (364, 9,-10,-19,  -5,  4,  8),
 (373,19,-15,-28,  -8,  5, 12),
 (382,12, -3, -9,  -3,  1, -1),
 (390,-7,  9,  9,   7, -5,-13),
 (394,-9, 11,  7,   8, -6,-16),
 (398,-3,  6,  1,   5, -3,-10),
 (405,22,-20,-30, -12,  8, 18),
 (409,24,-23,-35, -13,  9, 20),
 (416,12,-10,-16,  -6,  3, 10),
 (424, 0,  0,  0,   0,  0,  0)],float)

curve=PchipInterpolator(marks[:,0],marks[:,1:],axis=0)
hip_pivot=np.array([0.,0.,195.])
def body_pose(frame):
    dx,dy,dz,roll,pitch,yaw=curve(np.clip(frame,350,424))
    t=frame/24.
    neutral=np.array([.9*math.sin(.65*t+1),0,.72*math.sin(.85*t+1)])
    R=Rotation.from_euler('xyz',[-roll-.17*math.sin(.72*t+1),-pitch,yaw+1.28*math.sin(.83*t+1)],degrees=True)
    return np.array([dx,dy,dz])+neutral+hip_pivot-R.apply(hip_pivot),R

def to_scene(vertices,frame):
    tr,R=body_pose(frame)
    return R.apply(vertices)+tr

def quat_row(p,R):
    roll,pitch,yaw=R.as_euler('xyz',degrees=True)
    return [*map(float,p),-roll,-pitch,yaw]

def swing_rotation(rest,posed):
    a=rest/np.linalg.norm(rest);b=posed/np.linalg.norm(posed)
    cross=np.cross(a,b);sin=np.linalg.norm(cross)
    if sin<1.e-8:return Rotation.identity()
    return Rotation.from_rotvec(cross/sin*math.atan2(sin,np.dot(a,b)))

def export():
    here=Path(__file__).resolve().parents[1]/'Source/Relief'
    pivots={n:np.array(v) for n,v in json.loads((here/'LoadBearingPivots.json').read_text()).items()}
    rows={}
    for frame in range(350,425):
        tr,R=body_pose(frame)
        row={'Hull':quat_row(tr,R)}
        for side in ('Port','Starboard'):
            hip,knee,foot=[pivots[n+side] for n in ('Thigh','Shin','Foot')]
            A=to_scene(hip,frame)
            # Right foot takes a short outward step while the other stays planted.
            shift=ramp(frame,352,368)-ramp(frame,413,424) if side=='Starboard' else 0.
            lift=9.*(math.sin(math.pi*ramp(frame,352,368))**2+math.sin(math.pi*ramp(frame,413,424))**2) if side=='Starboard' else 0.
            B=foot+[shift*25,-shift*14,lift]
            yaw=6.*shift;footrot=Rotation.from_euler('z',yaw,degrees=True)
            d=B-A;length=np.linalg.norm(d);axis=d/length
            thigh=knee-hip;shin=foot-knee;l,m=np.linalg.norm(thigh),np.linalg.norm(shin)
            assert abs(l-m)<length<l+m,(frame,side,length)
            along=(l*l-m*m+length*length)/(2*length)
            pole=R.apply(thigh);pole-=axis*np.dot(pole,axis);pole/=np.linalg.norm(pole)
            K=A+axis*along+pole*np.sqrt(l*l-along*along)
            qa=swing_rotation(thigh,K-A);qb=swing_rotation(shin,B-K)
            row['Thigh'+side]=quat_row(A,qa);row['Shin'+side]=quat_row(K,qb)
            row['Foot'+side]=quat_row(B,footrot)
            ram=pivots['Ram'+side]
            row['Ram'+side]=quat_row(A+qa.apply(ram-hip),qa)
            assert abs(np.linalg.norm(K-A)-l)<.001 and abs(np.linalg.norm(B-K)-m)<.001
        rows[frame]=row
    (here/'LoadBearingPerformance.json').write_text(json.dumps(rows,separators=(',',':')))
if __name__=='__main__':export()

