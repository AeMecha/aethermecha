"""Crouched resting anatomy and the weight of the listening forelimb, in tunnel centimetres."""
import numpy as np

def crouch(vertices):
    # Landmark pairs map the existing sculpt, including its attached wire and armor,
    # through the same continuous deformation. The planted toes retain their spread.
    pairs=[((0,-19,75),(-4,-22,53)),((0,-9,112),(-5,5,83)),((0,-4,124),(-6,15,96)),
           ((0,21,148),(-9,49,113)),((0,-24,130),(-6,-5,108)),
           ((-30,-3,129),(-36,32,96)),((-48,-5,77),(-69,54,63)),((-58,21,26),(-72,79,34)),
           ((-62,25,15),(-74,84,25)),((-65,37,4),(-77,97,16)),
           ((30,-3,129),(28,15,107)),((43,10,92),(56,-3,77)),((55,36,41),(47,40,55)),
           ((59,40,30),(49,47,46)),((59,49,19),(49,59,39))]
    for side in (-1,1):
        dy=9 if side>0 else -6
        pairs.extend([((side*12,-18,77),(side*17-4,-21,53)),
                      ((side*(31 if side>0 else 26),13+dy,48+dy*.23),(side*40,30+dy,39+dy*.23)),
                      ((side*30,-10+dy,14),(side*36,-12+dy,13)),
                      ((side*34,13+dy,6),(side*40,12+dy,6)),((side*33,26+dy,4),(side*40,26+dy,4))])
    source,target=np.array(pairs,dtype=float).transpose(1,0,2)
    def distance(a,b):return np.linalg.norm(a[:,None]-b[None,:],axis=2)
    aff=np.c_[np.ones(len(source)),source]
    system=np.block([[distance(source,source),aff],[aff.T,np.zeros((4,4))]])
    coef=np.linalg.solve(system,np.r_[target-source,np.zeros((4,3))])
    pts=np.asarray(vertices,dtype=float);out=[]
    for batch in np.array_split(pts,max(1,len(pts)//10000)):
        out.extend(batch+np.c_[distance(batch,source),np.ones(len(batch)),batch]@coef)
    return out

def brace_delta(v):
    x,y,z=np.asarray(v).T
    def fall(cx,cy,cz,rx,ry,rz):return np.exp(-((x-cx)/rx)**2-((y-cy)/ry)**2-((z-cz)/rz)**2)
    hand=fall(-74,85,25,26,35,32);elbow=fall(-69,54,63,20,24,26)
    shoulder=fall(-36,32,96,31,29,25);chest=fall(-4,9,85,40,34,30)
    return np.c_[-2.8*elbow-1.3*shoulder,1.3*hand+4.1*elbow+2.*chest, -6.8*hand-5.4*elbow+5.1*shoulder-.8*chest]

