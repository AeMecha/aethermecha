"""Blender background script. Sample the original styled locks in skeletal reference space."""
import bpy, sys, json, subprocess, tempfile
from pathlib import Path
import numpy as np

person, marks_path, writer, destination = sys.argv[sys.argv.index('--')+1:]
is_jay = person == 'Jay'
arm = next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
marks = json.loads(Path(marks_path).read_text())
names = [n for n in marks if n in arm.data.bones and np.linalg.norm(marks[n])>0]
src = np.array([list(arm.matrix_world@arm.data.bones[n].head_local)+[1.] for n in names])
target = np.array([marks[n] for n in names])
basis = np.linalg.lstsq(src,target,rcond=None)[0]
assert np.max(np.linalg.norm(src@basis-target,axis=1))<.15, (basis,src@basis-target)
rng=np.random.default_rng(738 if is_jay else 442)
points=[]; widths=[]
steps=26 if is_jay else 34
phase=np.linspace(0,1,steps)[None,:]
def fibers(grid,count,kind):
    rows,cols,_=grid.shape
    if grid[0,:,2].mean()<grid[-1,:,2].mean():
        grid=grid[::-1]
    t=phase*rng.uniform(.87,1.012,(count,1))
    index=np.clip(t*(rows-1),0,rows-1.00001)
    row=index.astype(int); rf=(index-row)[...,None]
    lanes=(np.arange(count)[:,None]+rng.random((count,1)))/count
    cluster=np.sin(lanes*8*np.pi)
    u=(lanes+.032*cluster*np.sin(phase*np.pi)+rng.uniform(-.025,.025,(count,1))*np.sin(phase*np.pi*2))*(cols-1)
    u=np.clip(u,0,cols-1.00001);col=u.astype(int);uf=(u-col)[...,None]
    low=grid[row,col]*(1-uf)+grid[row,col+1]*uf
    high=grid[row+1,col]*(1-uf)+grid[row+1,col+1]*uf
    pos=low*(1-rf)+high*rf
    normal=pos-np.array([0,.004,1.656 if is_jay else 1.517])
    normal[:,:,2]=np.maximum(normal[:,:,2],0)
    normal/=np.maximum(np.linalg.norm(normal,axis=2,keepdims=True),.0001)
    fly=rng.random((count,1))<.075
    lift=(.0016+rng.random((count,1))*.002+(.001+fly*.005)*np.sin(np.pi*phase))*np.minimum(1,phase*9+.25)
    pos+=normal*lift[...,None]
    if kind=='mantle':
        # Carry longer locks out behind her shoulder. Front locks keep their face-framing part.
        pos[:,:,0]+=(.062+.028*cluster)*phase**1.8
        pos[:,:,1]+=(.035+.012*np.sin(phase*4.5+lanes*9))*phase**1.65
    if kind=='short':
        pos+=normal*(fly*.006*phase**1.4)[...,None]
    if kind=='temple':
        pos[:,:,0]+=np.sign(pos[:,:1,0])*.020*phase**1.8
    pos[:,:,0]+=fly*.003*np.sin(phase*4+lanes*6)*phase
    p=pos@basis[:3]+basis[3]
    diameter=rng.uniform(.023,.047,(count,1))*(.82+.18*np.sin(np.pi*phase))*(1-.91*phase**2.7)
    points.append(p.astype('<f4'));widths.append(diameter.astype('<f4'))
for obj in sorted(bpy.context.scene.objects,key=lambda o:o.name):
    if obj.type!='MESH':continue
    n=obj.name
    if is_jay:
        if len(obj.data.vertices)!=288 or not any(s in n for s in ('Fringe |','Crown |','Occipital layer')):continue
        cols=9;count=50 if 'wisp' in n else 125;kind='short'
    else:
        if n.startswith('Mantle lock'):cols,count,kind=5,173,'mantle'
        elif n.startswith('Face lock'):cols,count,kind=5,125,'temple'
        elif n.startswith('Fine fringe'):cols,count,kind=4,74,'fringe'
        else:continue
    grid=np.array([list(obj.matrix_world@v.co) for v in obj.data.vertices]).reshape(-1,cols,3)
    fibers(grid,count,kind)
if not is_jay:
    # Loose temple locks arc behind the helix. Layer their root positions, crests
    # and lengths so the rim light catches a few isolated strands above the shoulder.
    for j in range(18):
        t=np.linspace(0,1,36)[:,None];w=np.linspace(-1,1,5)[None,:]
        phi=rng.uniform(-1.5,1.5)
        root=np.array([rng.uniform(.054,.091),rng.uniform(.009,.049),rng.uniform(1.55,1.595)])
        length=rng.uniform(.27,.47)
        x=root[0]+.040*np.sin(t*np.pi)+length*t**1.47
        y=root[1]+.075*np.sin(np.minimum(1,t*2.2)*np.pi/2)+.04*t
        z=root[2]-(.13+.022*j/18)*np.sin(np.minimum(1,t*2.0)*np.pi/2)**1.25-rng.uniform(.090,.22)*t+.035*np.sin(t*7.2+phi)*t
        width=(.0015+.005*np.sin(t*np.pi)**.8)*(1-t**2.7)
        grid=np.stack((x+width*w*.4,y+width*w*.70,z+width*w),axis=-1)
        fibers(grid,74 if j%3 else 42,'wind')
    # Combed fibers along the original VRoid scalp cap, parted behind the fringe.
    for angle in np.linspace(-np.pi,np.pi,47,endpoint=False):
        rows,columns=22,5
        t=np.linspace(0,1,rows)[:,None];w=np.linspace(-1,1,columns)[None,:]
        end=1.59+.62*np.sin(angle)**2+.34*np.cos(angle)
        a=angle+.10*w+.12*np.sin(np.pi*t)*np.sign(np.sin(angle))
        polar=.12+t*(end-.12)
        grid=np.stack((.111*np.sin(polar)*np.sin(a),.003+.113*np.sin(polar)*np.cos(a),1.517+.135*np.cos(polar)+np.zeros_like(a)),axis=-1)
        fibers(grid,102,'crown')
pts=np.concatenate(points);wd=np.concatenate(widths)
dst=Path(destination)
with tempfile.NamedTemporaryFile(prefix=person+'_fibers_',suffix='.raw') as raw:
    np.array(pts.shape[:2],dtype='<i4').tofile(raw);pts.tofile(raw);wd.tofile(raw)
    raw.flush()
    subprocess.run([writer,raw.name,str(dst)],check=True)
print('STRAND_RESULT',person,pts.shape,pts.min((0,1)),pts.max((0,1)))
