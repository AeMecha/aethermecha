"""A half-human portrait for the Lock Nine crawlers. Local coordinates are cm at the skull pivot."""
import numpy as np
import bpy
from relief_pale_osteology import HEAD_SCALE

def portrait(model,xyz):
    vertices=[];faces=[];coords=[];origin=np.array([-9.,49.,113.])
    # Use the intact eye's own lids, lash line, iris, mouth and cheek in their original register.
    # The broken edge changes direction at the temple, nose and lip before running back along the jaw.
    for prim in model.g['meshes'][0]['primitives']:
        slot=prim['material']
        if slot not in range(8):continue
        raw=xyz(model.acc(prim['attributes']['POSITION']))*100
        triangles=model.acc(prim['indices']).reshape(-1,3);mid=raw[triangles].mean(axis=1)
        u,v,z=mid.T
        cut=np.interp(z,[142,144,146,147.7,149,151,154,156.8,160,164,168],[-3.6,-1.7,.1,1.7,2.2,1.,1.1,3.3,3.8,2.8,.8])
        cut+=.29*np.sin(z*2.0)+.19*np.sin(z*4.8+u*.35)
        mask=(u<cut)&(v>-.6)&(z>143.4)&(z<165.)
        if slot in range(1,7):mask&=(u<0)
        tr=triangles[mask]
        if not len(tr):continue
        ids,ix=np.unique(tr,return_inverse=True);p=raw[ids];x,y,h=p.T
        # Keep the depths of the nose, below-eye hollow, cheek, lips and chin.
        X=1.68*x;Z=(h-152.55)*1.83+10.45
        Y=7.85+1.73*y+.06*(h-153)-.052*x*x+1.5*np.exp(-((h-145)/3.5)**2)
        # The eye layers were authored several mm behind the skin. Move them
        # forward together, retaining their curved surface and distinct lashes.
        # Bring the intact face down onto the new dental arch and tuck
        # the upper forehead just inside the frontal bone near the hairline.
        Z-=1.10*np.clip((151.-h)/7.,0,1)
        Y-=2.8*np.clip((h-158.)/7.,0,1)
        if slot in (1,5,6):Y+=.7
        if slot==6:Y+=.22
        mapped=np.c_[X,Y,Z]+origin
        faces.extend((ix.reshape(-1,3)+len(vertices)).tolist());vertices.extend(mapped)
        tex=model.acc(prim['attributes']['TEXCOORD_0'])[ids]
        # Each atlas patch has its source UV orientation and a one-percent gutter.
        uv=(.01+.98*np.clip(tex,0,1)+[slot%4,slot//4])/[4.,2.]
        coords.extend(np.c_[uv[:,0],1.-uv[:,1]])
    return np.array(vertices),faces,np.asarray(coords)

def set_uv(mesh,coords):
    layer=mesh.uv_layers.new(name='PortraitUV')
    idx=np.empty(len(mesh.loops),dtype=np.int32);mesh.loops.foreach_get('vertex_index',idx)
    layer.data.foreach_set('uv',np.ascontiguousarray(coords[idx],dtype='f4').ravel())

def export(out,v,ff,uv,poses):
    d=bpy.data.meshes.new('PalePortrait');d.from_pydata((v-[-9,49,113])*HEAD_SCALE*[.01,-.01,.01],[],[tuple(reversed(face)) for face in ff]);d.update()
    d.polygons.foreach_set('use_smooth',[True]*len(d.polygons));set_uv(d,uv)
    ob=bpy.data.objects.new('PalePortrait',d);bpy.context.collection.objects.link(ob)
    d.materials.append(bpy.data.materials.new('Portrait'));bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.ops.export_scene.fbx(filepath=str(out/'SM_Pale_Portrait.fbx'),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',bake_anim=False,mesh_smooth_type='FACE')
    bpy.data.objects.remove(ob,do_unlink=True)
    def pack(p):return np.ascontiguousarray(p[:,[0,2,1]]*[1,-1,1],dtype='f4')
    scene=bpy.context.scene;scene.render.fps=24;scene.frame_start=0;scene.frame_end=len(poses)-1
    d=bpy.data.meshes.new('SplitFace');d.from_pydata(pack(poses[0]).tolist(),[],ff);d.update();set_uv(d,uv)
    d.polygons.foreach_set('use_smooth',[True]*len(d.polygons))
    ob=bpy.data.objects.new('SplitFace',d);bpy.context.collection.objects.link(ob);d.materials.append(bpy.data.materials.new('PortraitCache'))
    ob.shape_key_add(name='Basis');keys=d.shape_keys;keys.use_relative=False
    for i,vec in enumerate(poses[1:]):ob.shape_key_add(name='Crawl_%02d'%i).data.foreach_set('co',pack(vec).ravel())
    for i,key in enumerate(keys.key_blocks):
        key.interpolation='KEY_LINEAR';keys.eval_time=key.frame;keys.keyframe_insert(data_path='eval_time',frame=i)
    scene.frame_set(0);bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.ops.wm.alembic_export(filepath=str(out/'GC_Pale_Portrait.abc'),start=0,end=scene.frame_end,selected=True,flatten=True,uvs=True,normals=True,face_sets=True,global_scale=1.)
    bpy.data.objects.remove(ob,do_unlink=True)

