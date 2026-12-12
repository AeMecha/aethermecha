"""Repose the production Crimstalker into a four-contact gallop. Bake water displaced by each runner skid."""
from pathlib import Path
import bpy,math,numpy as np,random,sys
from mathutils import Vector
src=Path(__file__).resolve().parents[1]/'Source'
orig=src.parents[1]/'SpyderTunnel/Source'
bpy.ops.wm.read_factory_settings(use_empty=True)
def abc(name,coords,faces,step=1):
    # Unreal's custom Alembic conversion consumes centimetres in file coordinates.
    def pack(v):return np.ascontiguousarray(v[:,[0,2,1]]*[1,-1,1],dtype='f4')
    scene=bpy.context.scene;scene.render.fps=24;scene.frame_start=0;scene.frame_end=(len(coords)-1)*step
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(pack(coords[0]).tolist(),[],faces);mesh.update()
    obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj)
    mesh.materials.append(bpy.data.materials.new(name));mesh.polygons.foreach_set('use_smooth',[True]*len(faces))
    obj.shape_key_add(name='Basis');shape=mesh.shape_keys;shape.use_relative=False
    for i,arr in enumerate(coords[1:]):
        k=obj.shape_key_add(name='Sample%02d'%(i+1));k.data.foreach_set('co',pack(arr).ravel())
    for i,k in enumerate(shape.key_blocks):
        k.interpolation='KEY_LINEAR';shape.eval_time=k.frame;shape.keyframe_insert(data_path='eval_time',frame=i*step)
    for layer in shape.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
    scene.frame_set(0);bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
    bpy.ops.wm.alembic_export(filepath=str(src/(name+'.abc')),start=0,end=scene.frame_end,selected=True,flatten=True,uvs=False,normals=True,face_sets=True,global_scale=1.)
    bpy.data.objects.remove(obj,do_unlink=True)
def unit(v):return v/(np.linalg.norm(v)+1e-12)
def align(a,b):
    a=unit(a);b=unit(b);x,y,z=np.cross(a,b);c=np.dot(a,b);m=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return np.eye(3)+m+m@m/(1+c+1e-8)
limbs=[('LF',[[-36,32,96],[-69,54,63],[-74,87,23]],.04),('RF',[[28,15,107],[56,-3,77],[49,57,40]],.56),
       ('LH',[[-21,-21,53],[-39,24,38],[-37,-18,13]],.43),('RH',[[13,-21,53],[40,39,41],[36,-3,13]],.93)]
limbs=[(n,np.array(pts,dtype=float),ph) for n,pts,ph in limbs]
def deform(v,u,head=False,jaw=False):
    ph=math.tau*u
    trunk=np.array([2.4*math.sin(ph),4.0*math.cos(ph*2-.4),5.2*math.sin(2*ph-.55)])
    if head:
        p=v-np.array([-9.,49,113]);ang=.078*math.sin(ph*2-.99)
        c,s=math.cos(ang),math.sin(ang);p=p@np.array([[1,0,0],[0,c,s],[0,-s,c]])
        if jaw:p+=np.array([0,1.1,-3.4])*(.5+.5*math.sin(2*ph+.3))
        return p+np.array([-9.,49,113])+trunk*.79
    defs=[v+trunk];ds=[]
    def sq(a,b):
        d=b-a;w=np.clip((v-a)@d/(d@d),0,1)
        return np.sum((v-a-w[:,None]*d)**2,axis=1)
    ds.append(np.minimum(sq(np.array([-4,-24,52]),np.array([-4,8,87])),sq(np.array([-4,8,87]),np.array([-9,49,113])))*.72)
    for n,(a,b,c),off in limbs:
        q=(u+off)%1;tt=max(0.,(q-.52)/.48)
        # During stance the paw sweeps aft at the running speed. Toe-off draws it forward under the body.
        if q<=.52:dy=41.-82.*q/.52
        else:dy=-41.+82.*tt**2*(3-2*tt)
        rise=(30 if n[1]=='F' else 23)*math.sin(math.pi*tt)**1.45
        target=c+np.array([3*np.sin(math.pi*tt),dy,rise-(8 if n=='RF' else 0)])
        aa=a+trunk;l=np.linalg.norm(b-a);m=np.linalg.norm(c-b);axis=unit(target-aa);d=np.clip(np.linalg.norm(target-aa),abs(l-m)+1,l+m-.1)
        j=(l*l-m*m+d*d)/(2*d);pole=b-a;perp=unit(pole-axis*np.dot(axis,pole));bb=aa+axis*j+perp*math.sqrt(max(0,l*l-j*j));cc=aa+axis*d
        for start,end,now,then in [(a,b,aa,bb),(b,c,bb,cc)]:
            mat=align(end-start,then-now);defs.append((v-start)@mat.T+now);ds.append(sq(start,end))
        toe=c+np.array([0,20,-7]);defs.append(v-c+cc);ds.append(sq(c,toe)*.82)
    dr=np.stack(ds);weights=np.exp(-np.clip((dr-dr.min(axis=0))/(2*9.2**2),0,60));weights/=weights.sum(axis=0)
    return np.einsum('iv,ivj->vj',weights,np.stack(defs))
