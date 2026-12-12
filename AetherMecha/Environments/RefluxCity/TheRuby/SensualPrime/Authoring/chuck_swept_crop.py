"""Fit a recessed crop to Chuck's own scalp and sample swept fibers in SkeletalMesh space."""
import json, math, subprocess
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

CENTER=np.array([-.0005,-.006,1.636])
SEG=144
SOURCES=Path(__file__).resolve().parents[1]/'Source'
def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-9)
def cap_obj():return next(o for o in bpy.context.scene.objects if 'silver crop' in o.name)
def coordinates(o):return np.array([o.matrix_world@v.co for v in o.data.vertices])

def fit_cap():
    cap=cap_obj()
    old=coordinates(cap)[:-1].reshape(24,SEG,3)
    scalpverts=[];tris=[]
    for n,slot in [('Face','Chuck_Face'),('Body','Chuck_Skin')]:
        o=bpy.data.objects[n];m=o.data;m.calc_loop_triangles();base=len(scalpverts)
        pts=coordinates(o);scalpverts.extend(map(tuple,pts))
        for t in m.loop_triangles:
            if m.materials[t.material_index].name!=slot:continue
            ids=list(t.vertices);x,y,z=pts[ids].mean(0)
            if z<1.55 or (abs(x)>.088 and z<1.636 and y>-.026):continue
            tris.append([i+base for i in ids])
    tree=BVHTree.FromPolygons(scalpverts,tris,all_triangles=True)
    az=np.linspace(-np.pi,np.pi,SEG,endpoint=False)
    bounds=old[-1,:,2]+.002+.010*(1-np.exp(-(np.abs(az)/.195)**1.3))*np.exp(-(az/.90)**4)+.009*np.exp(-((np.abs(az)-.82)/.31)**2)
    # A narrow central point gives way quickly to bare temples, as in the portrait.
    bounds+=.018*(1-np.exp(-np.abs(az)/.09))*np.exp(-(az/.46)**4)-.004*np.exp(-(az/.065)**2)
    caps=[]
    for j in range(24):
        row=[]
        for i,z in enumerate(bounds):
            # Resample along the fitted meridian, preserving the original crown and UV seams.
            stop=np.interp(z,old[::-1,i,2],np.arange(23,-1,-1))
            at=(j/23)*stop;k=min(int(at),22);p=old[k,i]+(at-k)*(old[k+1,i]-old[k,i])
            d=unit(p-CENTER);hit=tree.ray_cast(Vector(CENTER+d*.26),Vector(-d),.218)[0]
            if hit is None:hit=p-.005*d
            skin=np.asarray(hit);dense=min(1.,(23-j)/2.)
            row.append(skin+d*(.00020+.0016*dense))
        caps.append(row)
    world=np.vstack((np.array(caps).reshape(-1,3),np.mean(caps[0],axis=0,keepdims=True)))
    inv=np.linalg.inv(np.array(cap.matrix_world))
    cap.data.vertices.foreach_set('co',((world@inv[:3,:3].T+inv[:3,3]).astype('f')).ravel())
    cap.data.update()
    edge=world[-SEG-1:-1]
    theta=np.arctan2(edge[:,0]-CENTER[0],CENTER[1]-edge[:,1])
    order=np.argsort(theta)
    (SOURCES/'HandoffCast/Chuck_CropEdge.json').write_text(json.dumps(np.column_stack((theta[order],edge[order,2])).round(7).tolist()))
    bpy.data.objects.remove(next(o for o in bpy.context.scene.objects if 'Clipped gray locks' in o.name),do_unlink=True)

