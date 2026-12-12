"""Bake a rest-position field on fixed-topology Alembics for a deformation-locked vessel shader."""
import json
import sys
from pathlib import Path
import bpy
import numpy as np

manifest,out_dir=sys.argv[sys.argv.index('--')+1:]
out_dir=Path(out_dir);out_dir.mkdir(parents=True,exist_ok=True)
for name,(asset,first,last,filename,material) in json.loads(Path(manifest).read_text()).items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.alembic_import(filepath=filename,as_background_job=False)
    obj=next(o for o in bpy.context.scene.objects if o.type=='MESH')
    sc=bpy.context.scene;sc.frame_set(first);sc.render.fps=24
    mesh=obj.data
    p=np.empty((len(mesh.vertices),3),np.float32);mesh.vertices.foreach_get('co',p.ravel())
    # Authoring conversion into Unreal's x/y/z. A single uniform scale retains physical proportions.
    p=p[:,[0,2,1]].copy();p[:,2]*=-1
    span=p.max(0)-p.min(0)
    p=(p-(p.min(0)+p.max(0))*.5)/max(1.,span.max())+.5
    ix=np.empty(len(mesh.loops),dtype='i4');mesh.loops.foreach_get('vertex_index',ix)
    rgba=np.ones((len(ix),4),dtype='f4');rgba[:,:3]=np.clip(p[ix],0,1)
    field=mesh.color_attributes.new(name='VesselRest',type='FLOAT_COLOR',domain='CORNER')
    field.data.foreach_set('color',rgba.ravel());mesh.color_attributes.active_color=field
    sc.frame_set(first)
    mod=obj.modifiers[0]
    if hasattr(mod,'read_data'):mod.read_data={'VERT','POLY','UV'}
    bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
    target=out_dir/(name+'_Vessels.abc')
    bpy.ops.wm.alembic_export(filepath=str(target),start=first,end=last,selected=True,flatten=True,
                              uvs=True,normals=True,face_sets=True,vcolors=True,global_scale=1.)
    assert target.stat().st_size>4000
    print('VESSEL COORDINATES',name,first,last,len(mesh.vertices),flush=True)

