"""Export only the seven half-human walkers and the captive grille portrait."""
from pathlib import Path
from collections import defaultdict
import math,sys
import numpy as np
import bpy
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here));out=here.parent/'Source/Relief'
from relief_revenant_pose import CYCLE,HEAD,motion,transform
from relief_revenant_surface import build
from relief_revenant_face import face
from relief_revenant_eyes import eyes, skull_profile
from relief_pale_osteology import fangs
from relief_pale_portrait import set_uv
bpy.ops.wm.read_factory_settings(use_empty=True)
layers=defaultdict(list)
def add(layer,v,ff,joint):
    layers[layer].append((np.asarray(v,float),list(ff),joint))
def tube(p,r,layer,joint,k):
    p=np.array(p);d=np.gradient(p,axis=0);d/=np.maximum(np.linalg.norm(d,axis=1)[:,None],1e-8)
    ref=np.array([0.,1.,0.]) if np.max(abs(d[:,1]))<.95 else np.array([1.,0.,0.])
    n=np.cross(d,ref);n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-8);b=np.cross(d,n)
    a=np.arange(k)*2*math.pi/k
    v=p[:,None,:]+np.array(r)[:,None,None]*(n[:,None,:]*np.cos(a)[None,:,None]+b[:,None,:]*np.sin(a)[None,:,None])
    i,j=np.indices((len(p)-1,k));ix=i*k+j;next_=i*k+(j+1)%k
    add(layer,v.reshape(-1,3),np.stack((ix,next_,next_+k,ix+k),axis=-1).reshape(-1,4),joint)

bones=np.load(out/'PaleOsteology/Bones.npz')
for key in bones.files:
    if not key.endswith('_v'):continue
    name=key[:-2];v=bones[key].astype(float);ff=bones[name+'_f'][:,::-1]
    x,y,z=v.T
    jaw=name=='mandible' or ('lower_' in name and 'tooth' in name)
    skull=jaw or 'tooth' in name or name.endswith(('frontal_bone','occipital_bone','temporal_bone','parietal_bone','sphenoid_bone','zygomatic_bone','nasal_bone','maxilla'))
    if skull:
        v=np.c_[(x+.72)*.101*(1.-.105*np.clip((1510-z)/75,0,1)),(-y-93)*.104,(z-1529)*.105+5.6]
        v=skull_profile(v)
        v=HEAD+v
        layer='Mandible' if jaw else 'Cranium'
        if 'tooth' in name:
            # Seat each smaller crown at its original root on the dental arch.
            pivot=v.mean(axis=0);pivot[2]=np.percentile(v[:,2],12 if jaw else 88)
            v=pivot+(v-pivot)*[.88,.85,.73]
            capped=name in ('right_upper_lateral_secondary_incisor_tooth','left_lower_secondary_canine_tooth',
                            'right_lower_first_secondary_premolar_tooth','left_upper_first_secondary_premolar_tooth')
            layer='Steel' if capped else 'Dentition'
        add(layer,v,ff,'jaw' if jaw else 'head');continue
    # The body uses the upright anatomical frame directly, without fitting the bones to the old quadruped.
    v=np.c_[x*.1,(-y-69)*.1,z*.1];s='1' if name.startswith('left_') else '-1'
    group='trunk';tissue=any(k in name for k in ('abdominis','gluteus','sartorius','tibialis','brachialis','biceps','carpi','vastus','deltoid','pectoralis','sternocleidomastoid'))
    if tissue:continue
    if any(k in name for k in ('hip_bone','gluteus','lumbar')):group='pelvis'
    if any(k in name for k in ('humerus','brachialis','biceps','deltoid')):group='arm'+s
    if any(k in name for k in ('radius','ulna','carpi')):group='fore'+s
    if any(k in name for k in ('femur','sartorius','vastus')):group='thigh'+s
    if any(k in name for k in ('tibia','fibula','tibialis')):group='shin'+s
    add('Axial',v,ff,group)
build(add,tube)
pv,pf,uv=face();add('Portrait',pv,pf,'head')
surface_uv={'Portrait':uv}
for layer,(coords,faces,texcoords) in eyes().items():
    add(layer,coords,faces,'head');surface_uv[layer]=texcoords
