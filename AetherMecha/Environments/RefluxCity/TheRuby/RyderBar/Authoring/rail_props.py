"""Build the cigarette, house lager and a history-dependent smoke ribbon in centimetres."""
from pathlib import Path
import bpy,math,json
import numpy as np
from math import pi,sin,cos
S=Path(__file__).resolve().parents[1]/'Source'
bpy.ops.wm.read_factory_settings(use_empty=True)
materials={}
def mat(n):
    if n not in materials:materials[n]=bpy.data.materials.new(n)
    return materials[n]
def obj(n,verts,faces,m):
    mesh=bpy.data.meshes.new(n);mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new(n,mesh);bpy.context.collection.objects.link(ob);mesh.materials.append(mat(m))
    for p in mesh.polygons:p.use_smooth=True
    return ob
def lathe(n,profile,m):
    N=64
    return obj(n,[(.01*r*cos(i*2*pi/N),.01*r*sin(i*2*pi/N),.01*z) for r,z in profile for i in range(N)],
       [(k*N+i,k*N+(i+1)%N,(k+1)*N+(i+1)%N,(k+1)*N+i) for k in range(len(profile)-1) for i in range(N)],m)
def export(name,parts):
    bpy.ops.object.select_all(action='DESELECT')
    for ob in parts:ob.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]
    if len(parts)>1:bpy.ops.object.join()
    bpy.context.object.name=name
    bpy.ops.export_scene.fbx(filepath=str(S/(name+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,axis_forward='-Z',axis_up='Y')
export('SM_Rail_Cigarette',[lathe('Mottled filter',[(.01,0),(.414,0),(.43,.08),(.43,1.72)],'Cork'),
    lathe('Rolled paper',[(.425,1.68),(.43,1.79),(.426,6.38),(.398,6.74)],'Paper'),
    lathe('Ash rim',[(.392,6.51),(.426,6.65),(.441,6.8),(.393,7.08),(.29,7.13),(.002,7.12)],'Char')])
export('SM_Rail_Ember',[lathe('Burning rim',[(.23,6.53),(.426,6.65),(.447,6.71),(.44,6.80),(.405,7.04),(.30,7.16),(.0,7.19)],'Ember')])
export('SM_Rail_Pint',[lathe('Tulip pint',[(0,.1),(2.86,.1),(3.12,.24),(3.24,.54),(3.27,1.12),(3.48,4),(3.94,8.4),(4.21,13.45),(4.18,14.91),(4.11,15.02),(3.97,15.03),(3.91,14.89),(3.98,13.45),(3.70,8.4),(3.23,4),(2.98,1.09),(0,1.05)],'PintGlass'),
   lathe('Amber lager',[(.01,1.06),(2.97,1.08),(3.23,4),(3.70,8.4),(3.89,11.95),(.01,11.95)],'Lager'),
   lathe('Cream head',[(.01,11.94),(3.88,11.94),(3.94,12.42),(3.94,12.89),(3.84,12.81),(3.2,12.75),(.02,12.76)],'Foam')])
# The smoke remembers where each coil left the moving ember.
tip=np.array([p['tip'] for p in json.loads((S/'Smoker_Prop.json').read_text())]);origin=tip[0]
rows=54;cols=7;faces=[];uv=[];layers=3
for layer in range(layers):
    idx=len(uv)
    for i in range(rows):
        for j in range(cols):uv.append((j/(cols-1),i/(rows-1)))
    for i in range(rows-1):
        for j in range(cols-1):
            a=idx+i*cols+j;faces.append((a,a+1,a+cols+1,a+cols))
def smoke(f):
    verts=[]
    for k,(lo,hi) in enumerate(((0,1),(.30,.98),(.47,1.1))):
        for i in range(rows):
            t=i/(rows-1);age=lo+(hi-lo)*t;old=max(0.,f-57*age);k0=int(old);mix=old-k0
            pt=(1-mix)*tip[k0]+mix*tip[min(k0+1,len(tip)-1)]-origin
            phase=age*8.4-.044*f
            pt=pt+[2.1*age*sin(phase*.72+k)+1.5*age,age*(8.+3.8*sin(phase+.45)+1.9*sin(phase*1.9+k)),47.*age]
            if k:pt=pt+[age*2.8*k,age*(3.4*sin(phase*1.13+k*2.4)+1.8*k),1.6*sin(pi*t)]
            width=(.75+8.5*age**1.12)*(1 if k==0 else .65)
            for j in range(cols):
                side=2*j/(cols-1)-1
                verts.append(pt+[side*width*.18,side*width,.47*age*cos(phase+side)])
    a=np.asarray(verts);return np.ascontiguousarray(a[:,[0,2,1]]*[1,-1,1],dtype='f4')
ob=obj('Ash tendrils',smoke(0).tolist(),faces,'Air');mesh=ob.data
layer=mesh.uv_layers.new(name='Density')
for p in mesh.polygons:
    for l in p.loop_indices:layer.data[l].uv=uv[mesh.loops[l].vertex_index]
ob.shape_key_add(name='Basis');shape=mesh.shape_keys;shape.use_relative=False
for f in range(1,len(tip)):
    kb=ob.shape_key_add(name='Drift_%03d'%f);kb.data.foreach_set('co',smoke(f).ravel())
for f,kb in enumerate(shape.key_blocks):
    kb.interpolation='KEY_LINEAR';shape.eval_time=kb.frame;shape.keyframe_insert(data_path='eval_time',frame=f)
for layer in shape.animation_data.action.layers:
    for strip in layer.strips:
        for bag in strip.channelbags:
            for curve in bag.fcurves:
                for k in curve.keyframe_points:k.interpolation='LINEAR'
scene=bpy.context.scene;scene.render.fps=24;scene.frame_start=0;scene.frame_end=len(tip)-1;scene.frame_set(0)
bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
bpy.ops.wm.alembic_export(filepath=str(S/'GC_Rail_Smoke.abc'),start=0,end=len(tip)-1,selected=True,flatten=True,uvs=True,face_sets=True,normals=True,global_scale=1.)
