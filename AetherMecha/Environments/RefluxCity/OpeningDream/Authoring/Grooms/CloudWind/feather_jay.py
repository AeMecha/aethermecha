"""Author Jay's cloud-shot groom from the approved scalp and the original comb direction."""
import bpy,json,sys,tempfile,subprocess
import numpy as np
from pathlib import Path

reference,writer,output=sys.argv[sys.argv.index('--')+1:]
rng=np.random.default_rng(431801); K=32
t=np.linspace(0,1,K)[None,:]
points=[];diameters=[]
arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
marks=json.loads(Path(reference).read_text())
names=[n for n in marks if n in arm.data.bones and np.linalg.norm(marks[n])]
rest=np.array([list(arm.matrix_world@arm.data.bones[n].head_local)+[1] for n in names])
dest=np.array([marks[n] for n in names]);basis=np.linalg.lstsq(rest,dest,rcond=None)[0]
assert np.max(np.linalg.norm(rest@basis-dest,axis=1))<.15

def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),.00001)
def radial(p):
    v=(p-np.array([0,.003,1.643]))/np.array([.116,.126,.133])
    v[...,2]=np.maximum(-.12,v[...,2])
    return unit(v)
def sample(grid,along,across,periodic=False):
    nr,nc,_=grid.shape
    a=along*(nr-1);i=np.clip(np.floor(a).astype(int),0,nr-2)
    b=across*(nc if periodic else nc-1);j=np.floor(b).astype(int)
    if not periodic:j=np.clip(j,0,nc-2)
    f=(a-i)[...,None];h=(b-j)[...,None]
    lo=grid[i,j%nc]*(1-h)+grid[i,(j+1)%nc]*h
    hi=grid[i+1,j%nc]*(1-h)+grid[i+1,(j+1)%nc]*h
    return lo*(1-f)+hi*f
def world_grid(obj,nrow,ncol):
    return np.array([list(obj.matrix_world@v.co) for v in obj.data.vertices]).reshape(nrow,ncol,3)
def write(p,width):
    n=len(p)
    # Root emerges gently. The final quarter tapers individually to a subpixel point.
    profile=(.74+.26*np.minimum(t/.12,1))*(1-.963*t**2.45)
    widths=rng.uniform(width*.72,width*1.18,(n,1))*profile
    points.append((p@basis[:3]+basis[3]).astype('<f4'));diameters.append(widths.astype('<f4'))

# Comb continuous fibers over the actual scalp, including the crown and between the locks.
cap=world_grid(next(o for o in bpy.context.scene.objects if o.name.startswith('Covered crown')),28,100)
for bundle in range(168):
    n=83;az=(bundle+rng.random((n,1)))/168
    front=np.cos((az-.5)*2*np.pi)
    root=rng.uniform(.014,.19,(n,1))
    end=np.clip(rng.normal(.97,.060,(n,1))-.074*np.maximum(front,0),.76,1.06)
    along=root+(end-root)*t
    sweep=.038+.033*np.maximum(front,0)+.014*np.sin(az*2*np.pi)
    across=az-sweep*(1-t**1.25)+.007*np.sin(t*np.pi*1.1+az*8)*np.sin(t*np.pi)
    p=sample(cap,along,across,True)
    p+=radial(p)*(.001+.0024*np.sin(np.pi*t)+rng.uniform(-.0006,.0013,(n,1)))[...,None]
    write(p,.026)