parts={}
for fn in ('Husk','Skull','Jaw'):
    bpy.ops.import_scene.fbx(filepath=str(orig/('SM_Stalker_'+fn+'.fbx')),use_custom_normals=False)
    ob=bpy.context.selected_objects[0];mod=ob.modifiers.new('Chase distance detail','DECIMATE');mod.ratio=.21 if fn=='Husk' else .25
    ob=bpy.context.evaluated_depsgraph_get().objects.get(ob.name);me=ob.to_mesh()
    v=np.array([tuple(ob.matrix_world@x.co) for x in me.vertices])*[100,-100,100]
    if fn!='Husk':v+=np.array([-9,49,113])
    me.calc_loop_triangles()
    for p in me.loop_triangles:
        mat=me.materials[p.material_index].name.split('.')[0]
        cat='Eyes' if mat in ('Ember','ScarEmber') else ('Alloy' if mat in ('Plate','Ferrule','Cable','JawAlloy') else ('Marrow' if mat in ('Ash','Tooth','WornTooth') else 'Hide'))
        parts.setdefault((cat,fn),[v,[]])[1].append(tuple(reversed(p.vertices[:])))
    print(fn,v.min(0),v.max(0),len(v),flush=True)
for surface in ('Hide','Marrow','Alloy','Eyes'):
    frames=[[] for _ in range(17)];faces=[];off=0
    for (cat,fn),(whole,polys) in parts.items():
        if cat!=surface:continue
        inds=sorted({j for pp in polys for j in pp});by={v:i+off for i,v in enumerate(inds)};v=whole[inds];off+=len(inds)
        faces.extend(tuple(by[j] for j in pp) for pp in polys)
        for i in range(len(frames)):frames[i].append(deform(v,i/16,fn!='Husk',fn=='Jaw'))
    abc('GC_Pack_'+surface,[np.concatenate(x) for x in frames],faces)
# Reuse the four liquid-metal probes from the pipe encounter. The roots follow
# the animated cranium; drag increases toward the tips during each gallop.
sys.path.insert(0,str(orig.parent/'Authoring'))
from crimstalker_fangs import form,tube,faces as blade_faces
blades=[]
for frame in range(17):
    u=frame/16;points=[]
    for i in range(4):
        p,r,_=form(i,656 if i==0 else 780)
        v=np.linspace(0,1,len(p));phase=math.tau*u+i*.84
        p[:,0]+=v*v*((-1 if i<2 else 1)*6.2+4.7*np.sin(phase-v*2.3))
        p[:,2]+=v*v*4.6*np.sin(phase-v*2.5-.55)
        p[:,1]+=v*v*2.3*np.cos(phase-v*2.3)
        points.append(deform(tube(p,r,16)+[-9,49,113],u,head=True))
    blades.append(np.concatenate(points))
abc('GC_Pack_Feelers',blades,blade_faces(39,16))
def impact(f):
    verts=[];faces=[];t=f/24;rg=random.Random(347)
    def bands(rings,loop=False):
        base=len(verts);k=len(rings[0]);n=len(rings)
        verts.extend(np.reshape(rings,(-1,3)))
        for i in range(n if loop else n-1):
            for j in range(k):
                h=(i+1)%n;m=(j+1)%k
                faces.append((base+i*k+j,base+i*k+m,base+h*k+m,base+h*k+j))
    # Distinct sheets peel away from the long sides of the skid; gaps break their silhouette.
    for sign in (-1,1):
        for group in range(3):
            rings=[];travel=min(t/.39,1);energy=math.sin(travel*math.pi)**.88
            for j in range(12):
                ang=sign*(.34+group*.81+j*.057)
                rr=7+min(t,.47)*79;crest=energy*(17+9*math.sin(ang*9+.4)**2)
                direction=np.array([math.sin(ang),math.cos(ang)])
                side=[]
                for u,d in [(0,0),(.38,.21),(.76,.64),(1,1),(.8,.63),(.39,.19)]:
                    r=rr*(.40+.64*u)+(1 if d==1 else 0)
                    xy=direction*r+[0,-3-t*25];side.append([*xy,-1.6+crest*d+(0.35 if d==.64 else 0)])
                rings.append(side)
            bands(rings)
    for i in range(39):
        angle=rg.uniform(-math.pi,math.pi);speed=rg.uniform(40,118);up=rg.uniform(105,235);delay=rg.uniform(0,.073);w=rg.uniform(.45,1.32);ft=max(0,t-delay);z=up*ft-0.5*835*ft*ft-1.6
        xy=np.array([math.cos(angle)*(.9+speed*ft),math.sin(angle)*(.9+speed*ft)-ft*24])
        rad=w if z>0 else .015;center=np.array([*xy,z if z>0 else -1.8]);rings=[]
        for k in (-.99,-.40,.40,.99):
            rings.append([center+rad*np.array([math.cos(q*math.tau/6)*math.sqrt(1-k*k),math.sin(q*math.tau/6)*math.sqrt(1-k*k),k*(1.4+.012*abs(up-835*ft))]) for q in range(6)])
        bands(rings)
    for delay in (0,.10):
        v=max(0,min((t-delay)/.73,1));rr=7+77*v;h=.94*math.sin(v*math.pi)**.70
        rings=[]
        for j in range(62):
            angle=j*math.tau/62;d=np.array([math.cos(angle),math.sin(angle)*.82]);rings.append([[*(d*((rr+dr)*(1+.085*math.sin(angle*3+delay*21)+.044*math.cos(angle*5-.6*v)))+[0,-7-6*v]),-.55+height*(.70+.31*math.cos(angle*2.0+v)+.26*math.sin(angle*6+delay*27))] for dr,height in [(-2,0),(-.65,h*.73),(0,h),(.87,h*.45),(2,0)]])
        bands(rings,True)
    return np.array(verts),faces
frames=[impact(i) for i in range(22)]
abc('GC_Runner_Impact',[row[0] for row in frames],frames[0][1])


sys.path.insert(0,str(Path(__file__).resolve().parent))
from pursuit_whips import build
build(abc,tube,blade_faces)
