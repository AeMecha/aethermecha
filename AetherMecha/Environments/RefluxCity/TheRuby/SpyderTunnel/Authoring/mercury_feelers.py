"""Bake a continuous wet surface at 24 fps. The hooked feeler ends on the near face of the east main."""
from pathlib import Path
import json, math, bpy
import numpy as np
src=Path(__file__).resolve().parents[1]/'Source'
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.frame_start=0;scene.frame_end=494;scene.render.fps=24
segments=64;sides=16;v=np.linspace(0,1,segments+1)[:,None];u=1-v
theta=2*np.pi*np.arange(sides)/sides
waterline=11.5
def ease(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)
def keys(f,points):
    for (a,x),(b,y) in zip(points,points[1:]):
        if f<b:return x+(y-x)*ease((f-a)/(b-a))
    return points[-1][1]
def positions(i,f):
    t=f/24
    sighting=ease((f-24-6*i)/43)*(1-ease((f-101-8*i)/44))
    approach=ease((f-340-5*i)/46)
    lower=1-ease((f-(404,415,457)[i])/(37,39,31)[i])
    active=max(.72*sighting,approach*lower)
    root=np.array([(27.,549.,-39.),(13.,562.,-43.),(34.,555.,-38.)][i])
    ph=1.43*i
    tip=root+np.array([(20+17*np.sin(t*1.23+ph))*active, (12+14*np.cos(t*1.06+ph))*active, 19+active*(72+6*np.sin(1.4*t+ph))])
    bend=np.sin(t*1.06+ph)
    if i==2:
        # Most of its travel is hidden below the surface. It resurfaces along the pipe.
        run=keys(f,[(0,0.),(360,0.),(392,.26),(428,.81),(451,.992),(452,1.),(455,.87),(466,.72),(494,.20)])
        target=np.array((207.60,551.,55.))
        tip=tip*(1-run)+target*run
        # Leave daylight under the main on the approach. Strike once from below,
        # then let the tip recoil and trail the travelling bend down to the flood.
        tip[2]-=keys(f,[(0,0.),(404,0.),(430,19.),(443,16.),(448,9.),(452,0.),(454,4.),(460,20.),(470,16.),(491,0.)])
    c1=root+np.array(((-20+i*12+11*bend)*active,15*active,12.))
    c2=tip+np.array(((-16+4*i)*active,(-13+6*i)*active,-19*active))
    if i==2:
        c1+=np.array((73.,17.,-6.))*run
        c2+=np.array((-30.,12.,12.))*run
    base=u**3*root+3*u*u*v*c1+3*u*v*v*c2+v**3*tip
    envelope=np.sin(np.pi*v)
    base[:,0:1]+=active*envelope*(12*np.sin(2.5*np.pi*v-2.35*t+ph)+3.5*np.sin(4.1*np.pi*v-2.61*t+ph))
    base[:,1:2]+=active*envelope*(11*np.cos(2.3*np.pi*v-2.05*t+ph)+3*np.sin(3.4*np.pi*v-2.81*t))
    base[:,2:3]+=active*envelope*(5.8*np.sin(2.15*np.pi*v-2.27*t+ph))
    axis=np.gradient(base,axis=0);axis/=np.maximum(1.e-9,np.linalg.norm(axis,axis=1,keepdims=True))
    # A stable normal frame keeps the travelling silver highlight continuous.
    n=np.cross(axis,[0.,1.,0.]);n/=np.maximum(1.e-9,np.linalg.norm(n,axis=1,keepdims=True));b=np.cross(axis,n)
    r=(.32+2.35*(1-v)**.69)*(1+.23*np.sin(11*v-2.9*t+ph)+.12*np.cos(17*v-3.1*t+ph))
    r+=.64*np.exp(-((v-.92-.018*np.sin(t*2+ph))/.047)**2)
    r*=np.clip((1-v)/.038,0,1)**.56
    vertices=base[:,None,:]+(r*n)[:,None,:]*np.cos(theta)[None,:,None]+(.92*r*b)[:,None,:]*np.sin(theta)[None,:,None]
    # Keep the moving surface clear of the pipe until the tip meets it.
    if i==2:vertices[:,:,0]=np.minimum(vertices[:,:,0],207.6-(1-v)*.1)
    vertices[-1]=base[-1]
    cross=None
    for j in range(segments):
        if base[j,2]<waterline<=base[j+1,2]:
            fac=(waterline-base[j,2])/(base[j+1,2]-base[j,2])
            cross=(base[j]+fac*(base[j+1]-base[j])).tolist();break
    return vertices,base[-1].tolist(),cross
faces=[]
for i in range(3):
    off=i*(segments+1)*sides
    for j in range(segments):
        for h in range(sides):
            a=off+j*sides+h;b=off+j*sides+(h+1)%sides
            faces.append((a,b,b+sides,a+sides))
def coords(f):
    bundles=[positions(i,f) for i in range(3)]
    trace.append([{'tip':tip,'cross':cross} for _,tip,cross in bundles])
    ue=np.concatenate([x.reshape(-1,3) for x,_,_ in bundles])
    # Alembic's Y-up basis. Store centimetres so Unreal's import is identity.
    return np.ascontiguousarray(ue[:,[0,2,1]]*[1,-1,1],dtype='f4').ravel()
trace=[];initial=coords(0)
mesh=bpy.data.meshes.new('Wetted mercury');mesh.from_pydata(initial.reshape(-1,3),[],faces);mesh.update()
ob=bpy.data.objects.new('Mercury',mesh);bpy.context.collection.objects.link(ob);ob.select_set(True);bpy.context.view_layer.objects.active=ob
for poly in mesh.polygons:poly.use_smooth=True
mesh.materials.append(bpy.data.materials.new('Quicksilver'))
ob.shape_key_add(name='Basis');shape=mesh.shape_keys;shape.use_relative=False;shape.key_blocks[0].interpolation='KEY_LINEAR'
for f in range(1,495):
    verts=coords(f)
    # Half frames are interpolated by the cache player; build every whole frame.
    k=ob.shape_key_add(name='Surface_%03d'%f);k.data.foreach_set('co',verts);k.interpolation='KEY_LINEAR'
shape.eval_time=0;shape.keyframe_insert(data_path='eval_time',frame=0)
shape.eval_time=shape.key_blocks[-1].frame;shape.keyframe_insert(data_path='eval_time',frame=494)
action=shape.animation_data.action
for layer in action.layers:
    for strip in layer.strips:
        for bag in strip.channelbags:
            for curve in bag.fcurves:
                for key in curve.keyframe_points:key.interpolation='LINEAR'
scene.frame_set(0)
bpy.ops.wm.alembic_export(filepath=str(src/'GC_SumpMercury.abc'),start=0,end=494,selected=True,flatten=True,uvs=False,normals=True,face_sets=True,global_scale=1.)
(src/'MercuryContacts.json').write_text(json.dumps(trace,separators=(',',':')))
assert np.linalg.norm(np.array(trace[452][2]['tip'])-[207.6,551,55])<.0001
print('MERCURY CONTACT FRAME 452',trace[452][2],'CACHE',src/'GC_SumpMercury.abc')