# Brush the outer shape in small overlapping locks. Split tips fan along each
# lock's own tangent, with smooth length variation inside a clump.
for index,obj in enumerate(sorted(bpy.context.scene.objects,key=lambda o:o.name)):
    name=obj.name
    if not name.startswith(('Crown |','Fringe |','Occipital layer')):continue
    grid=world_grid(obj,32,9)
    front=name.startswith('Fringe');crown=name.startswith('Crown')
    if grid[0,:,2].mean()<grid[-1,:,2].mean():grid=grid[::-1]
    lane_axis=unit((grid[:,8]-grid[:,0]).copy())
    # The authored cards converge at the tip. Keep the final useful cross section as a tangent.
    wing=lane_axis[-7]
    end=grid[-1,4];az=np.arctan2(end[0],-(end[1]-.003))
    for sub in range(7):
        n=36 if front else 31;middle=(sub+.52)/7
        u0=rng.normal(middle,.074,(n,1));phase=rng.uniform(-1.8,1.8)
        rake=rng.uniform(-.011,.011)
        u=u0+.034*np.sin(t*np.pi*1.4+phase)*np.sin(np.pi*t)
        if front:
            # Stagger the curtain over his right brow; open the other eye at the temple.
            across_right=np.exp(-((az+.37)/.49)**2)
            open_eye=np.exp(-((az-.34)/.31)**2)
            length=.955+.076*across_right-.019*open_eye+.063*np.sin(sub*1.91+index*.73)
        else:length=.97+.084*np.sin(sub*1.92+index*.82)
        along=t*(length+rng.normal(0,.033,(n,1)))
        p=sample(grid,along,np.clip(u,0,1))
        # As the tips emerge, each small tuft divides without hard triangular outlines.
        fan=(.014*(middle-.5)+rake)*(t**1.85)
        p+=wing[None,None,:]*(fan+(u0-middle)*.017*t**1.55)[...,None]
        p+=radial(p)*((.0015+.0025*np.sin(np.pi*t)+(.0015+.005*(.5+.5*np.sin(index+sub*2.3)))*t**1.45+rng.uniform(-.0012,.0018,(n,1))*t))[...,None]
        if front:
            p[:,:,2]-=.0075*across_right*t**1.8
            p[:,:,2]+=.0040*open_eye*t**1.8
        write(p,.025)
    # Fine detached tips emerge smoothly from the parent lock, toes of the
    # fringe angled away from the skin. Longer ones break the crown silhouette.
    for sub in range(2):
        n=13;u0=rng.uniform(.12,.88);phase=rng.uniform(-np.pi,np.pi)
        u=u0+rng.normal(0,.047,(n,1))+.03*np.sin(t*np.pi)
        p=sample(grid,t*rng.uniform(.95,1.12,(n,1)),np.clip(u,0,1))
        spread=.008+.009*rng.random()
        p+=wing*(t**1.9*(spread*np.sin(phase)+rng.normal(0,.0015,(n,1))))[...,None]
        p+=radial(p)*((.0014+(.009 if front else .016)*t**1.8+.004*np.sin(np.pi*t)))[...,None]
        if crown:p[:,:,2]+=.008*t**2
        write(p,.017)
# Shorter overlapping locks pick up the cheek rim light and cover the hollow
# at the temple. The ends approach the jaw at slightly different heights.
for sign in (-1,1):
    for layer in range(2):
        for lock in range(13):
            along=lock/12
            n=72 if layer==0 else 35
            lane=np.clip(rng.normal(0,.28,(n,1)),-.85,.85)
            rake=np.sin(lock*2.4+layer)
            tz=1.545+.021*along+.009*rake+.008*layer
            def mark(x,y,z):return np.array([sign*x,y,z])[None,None,:]
            v0=mark(.080+.004*layer,-.058+.088*along,1.699+.015*along)
            v1=mark(.119+.004*layer,-.071+.098*along,1.677)
            v2=mark(.108+.003*layer,-.057+.1*along,1.597+.014*along)
            v3=mark(.082+.009*along,-.047+.101*along,tz)
            u=(t*rng.normal(1.,.055,(n,1)))[...,None]
            p=(1-u)**3*v0+3*u*(1-u)**2*v1+3*u**2*(1-u)*v2+u**3*v3
            p[:,:,1]+=.014*lane*(.75+.25*np.sin(t*np.pi))+.0022*np.sin(lock+t*3)*t
            p[:,:,0]+=sign*(.0019*np.cos(lane*3)+.003*lane*t)
            p[:,:,2]+=.0025*lane*np.sin(np.pi*t)
            write(p,.022 if layer==0 else .0175)
# Flyaways break the silhouette at the part when viewed against the cloud.
for j in range(85):
    n=9;az=rng.random();start=rng.uniform(.12,.42);end=rng.uniform(.80,1.)
    sweep=rng.uniform(.042,.096)
    p=sample(cap,start+t*(end-start+rng.normal(0,.022,(n,1))),az-sweep*(1-t**1.12)+rng.normal(0,.0018,(n,1)),True)
    p+=radial(p)*((.002+.006*np.sin(t*np.pi)+.004*t+(.007+.008*rng.random())*t**2.4))[...,None]
    write(p,.016)
p=np.concatenate(points);w=np.concatenate(diameters)
with tempfile.NamedTemporaryFile(suffix='.raw') as f:
    np.array(p.shape[:2],dtype='<i4').tofile(f);p.tofile(f);w.tofile(f);f.flush()
    subprocess.run([writer,f.name,output],check=True)
print('CLOUD FIBRES',p.shape,'width range in cm',w.min(),w.max())
