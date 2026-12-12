"""Sample individual fibers along Neoma's hand-combed original locks, fitted to her UE bind."""
import bpy,sys,json,numpy as np
from pathlib import Path
base=Path(__file__).resolve().parents[1];d=base/'Source'
bpy.ops.wm.open_mainfile(filepath='/mnt/MECHA/AetherMecha/Characters/Neoma/Neoma.blend')
rig=json.loads((d/'Neoma_Transit_bind.json').read_text())
arm=bpy.data.objects['Armature']
names=[n for n in rig if n.startswith('J_Bip_') and n in arm.data.bones]
a=np.array([list(arm.matrix_world@arm.data.bones[n].head_local) for n in names]);b=np.array([rig[n][2][:3] for n in names])
a0,b0=a.mean(0),b.mean(0);u,s,v=np.linalg.svd((a-a0).T@(b-b0));m=(u@v)*(s.sum()/((a-a0)**2).sum())
assert np.linalg.norm((a-a0)@m+b0-b,axis=1).max()<.15
rng=np.random.default_rng(1270);all_p=[];all_w=[];count=25;v=np.linspace(0,1,count)
for o in bpy.data.objects:
    name=o.name
    matches=[(key,cols,rows,density) for key,cols,rows,density in [('Loose back layer',6,40,94),('Combed half-up',7,39,184),('Temple taper',5,21,82),('Half ponytail',5,34,80)] if name.startswith(key)]
    if not matches:continue
    key,cols,rows,density=matches[0]
    data=np.array([list(o.matrix_world@vtx.co) for vtx in o.data.vertices]).reshape(rows+1,cols+1,3)
    for j in range(density):
        u0=np.clip((j+rng.random())/density+.019*np.sin(v*4+rng.random()*6),.0001,.9999)
        q=u0*cols;c=q.astype(int);a=q-c
        f=v*rows*rng.uniform(.89,1.);ri=np.minimum(f.astype(int),rows-1);a2=f-ri
        gather=lambda col:(1-a2[:,None])*data[ri,col]+a2[:,None]*data[ri+1,col]
        path=gather(c)*(1-a[:,None])+gather(c+1)*a[:,None]
        # Split the flat surface into 3D fibers, widening loose masses at the tips.
        lateral=gather(c+1)-gather(c);tangent=np.gradient(path,axis=0);normal=np.cross(tangent,lateral);normal/=np.maximum(1.e-8,np.linalg.norm(normal,axis=1,keepdims=True))
        center=np.array([0,.012,1.50]);orient=normal*(np.where(((path-center)*normal).sum(1)>=0,1,-1))[:,None]
        phase=rng.uniform(0,6.28);lengths=key!='Combed half-up'
        lift=.0004+rng.uniform(.0001,.0028)*np.sin(np.pi*v)**.85
        path+=orient*lift[:,None]
        if key in ('Temple taper','Loose back layer'):
            # Strays lift away from the locks and taper to different lengths.
            strength=rng.uniform(.001,.013) if rng.random()<.26 else rng.uniform(.0005,.004)
            fade=np.sin(.70*np.pi*v)**1.4
            path+=orient*(strength*fade)[:,None]
            path[:,0]+=rng.uniform(-.014,.014)*v**1.7
            path[:,1]+=rng.uniform(-.009,.009)*v**1.55
        if lengths:
            path[:,0]+=(.0028*np.sin(v*8.+phase)+.0016*np.sin(v*15.+phase*2))*v**1.42
            path[:,1]+=.0019*np.sin(v*9.5+phase)*v**1.65
        else:path[:,2]+=.0006*np.sin(v*6+phase)*np.sin(np.pi*v)
        all_p.append((path-a0)@m+b0)
        all_w.append(rng.uniform(.023,.049)*(1-.85*v**1.18)*(.70+.30*np.minimum(1,v*8)))
# Fine traveling hairs soften the frontal edge of the swept-back sections.
# Sample the original curved scalp first, then let the ends fall free at the temples.
cap=next(o for o in bpy.data.objects if o.name.startswith('Swept hairline'))
surf=np.array([list(cap.matrix_world@vx.co) for vx in cap.data.vertices]).reshape(23,101,3)
def on_scalp(theta,h):
    gx=(theta/(2*np.pi)+.5)*100
    gy=np.clip(h,0,1)*22
    i=np.floor(gx).astype(int)%100;j=np.minimum(np.floor(gy).astype(int),21)
    du=(gx-np.floor(gx))[:,None];dv=(gy-j)[:,None]
    return ((1-du)*surf[j,i]+du*surf[j,i+1])*(1-dv)+((1-du)*surf[j+1,i]+du*surf[j+1,i+1])*dv
for side in (-1,1):
    for i in range(510):
        temple=i<145
        a=rng.uniform(.58,1.1) if temple else rng.uniform(.015,.95)
        theta=side*(a+rng.uniform(.20,.66)*v+.022*np.sin(v*5+a)*v)
        h=rng.uniform(.08,.25)*(1-v)**1.5
        line=on_scalp(theta,h)
        normal=line-np.array([0,.012,1.504]);normal/=np.linalg.norm(normal,axis=1,keepdims=True)
        line+=normal*(.0018+rng.uniform(.001,.004)*np.sin(v*np.pi))[:,None]
        length=rng.uniform(.018,.108) if temple else rng.uniform(.001,.013)*(1+a*.55)
        line[:,2]-=length*v**1.55
        line[:,0]+=side*length*.12*np.sin(v*4)*v
        line[:,1]-=rng.uniform(.001,.009)*v**1.5
        all_p.append((line-a0)@m+b0)
        all_w.append(rng.uniform(.011,.024)*(1-.86*v**1.1))
binary=Path(sys.argv[sys.argv.index('--')+1])
with binary.open('wb') as f:
    f.write(np.array([len(all_p),count],'<i4').tobytes());f.write(np.array(all_p,'<f4').tobytes());f.write(np.array(all_w,'<f4').tobytes())
print('Baked',len(all_p),'strands of',count,'samples')

