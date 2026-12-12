"""Fitted mechanical pieces follow individual bones on the walking revenant."""
import math
import numpy as np

def fittings(emit,tube,wire,lens):
    def armor(zs,centre_x,start,stop,bone,brushed=False):
        a=np.radians(np.linspace(start,stop,21));grid=[]
        for z,rx,ry,xoff,yoff in zs:
            grid.append(np.c_[centre_x+xoff+rx*np.sin(a),yoff+ry*np.cos(a),z+1.5*np.cos(2.2*a+.35)])
        v=np.array(grid);faces=[]
        for i in range(len(zs)-1):
            for j in range(len(a)-1):
                k=i*len(a)+j;faces.append((k,k+1,k+1+len(a),k+len(a)))
        emit('Plate' if not brushed else 'Steel',v.reshape(-1,3),faces,bone)
        for row in (v[0],v[-1]):tube(row,np.full(len(row),.18),'Steel',bone,8)
        for j in (1,-2):
            for r in (1,-2):lens(v[r,j],[.34,.28,.36],'Copper',bone,10,6)
    for z,r in [(75.4,6.24),(58.5,4.95)]:
        armor([(z+.75,r,5.5,0,1.),(z+.46,r+.13,5.64,0,1.),(z-.9,r+.10,5.62,0,1.),(z-1.25,r,5.49,0,1.)],
              -9.4,-132,153,'thigh-1')
    armor([(82,5.3,4.1,0,.7),(79,6.3,5.45,0,.8),(74,6.4,5.63,0,.8),(68,5.0,4.63,.2,.8)],-9.4,-139,-49,'thigh-1')
    armor([(52,3.6,3.4,.1,1.),(49.5,4,4.03,0,1.),(46,4.48,4.23,0,.8),(43,3.6,3.95,0,.6)],
          -9.2,-90,62,'thigh-1')
    armor([(37.5,3.2,2.9,-.1,.5),(35,4.15,4.1,0,.6),(27,4.32,4.41,-.35,.0),(17,3.15,3.9,-.5,0),(9.1,2.8,3.2,.25,0)],
          -9,-143,46,'shin-1')
    for z,r in ((31.3,4.45),(14.6,3.6)):
        armor([(z+.8,r,4.28,-.2,.35),(z+.46,r+.12,4.45,-.2,.35),(z-.52,r+.11,4.39,-.2,.35),(z-.8,r,4.28,-.2,.35)],-9,-151,88,'shin-1')
    # The other thigh is largely open. Two rods and a slotted plate follow the femur.
    armor([(81,3.65,3.,0,.6),(77.2,4.32,3.76,.15,1.),(72.4,3.9,3.45,.1,.85),(66.7,2.95,2.78,0,.8)],9.,22,149,'thigh1',True)
    for j in range(3):
        wire([[10+j*.68,2.3-j,70],[11.4+j*.9,2.1-j,63],
              [10.5+j*.7,1.3-j,55.5],[10.4+j*.46,.7-j,47]],.28+.08*j,'Wire' if j%2 else 'Bionics','thigh1',26)
    for k in range(3):
        z=43.4-1.17*k
        wire([[7,2.7,z],[8.8,4.15,z-.34],[11.45,3.46,z-.26],[13.1,1.63,z+.1]],.38,'Steel','shin1',18)
    # A dark rim at the torn mechanical collar, with small attachment lugs.
    for j in range(3):
        wire([[-13.6+j*.55,2.3,133.3],[-10.8+j*.46,5.8,135.1],[-6.6+j*.48,6.35,134.85],
              [-2.9+j*.55,7.5,132.9]],.37 if j==0 else .22,'Steel' if j==0 else 'Wire','trunk',22)
    for j in range(6):
        z=119.+2.35*j
        wire([[-2.1,13.20-.16*j,z],[-1.32,13.7-.24*j,z+.46],[-.61,13.42-.21*j,z+.46],
              [.1,12.85-.23*j,z+.08]],.22,'Bionics','trunk',12)
    for j in range(3):
        z=119.-j*1.85
        wire([[-14.,2+j*.5,z+3],[-13.84,7.1,z+.1],[-10.15,11.85,z-1.95],[-6,12.6,z+.20],[-2.3,13.,z+1.42]],
             .85 if j==0 else .49,'Plate' if j in (0,2) else 'Steel','trunk',27,10)
    # Short fretting strands and seams cross the skin, then disappear under its edge.
    for a,b in [((-12.3,9.1,128.),(-10.7,11.7,126.4)),((-6,12.5,130.),(-4.2,12.5,128.5)),
                ((-11.8,4.5,70.5),(-8.8,6.5,69.7)),((-12.,4.2,65.),(-10,5.9,63.7))]:
        A=np.array(a);B=np.array(b);joint='trunk' if A[2]>100 else 'thigh-1'
        wire([A,(A+B)/2+[0,.37,.23],B],.15,'Seam',joint,13)

