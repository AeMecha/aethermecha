"""Uneven ballast deposits, chipped fan castings and pressure relief spigots."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ballast import surface
from service_layout import vents,outlet
src=Path(__file__).with_name('tunnel.py').read_text()
exec(src[:src.index('\nrotor()')])
import numpy as np
rng.seed(25401)
def stone(x,y,z,rad,mat):
    n=rng.choice([4,5,5,6]);phase=rng.random()*pi;aspect=rng.uniform(.45,1.15);twist=rng.uniform(-.33,.33)
    lo=[];hi=[]
    for j in range(n):
        a=phase+j*2*pi/n;r=rad*rng.uniform(.68,1.18)
        lo.append((x+r*cos(a),y+r*aspect*sin(a),z-.003))
        hi.append((x+r*.61*cos(a+twist),y+r*.59*aspect*sin(a+twist),z+rad*rng.uniform(.22,.55)))
    for j in range(n):g.face([lo[j],lo[(j+1)%n],hi[(j+1)%n],hi[j]],mat)
    g.face(hi,mat)
for k in range(8):
    g=Batch();start=-26+k*15.6;stop=start+15.6
    nx,ny=84,122
    xs=np.linspace(-5.31,5.31,nx+1);ys=np.linspace(start,stop,ny+1)
    xx,yy=np.meshgrid(xs,ys);zz=.01*surface(xx,yy)
    # One continuous, welded, UV-mapped surface per section, with matching edges.
    gv=[(x,-y,z) for x,y,z in zip(xx.flat,yy.flat,zz.flat)]
    g.v.extend(gv);g.materials.append('Ballast')
    for b in range(ny):
        for a in range(nx):
            i=b*(nx+1)+a
            face=(i,i+nx+1,i+nx+2,i+1)
            g.faces.append(face);g.uv.extend([(gv[j][0]*.58,-gv[j][1]*.58) for j in face]);g.mi.append(0)
    for i in range(1450):
        x=rng.uniform(-5.13,5.13);y=rng.uniform(start,stop);z=surface(x,y)*.01
        if z<.007:continue
        large=abs(x)>1.4 and rng.random()<.102
        rad=rng.uniform(.045,.105) if large else rng.uniform(.009,.045)
        stone(x,y,z,rad,rng.choice(['GreyChip','Coal','GreyChip','OxideChip']))
    g.save('SM_DT_Ballast'+str(k+1).zfill(2))

# Five broad, swept and pitched paddles. Thick edges and raised ribs catch light
# over a turn. The blade circle sits entirely in front of the backing plate.
g=Batch(); tube((-.035,0,0),(.035,0,0),.206,'FanCast',40)
for k in range(5):
    phase=k*2*pi/5
    def blade(rad,tang,depth):
        a=phase+tang
        return V((depth,rad*cos(a),rad*sin(a)))
    rows=[]
    for rad,angle,width in [(.165,0,.16),(.38,.06,.26),(.61,.16,.335),(.81,.29,.31),(.908,.35,.252)]:
        row=[blade(rad,angle+width*b,.046*b+.012*cos(b*pi/2)) for b in [-1,-.50,0,.5,1]]
        rows.append(row)
    for j in range(len(rows)-1):
        for n in range(4):
            face=[rows[j][n],rows[j+1][n],rows[j+1][n+1],rows[j][n+1]]
            g.face(face,'FanStripe' if j==3 and k==0 else 'FanCast')
            g.face([p+V((-.018,0,0)) for p in face[::-1]],'FanCast')
    for edge in [0,4]:
        cable([row[edge] for row in rows],.014,'BladeEdge',6)
    cable([row[2]+V((.017,0,0)) for row in rows[:-1]],.014,'BladeEdge',6)
    cable([row[2]-V((.029,0,0)) for row in rows[:-1]],.014,'BladeEdge',6)
    for dep in [-.049,.047]:
        p=blade(.158,0,dep);tube(p,p+V((.008,0,0)),.023,'BladeEdge',6)
for start,end,r in [(-.074,-.037,.18),(.037,.074,.18)]:
 tube((start,0,0),(end,0,0),r,'BladeEdge',36)
g.save('SM_DT_ServiceRotor')
g=Batch()
for side,y,z in vents:
    x,_,out_z=outlet(side,y,z)
    inner=side*(4.98 if z>3 else 4.30)
    tube((inner,y,z),(x+side*.12,y,z),.063,'Iron',14)
    tube((x+side*.38,y,z),(x+side*.33,y,z),.102,'Oxide',16)
    pts=[(x+side*(.12-.12*sin(j*pi/16)),y,z+.09*(1-cos(j*pi/16))) for j in range(9)]
    cable(pts,.055,'Iron',12)
    tube((x+side*.04,y,out_z),(x,y,out_z),.065,'Brass',14)
    tube((x,y,out_z),(x-side*.009,y,out_z),.042,'Cable',14)
g.save('SM_DT_ReliefSpouts')
