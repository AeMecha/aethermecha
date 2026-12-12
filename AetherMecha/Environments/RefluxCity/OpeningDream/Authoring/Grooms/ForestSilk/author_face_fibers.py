"""Trace individual hairs across the original VRoid hairstyle in its UV direction."""
import bpy,numpy as np,sys,json,subprocess,tempfile
from pathlib import Path
from collections import defaultdict
out=Path(sys.argv[-2]);writer=sys.argv[-1]
original=bpy.data.objects['Hair001'];mesh=original.data
surface=np.array([list(original.matrix_world@v.co) for v in mesh.vertices])
uv=np.zeros((len(surface),2))
for loop in mesh.loops:uv[loop.vertex_index]=mesh.uv_layers.active.data[loop.index].uv
root=list(range(len(surface)))
def parent(i):
    while root[i]!=i:
        root[i]=root[root[i]];i=root[i]
    return i
for e in mesh.edges:
    a,b=e.vertices;root[parent(a)]=parent(b)
islands=defaultdict(list)
for i in range(len(surface)):islands[parent(i)].append(i)
arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
marks=json.loads((out/'Lhaeira_SkeletonReference.json').read_text())
pair=[n for n in marks if n in arm.data.bones]
basis=np.linalg.lstsq([list(arm.matrix_world@arm.data.bones[n].head_local)+[1.] for n in pair],[marks[n] for n in pair],rcond=None)[0]
rng=np.random.default_rng(90147)
u=np.linspace(0,1,33)[None,:]
points=[];widths=[];labels=[]
def emit(p,g,width,diam_range):
    count=len(p)
    p=p@basis[:3]+basis[3]
    diameter=width*rng.uniform(*diam_range,(count,1))*(.88+.12*np.sin(np.pi*u))*(1-.94*u**2.2)
    points.append(p.astype('<f4'));widths.append(diameter.astype('<f4'));labels.extend([g]*count)
for vertices in islands.values():
    if len(vertices)<12:continue
    ids=np.array(vertices)
    levels=np.round(uv[ids,1],5)
    rows=[ids[levels==v] for v in sorted(set(levels),reverse=True)]
    if min(map(len,rows))!=3:raise ValueError((len(vertices),list(map(len,rows))))
    grid=surface[np.array([row[np.argsort(uv[row,0])] for row in rows])]
    count=142
    lane=(np.arange(count)[:,None]+rng.uniform(0,1,(count,1)))/count
    w=np.clip(2*lane+.032*np.sin(2*np.pi*u+rng.uniform(0,6.28,(count,1)))*np.sin(np.pi*u),0,1.9999)
    # Soften the pointed strip ends with a distribution of fiber lengths.
    tip_length=rng.uniform(.87,.998,(count,1))-.070*abs(2*lane-1)**1.5
    run=u*tip_length
    row=np.minimum(run*(len(grid)-1),len(grid)-1.00001);a=row.astype(int);b=w.astype(int)
    def cross(j):return grid[j,b]*(1-(w-b)[...,None])+grid[j,b+1]*(w-b)[...,None]
    p=cross(a)*(1-(row-a)[...,None])+cross(a+1)*(row-a)[...,None]
    normal=p-[0,.003,1.516];normal[:,:,2]=np.maximum(normal[:,:,2],.002)
    normal/=np.maximum(np.linalg.norm(normal,axis=2,keepdims=True),.0001)
    phase=rng.uniform(0,2*np.pi,(count,1))
    fly=rng.random((count,1))<.115
    lift=.00055+rng.uniform(0,.0018,(count,1))+(.0012+fly*.0055)*np.sin(np.pi*run)**1.3
    p+=normal*lift[...,None]
    p[:,:,0]+=(.0013+fly*.004)*np.sin(4.7*run+phase)*run**1.3
    p[:,:,2]+=.0022*np.sin(4.1*run+phase)*run**1.4
    emit(p,8,.0205,(.60,1.26))
# Fine side hairs continue up into the part that is visible during the tight push-in.
# Adjacent roots share an envelope, but have independent tip lengths and crests.
for side in [-1.,1.]:
    for tuft in range(66):
        n=8
        s=rng.random()
        r=rng.uniform(0,1,(n,1))
        f=u*rng.uniform(.66,1.04,(n,1))
        phase=rng.uniform(0,6.28,(n,1))
        ang=.82+.86*s + .055*(r-.5)
        polar=.62+1.13*np.minimum(f/.54,1)+(r-.5)*.035
        envelope=(1-np.cos(np.clip((f-.22)/.78,0,1)*np.pi))*.5
        start=ang+.21*np.sin(np.pi*f)
        x=side*(.112*np.sin(polar)*np.sin(start)+(.022+.073*s+.023*r)*envelope)
        y=.004-.110*np.sin(polar)*np.cos(start)+(.024+.072*s)*envelope
        z=1.519+.129*np.cos(polar)-(.17+.15*(1-s)+.055*r)*envelope
        x+=side*(.0035+.002*r)*np.sin(6*f+phase)*f
        z+=.006*np.sin(f*5.8+phase)*f
        emit(np.stack([x,y,z],axis=-1),9,.020,(.56,1.30))
p=np.concatenate(points);w=np.concatenate(widths)
(out/'Lhaeira_SilkDetailGroups.bin').write_bytes(bytes(labels))
with tempfile.NamedTemporaryFile(suffix='.raw') as f:
    np.array(p.shape[:2],dtype='<i4').tofile(f);p.tofile(f);w.tofile(f);f.flush()
    subprocess.run([writer,f.name,str(out/'GR_Lhaeira_Fringes.abc')],check=True)
print('FACE FIBERS',p.shape)
