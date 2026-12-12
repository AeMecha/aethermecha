"""Distance-field sculpt of a crouched, cable-bound humanoid and its articulated skull.
Run with NumPy and scikit-image. All design dimensions are tunnel centimetres."""
from pathlib import Path
import sys,numpy as np
from skimage.measure import marching_cubes
dest=Path(sys.argv[1]);dest.mkdir(exist_ok=True)
def unit(v):return v/np.linalg.norm(v)
class Sculpt:
    def __init__(self,lo,hi,scale):
        self.lo=np.array(lo);self.step=scale
        ax=[np.arange(a,b+d,d,dtype=np.float32) for a,b,d in zip(lo,hi,[scale]*3)]
        self.xyz=np.meshgrid(*ax,indexing='ij',sparse=True);self.field=np.full([len(a) for a in ax],100,np.float32)
    def ovoid(self,c,r,up=(0,0,1),k=1.4,cut=False):
        z=unit(np.array(up,dtype=float));x=unit(np.cross([0,1.,0],z)) if abs(z[1])<.98 else unit(np.cross([0,0,1.],z));y=np.cross(z,x)
        # Evaluate each feature in its own bounding box.
        bound=max(r)+k+3;sl=tuple(slice(max(0,int((v-bound-l)/self.step)),int((v+bound-l)/self.step)+2) for v,l in zip(c,self.lo))
        a=[p[tuple(sl[i] if p.shape[i]>1 else slice(None) for i in range(3))]-v for p,v in zip(self.xyz,c)]
        def along(axis):return sum(q*e for q,e in zip(a,axis))
        d=(np.sqrt(sum((along(ax)/radius)**2 for ax,radius in zip((x,y,z),r)))-1)*min(r)
        field=self.field[sl];prev=-field if cut else field;h=np.maximum(k-np.abs(prev-d),0)/k
        val=np.minimum(prev,d)-k*h*h*.25;self.field[sl]=-val if cut else val
    def orbit(self,side):
        # Broad orbital entrance with a flattened roof, medial wall, and recessed apex.
        x,y,z=self.xyz
        depth=np.clip((y-6.2)/7.7,0,1)
        lateral=side*x-(8.4+.35*depth)
        height=z-10.5+.105*lateral
        width=2.2+3.8*depth
        h=2.1+2.95*depth
        cross=((abs(lateral/width)**2.75+abs(height/h)**2.75)**(1/2.75)-1)*h
        hollow=np.maximum(cross,6.2-y)
        self.field=np.maximum(self.field,-hollow)
    def muscle(self,a,b,width,depth,k=2.4):
        a,b=np.array(a),np.array(b);self.ovoid((a+b)*.5,(width,depth,np.linalg.norm(b-a)*.55),b-a,k)
    def skin(self,name,detail):
        x,y,z=self.xyz
        # Uneven fascia: broad scars, fine furrows and asymmetry survive grazing light.
        self.field+=detail*(.49*np.sin(.29*x+.22*z+1.4*np.sin(.13*y))*.65*np.sin(.34*y-.12*z)+.20*np.sin(.81*x+.53*y-.42*z)*np.cos(.63*z+.16*x)+.20*np.sin(.12*x-.32*y+.41*z))
        v,faces,_,_=marching_cubes(self.field,0,spacing=(self.step,)*3,allow_degenerate=False)
        np.savez_compressed(dest/(name+'.npz'),vertices=v+self.lo,faces=faces)
head=Sculpt((-22,-21,-10),(22,24,39),.32)
head.ovoid((.4,-2,15.8),(16.3,14.5,21),(.03,-.15,1))
head.ovoid((0,2.9,9.6),(14.2,13.0,13.3));head.ovoid((0,9.8,1.),(10.4,8.7,6.4))
for side in (-1,1):
    h=side
    head.muscle((h*3,13.0,13.5),(h*14,9.2,18.0),3.1,4.1,1.2)
    head.muscle((h*7.0,13.1,6.2),(h*15.3,5.6,10.8),2.8,2.9)
    head.muscle((h*13,-3,6),(h*9,9,-3),3.1,2.7)
    head.orbit(side)
    head.ovoid((h*15,3.7,10.6),(2.6,4.4,5.2),k=1.1,cut=True)
head.muscle((0,12.8,17),(-.4,17,4.3),2,2.2,1.7)
for s in (-1,1):head.ovoid((s*2.1,16,3),(1.32,3.5,2.25),(s*.24,.17,1),k=.3,cut=True)
head.skin('cranium',1.)
jaw=Sculpt((-19,-12,-23),(19,21,6),.32)
for s in (-1,1):
    jaw.muscle((s*13.8,-2.2,2.1),(s*12.6,2.8,-13.6),3.0,3.7,1.8)
    jaw.muscle((s*12.6,2.6,-13.1),(s*9.0,11.8,-15.4),1.55,1.8,.85)

jaw.skin('mandible',.62)
body=Sculpt((-79,-51,-3),(82,60,158),.84)
body.ovoid((0,-19,75),(17,12.5,16),(.03,.16,1));body.muscle((0,-18,77),(1,-8,111),12.7,11.1,4)
body.ovoid((0,-9,112),(25.5,16,26),(-.07,.29,1),4);body.muscle((0,-4,123),(-1,17,150),10.5,11,4)
for s in (-1,1):
    dy=9 if s==1 else -6
    body.muscle((s*8,-12,123),(s*28,-3,129),9.3,10.8,4)
    body.muscle((s*3,6,118),(s*22,2,126),6.1,8.4,3.)
    hip=(s*12,-18,77);knee=(s*(26 if s<0 else 31),13+dy,48+dy*.23);ank=(s*30,-10+dy,14)
    body.muscle(hip,knee,10,10.5,4.4);body.ovoid(knee,(6.6,8.2,7.5))
    body.muscle(knee,ank,6.1,7.8,3);body.muscle(ank,(s*34,18+dy,7),6,6.5);body.ovoid((s*34,13+dy,6),(6.2,12.5,4.8))
    sh=(s*30,-3,129);el=(s*(43 if s>0 else 48),1+dy,83+dy);wr=(s*(55 if s>0 else 58),27+dy,32+dy)
    body.ovoid(sh,(12,12.2,13));body.muscle(sh,el,7.5,8.1,3.2);body.ovoid(el,(6.7,5.4,6))
    body.muscle(el,wr,5.8,6.4,3.4);body.muscle(wr,(wr[0]+s*4,wr[1]+4,wr[2]-11),4.8,4.5)
body.skin('husk',1.3)