def half_cuirass(trunk, emit, tube, lens):
    """Form the cuirass on the deformed skin, from the back clasp to the sternum."""
    def sample(height, across):
        v, u = np.clip([height, across], 0, 1) * (np.array(trunk.shape[:2]) - 1)
        i, j = np.minimum([int(v), int(u)], np.array(trunk.shape[:2]) - 2)
        dv, du = v - i, u - j
        row = (1-du)*trunk[i,j] + du*trunk[i,j+1]
        next_row = (1-du)*trunk[i+1,j] + du*trunk[i+1,j+1]
        tangent = (1-dv)*(trunk[i,j+1]-trunk[i,j]) + dv*(trunk[i+1,j+1]-trunk[i+1,j])
        normal = np.cross(tangent, next_row-row)
        normal /= max(np.linalg.norm(normal), 1.e-8)
        return row + dv*(next_row-row), normal

    def panel(u, v, lip=0.):
        t = .035 + .936*u
        dome = np.sin(np.pi*u)**1.4
        upper = .363 - .178*dome + .014*np.cos(2*np.pi*u)
        lower = .55 + .092*dome - .033*u
        p, normal = sample(upper + (lower-upper)*v, t)
        return p + normal*(1.03 + .58*dome*np.sin(np.pi*v) + lip)

    # The overlapping leaves form a single opaque covering with fine metal hems.
    for u0,u1 in [(0.,.33),(.321,.70),(.69,1.)]:
        ts = np.linspace(u0,u1,20)
        vs = np.linspace(0,1,13)
        grid = np.array([[panel(u,v,.17*(1-(u-u0)/(u1-u0))**3) for u in ts] for v in vs])
        ix = np.arange((len(vs)-1)*len(ts)).reshape(-1,len(ts))[:,:-1].ravel()
        faces = np.stack([ix,ix+1,ix+1+len(ts),ix+len(ts)],axis=1)
        emit('Cuirass',grid.reshape(-1,3),faces,'trunk')
        for row in (grid[0],grid[-1]):
            tube(row,np.full(len(row),.25),'Bionics','trunk',9)
        rim=grid[:,0]
        tube(rim,np.full(len(rim),.12),'Bionics','trunk',7)
        for row in (grid[2],grid[-3]):
            lens(row[2],[.32,.26,.29],'Copper','trunk',10,6)
    # Raised inlays follow the bowl and turn up at the clasp like the reference.
    for band in (.61,.83):
        arc=np.array([panel(u,band-.13*np.sin(np.pi*u),.29) for u in np.linspace(.07,.96,35)])
        tube(arc,np.full(len(arc),.25 if band>.7 else .16),'Steel','trunk',9)
    # A narrow articulated strap ties the outboard leaf back to the shoulder.
    s = np.linspace(0,1,20)
    def strap_edge(width):
        side=[]
        for k in s:
            surface,normal=sample(.285*(1-k)+.026*k, .46-.17*k+width)
            side.append(surface+.62*normal)
        return np.array(side)
    rails=[strap_edge(-.034),strap_edge(.034)]
    emit('Plate',np.concatenate(rails),[(k,k+1,k+21,k+20) for k in range(19)],'trunk')
    for r in rails:tube(r,np.full(len(r),.13),'Steel','trunk',7)