def static(name,p,ff,tex=None):
    m=bpy.data.meshes.new(name);m.from_pydata(((p-HEAD)*[.01,-.01,.01]).tolist(),[],[tuple(reversed(f)) for f in ff]);m.update()
    if tex is not None:set_uv(m,tex)
    m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),dtype=bool))
    ob=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(ob);m.materials.append(bpy.data.materials.new(name))
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',bake_anim=False,mesh_smooth_type='FACE')
    bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(m)
def cache(name,frames,ff,tex=None):
    def pack(v):return np.ascontiguousarray(v[:,[0,2,1]]*[1,-1,1],dtype='f4')
    scene=bpy.context.scene;scene.render.fps=24;scene.frame_start=0;scene.frame_end=CYCLE
    m=bpy.data.meshes.new(name);m.from_pydata(pack(frames[0]).tolist(),[],ff);m.update()
    if tex is not None:set_uv(m,tex)
    m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),dtype=bool))
    ob=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(ob);m.materials.append(bpy.data.materials.new(name))
    ob.shape_key_add(name='Basis');shape=m.shape_keys;shape.use_relative=False
    for i,v in enumerate(frames[1:]):ob.shape_key_add(name='Walk%02d'%i).data.foreach_set('co',pack(v).ravel())
    for i,k in enumerate(shape.key_blocks):
        k.interpolation='KEY_LINEAR';shape.eval_time=k.frame;shape.keyframe_insert(data_path='eval_time',frame=i)
    for l in shape.animation_data.action.layers:
        for st in l.strips:
            for bag in st.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
    scene.frame_set(0);bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.ops.wm.alembic_export(filepath=str(out/(name+'.abc')),start=0,end=CYCLE,selected=True,flatten=True,uvs=tex is not None,normals=True,face_sets=True,global_scale=1.)
    bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(m)

from relief_revenant_gaits import pose
neutral=motion(.18)
for crawler,prefix in ((False,'GC_Revenant_'),(True,'GC_RevenantCrawl_')):
    poses=[pose(i/CYCLE,crawler) for i in range(CYCLE+1)]
    if not crawler:
        import json
        eye=HEAD+[-3.41,9.59,6.65]
        eyes_path=[transform(eye[None,:],'head',tr,i/CYCLE)[0].round(4).tolist() for i,tr in enumerate(poses)]
        (out/'WalkingRevenantEye.json').write_text(json.dumps(eyes_path))
    for layer,parts in tuple(layers.items()):
        if layer=='F' or (crawler and layer in ('AshHair','Fibres')) or (not crawler and layer in ('LensMount','Scarlet')):continue
        off=0;ff=[];frame=[[] for _ in poses];rest=[]
        for vertices,faces,joint in parts:
            ff.extend(tuple(row+off) for row in np.asarray(faces));off+=len(vertices)
            head0,head1,rot=neutral['head']
            rest.append((transform(vertices,joint,neutral,.18)-head1)@rot+head0)
            for i,trs in enumerate(poses):frame[i].append(transform(vertices,joint,trs,i/CYCLE))
        frame=[np.concatenate(v) for v in frame]
        tex=surface_uv.get(layer)
        assert np.max(abs(frame[0]-frame[-1]))<1e-4,layer
        cache(prefix+layer,frame,ff,tex)
        if not crawler:static('SM_Revenant_'+layer,np.concatenate(rest),ff,tex)
    fr=[];gr=[]
    for i,trs in enumerate(poses):
        layers['F']=[];fangs(i/CYCLE,lambda v,r,s:tube(v+HEAD,r,'F','head',s))
        pp=[];ff=[];off=0
        for v,f,_ in layers['F']:pp.append(v);ff.extend(tuple(row+off) for row in np.asarray(f));off+=len(v)
        pp=np.concatenate(pp);fr.append(transform(pp,'head',trs,i/CYCLE));gr.append(pp-HEAD)
    cache(prefix+'FluidCanines',fr,ff)
    if not crawler:cache(prefix+'GrilleCanines',gr,ff)
print('REVENANT BAKE COMPLETE',flush=True)