def sample(arm,dest):
    grid=coordinates(cap_obj())[:-1].reshape(24,SEG,3)
    rig=json.loads((SOURCES/'Chuck_exit_rig.json').read_text())['bones']
    names=['J_Bip_'+n for n in ('C_Head','C_Hips','L_UpperArm','R_UpperArm','L_Hand','L_Foot','R_ToeBase','L_Eye','R_Eye') if 'J_Bip_'+n in rig and 'J_Bip_'+n in arm.data.bones]
    src=np.array([list(arm.matrix_world@arm.data.bones[n].head_local)+[1.] for n in names])
    target=np.array([rig[n][2][:3] for n in names])
    transform=np.linalg.lstsq(src,target,rcond=None)[0];err=np.linalg.norm(src@transform-target,axis=1).max()
    assert err<.16,err
    # A lookup on real scalp radii keeps swept tips close even around the cheek and nape.
    delta=grid-CENTER;radii=np.linalg.norm(delta,axis=2);phi=np.arccos(np.clip(delta[:,:,2]/radii,-1,1))
    lut=np.column_stack([np.interp(np.linspace(0,np.pi,256),phi[:,i],radii[:,i]) for i in range(SEG)])
    def support(norm):
        a=(np.arctan2(norm[:,0],-norm[:,1])+np.pi)*SEG/(2*np.pi)
        ix=a.astype('i')%SEG;w=a%1
        h=np.arccos(np.clip(norm[:,2],-1,1))*255/np.pi;j=np.minimum(h.astype('i'),254);t=h-j
        rad=(1-t)*((1-w)*lut[j,ix]+w*lut[j,(ix+1)%SEG])+t*((1-w)*lut[j+1,ix]+w*lut[j+1,(ix+1)%SEG])
        return CENTER+norm*rad[:,None]
    rng=np.random.default_rng(19747);cells=grid[:-1];b=np.roll(cells,-1,axis=1);c=grid[1:]
    area=np.linalg.norm(np.cross(b-cells,c-cells),axis=2)
    N=36000;K=17
    ids=rng.choice(area.size,N,p=area.flatten()/area.sum());row,col=np.unravel_index(ids,area.shape);nxt=(col+1)%SEG
    t=rng.random((N,1));u=rng.random((N,1))
    foot=((1-u)*grid[row,col]+u*grid[row,nxt])*(1-t)+((1-u)*grid[row+1,col]+u*grid[row+1,nxt])*t
    # Short, individually rooted transition hairs straddle the front rim.
    # Their density stays continuous where the opaque scalp ends under a grazing light.
    n_edge=9500
    theta=rng.uniform(-1.47,1.47,n_edge)
    index=(theta+np.pi)*SEG/(2*np.pi);lo=index.astype(int);hi=(lo+1)%SEG;blend=(index%1)[:,None]
    depth=rng.uniform(-.43,2.3,n_edge)
    loc=23-depth;row_e=np.clip(np.floor(loc).astype(int),0,22);along=(loc-row_e)[:,None]
    line=((1-blend)*grid[row_e,lo]+blend*grid[row_e,hi])*(1-along)+((1-blend)*grid[row_e+1,lo]+blend*grid[row_e+1,hi])*along
    foot=np.vstack((foot,line));col=np.r_[col,lo];N+=n_edge
    norm=unit(foot-CENTER);angle=np.abs(np.arctan2(norm[:,0],-norm[:,1]));top=np.maximum(norm[:,2],0)
    temple=np.exp(-((angle-1.50)/.67)**4)*(1-.68*top**2)
    # Dark forelock with gray dispersed through the top, increasing along both temples.
    salt=rng.random(N)<.085+.39*temple+.03*np.sin(22*norm[:,0]+7*norm[:,2])
    fleece=rng.uniform(.76,1.24,N);length=fleece*(.017+.020*top+.006*(angle>2.2))
    length[-n_edge:]*=rng.uniform(.34,.77,n_edge)
    lift=rng.uniform(.0012,.0035,N)+.0026*top;fan=rng.normal(0,.09,N)
    positions=[];widths=[]
    Y=np.array([0.,1.,0.])
    for k,f in enumerate(np.linspace(0,1,K)):
        if k:
            comb=np.column_stack((.30+.14*np.sin(5*norm[:,2])+.15*top,np.full(N,1.),-.60+.86*np.maximum(0,-norm[:,1])))
            tan=unit(comb-(comb*norm).sum(1)[:,None]*norm)
            tangent=unit(tan+(fan+.028*np.sin(4.6*f+col*.11))[:,None]*np.cross(norm,tan))
            norm=unit(norm+tangent*(length/(K-1)/.105)[:,None])
        lift_up=.00055+lift*(np.sin(np.pi*f*.88)**1.2)+.0015*f**2*top
        points=(support(norm)+(foot-support(unit(foot-CENTER)))*(1-f)**2+norm*lift_up[:,None])
        points+=norm*(.00095*(1-f)+.00065*np.sin(np.pi*f))
        positions.append(points@transform[:3]+transform[3])
        widths.append((.017+.010*fleece)*(.055+.945*(1-f)**.66)*(.90+.10*top))
    author=Path(__file__).resolve().parent
    compiler=SOURCES.parents[2]/'OpeningDream/Authoring/Grooms/build_writer.sh'
    writer=Path(dest)/'write_swept_crop'
    subprocess.run(['bash',compiler,author/'chuck_fiber_air.cpp',writer],check=True)
    for name,mask in [('Pepper',~salt),('Silver',salt)]:
        points=np.stack(positions,axis=1)[mask];width=np.stack(widths,axis=1)[mask]
        fp=Path(dest)/('Chuck'+name+'.raw')
        with fp.open('wb') as f:
            np.int32(points.shape[:2]).tofile(f);points.astype('f').tofile(f);width.astype('f').tofile(f)
        assets=SOURCES/'HandoffCast'
        subprocess.run([writer,fp,assets/('GR_Chuck_MicCrop'+name+'.abc'),assets/('Chuck_'+name+'MicBreeze.abc')],check=True)
        print('Swept crop',name,points.shape,err)

