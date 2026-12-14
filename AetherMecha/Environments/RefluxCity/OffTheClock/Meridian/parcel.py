"""Sample transforms at the Delivery to Supper cut and check the hinge in motion."""
import gzip,json
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from audio import scratch,root
def read_take(take):
    with gzip.open(scratch/(take+".json.gz"),"rt") as f:
        return {k:np.asarray(v) for k,v in json.load(f)["objects"].items()}

def basis(a):
    return Rotation.from_euler("xyz",a[...,3:6]*[-1,-1,1],degrees=True)

a=read_take("Delivery")
b=read_take("Supper")
d={}
for key in ("Bruised","LeftCatch","RightCatch","Carton","Crease","Seven","Slice","Spill","Stretch","Fold","Frill"):
    x,y=a[key][-1],b[key][0]
    dx=np.linalg.norm(x[:3]-y[:3])
    angle=(basis(x).inv()*basis(y)).magnitude()
    scale=np.max(abs(np.pad(x,(0,9-len(x)),constant_values=1)-np.pad(y,(0,9-len(y)),constant_values=1))[6:])
    d[key]={"gap_mm":round(dx*10,6),"turn_degrees":round(np.degrees(angle),6),"scale_error":round(scale,6)}
    print(key,d[key])
    assert dx<.001 and abs(angle)<.001 and scale<.0001,key
for take,objects in [("Delivery",a),("Supper",b)]:
    x=objects["Carton"]
    pivot=x[:,:3]+basis(x).apply([0,16.4,5.1])
    gap=np.linalg.norm(objects["Crease"][:,:3]-pivot,axis=1)
    assert gap.max()<.0001,(take,gap.max())
    d[take+"_hinge_mm"]=round(10*gap.max(),6)
(root/"Handoff.json").write_text(json.dumps(d,indent=2)+"\n")
