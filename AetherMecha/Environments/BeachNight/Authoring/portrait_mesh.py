"""Bake shot-specific curved face and limb silhouettes, including every original facial target."""
import math
import sys
from pathlib import Path
from random import Random

import bpy
import bmesh
import numpy as np
from mathutils import Vector

who=sys.argv[-1]
dest=Path(__file__).resolve().parents[1]/'Source'
arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
face=bpy.data.objects['Face']
body=bpy.data.objects['Body']
parts=[o for o in bpy.context.scene.objects if o.type=='MESH']
arm.hide_set(False)
arm.data.pose_position='REST'
for ob in parts:
    ob.hide_set(False)
    layers=ob.data.uv_layers
    active=next((l for l in layers if l.active_render),None) or layers.active
    for layer in list(layers):
        if layer.name!=active.name: layers.remove(layer)
    active.name='Surface'
    for mod in list(ob.modifiers):
        if mod.type=='NODES':ob.modifiers.remove(mod)
bpy.context.view_layer.objects.active=body
for mod in list(body.modifiers):
    if mod.type=='MASK':bpy.ops.object.modifier_apply(modifier=mod.name)

def refine(ob):
    # Pin the open seams joining the neck to the face and layered eyelid/mouth boundaries.
    mesh=ob.data
    bm=bmesh.new();bm.from_mesh(mesh)
    pin=bm.verts.layers.float.get('crease_vert') or bm.verts.layers.float.new('crease_vert')
    for v in bm.verts:
        if v.is_boundary:v[pin]=1
    # Editing the Basis via BMesh would round-trip and rename the shape-key datablocks.
    weights=[v[pin] for v in bm.verts];bm.free()
    crease=mesh.attributes.get('crease_vert') or mesh.attributes.new('crease_vert','FLOAT','POINT')
    crease.data.foreach_set('value',weights)
    for mod in ob.modifiers:mod.show_viewport=False
    sub=ob.modifiers.new('Portrait curvature','SUBSURF')
    sub.levels=1;sub.subdivision_type='CATMULL_CLARK';sub.uv_smooth='PRESERVE_BOUNDARIES'
    keys=list(mesh.shape_keys.key_blocks) if mesh.shape_keys else []
    ob.show_only_shape_key=True;ob.active_shape_key_index=0
    graph=bpy.context.evaluated_depsgraph_get()
    bpy.context.view_layer.update()
    refined=bpy.data.meshes.new_from_object(ob.evaluated_get(graph),preserve_all_data_layers=True,depsgraph=graph)
    targets=[]
    for index,block in enumerate(keys[1:],1):
        ob.active_shape_key_index=index
        bpy.context.view_layer.update()
        evaluated=ob.evaluated_get(graph).data
        pts=np.empty(len(refined.vertices)*3,dtype=np.float32)
        assert len(evaluated.vertices)*3==len(pts)
        evaluated.vertices.foreach_get('co',pts);targets.append((block.name,pts))
    ob.active_shape_key_index=0;ob.show_only_shape_key=False
    ob.modifiers.remove(sub)
    ob.data=refined
    if targets:
        ob.shape_key_add(name='Basis',from_mix=False)
        for name,pts in targets:
            ob.shape_key_add(name=name,from_mix=False).data.foreach_set('co',pts)
    for mod in ob.modifiers:mod.show_viewport=True
    for poly in refined.polygons:poly.use_smooth=True
    print('PORTRAIT_CURVATURE',who,ob.name,len(mesh.vertices),len(refined.vertices),len(targets),flush=True)
refine(face);refine(body)
if who=='Neoma':
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from sandal_fit import fit_sandals
    fit_sandals(body,parts)
    from seated_skirt import fit_skirt
    fit_skirt(arm,body)

def loose_fibers():
    """Follow the editable hair cards and inherit their bind weights along each strand."""
    rng=Random(103 if who=='Neoma' else 191)
    geometry=[];faces=[];weights=[];uvs=[]
    for card in parts:
        n=card.name
        if who=='Neoma':
            match=n.startswith(('Combed half-up','Loose back layer','Temple taper','Half ponytail'))
        else:match=n.startswith(('Fringe |','Occipital layer'))
        if not match or rng.random()>.58:continue
        data=card.data
        layer=data.uv_layers.active
        uv=np.zeros((len(data.vertices),2))
        for lp in data.loops:uv[lp.vertex_index]=layer.data[lp.index].uv
        # Locate a longitudinal isoparametric curve on the outside of this card.
        us=np.unique(uv[:,0]);vs=np.unique(uv[:,1])
        if len(us)<3 or len(vs)<8 or len(us)*len(vs)!=len(data.vertices):continue
        col=us[rng.choice([1,len(us)-2])]
        ids=sorted(np.flatnonzero(abs(uv[:,0]-col)<1e-6),key=lambda i:uv[i,1])
        amplitude=rng.uniform(.0019,.0059);phase=rng.random()*5
        side=1 if col>.5 else -1
        for j,idx in enumerate(ids):
            v=data.vertices[int(idx)];point=card.matrix_world@v.co
            before=card.matrix_world@data.vertices[int(ids[max(0,j-1)])].co
            after=card.matrix_world@data.vertices[int(ids[min(j+1,len(ids)-1)])].co
            tangent=(after-before).normalized()
            normal=(card.matrix_world.to_3x3()@v.normal).normalized()
            wing=tangent.cross(normal).normalized()
            t=j/(len(ids)-1);arc=math.sin(t*math.pi)**.8
            point+=normal*(.0004+amplitude*arc)+wing*(side*arc*(.002+.0025*math.sin(t*3+phase)))
            radius=(.00018+.00036*arc)*min(1.,(1.-t)*12+.07)
            g={card.vertex_groups[j.group].name:j.weight for j in v.groups}
            for ring in range(3):
                a=2*math.pi*ring/3
                geometry.append(point+radius*(normal*math.cos(a)+wing*math.sin(a)));weights.append(g);uvs.append((ring/3,t))
            k=len(geometry)-3
            if j:
                for ring in range(3):faces.append((k-3+ring,k-3+(ring+1)%3,k+(ring+1)%3,k+ring))
    if not geometry:return
    m=bpy.data.meshes.new('Fine hair at the temples and crown');m.from_pydata(geometry,[],faces);m.update()
    ob=bpy.data.objects.new(m.name,m);bpy.context.collection.objects.link(ob);ob.parent=arm
    ob.matrix_parent_inverse=arm.matrix_world.inverted()
    m.materials.append(bpy.data.materials['NM_Champagne' if who=='Neoma' else 'JayPre_Lock'])
    layer=m.uv_layers.new(name='Surface')
    for lp in m.loops:layer.data[lp.index].uv=uvs[lp.vertex_index]
    for i,g in enumerate(weights):
        for name,w in g.items():
            group=ob.vertex_groups.get(name) or ob.vertex_groups.new(name=name);group.add([i],w,'REPLACE')
    for poly in m.polygons:poly.use_smooth=True
    parts.append(ob)
    print('FINE_FIBERS',who,len(geometry),flush=True)
loose_fibers()

# Adjacent cards belong to the same rounded mass of hair. Blend their normals across
# the crown while retaining the actual free ends and the individual strand textures.
for card in parts:
    if not card.name.startswith(('Combed half-up','Swept hairline','Loose back layer','Fringe |','Crown |','Covered crown','Occipital layer')):
        continue
    center=Vector((0,.012,1.504)) if who=='Neoma' else Vector((0,.003,1.643))
    radii=(.102,.113,.132) if who=='Neoma' else (.116,.126,.133)
    rot=card.matrix_world.to_quaternion();values=[]
    for v in card.data.vertices:
        offset=card.matrix_world@v.co-center
        envelope=rot.inverted()@Vector([offset[j]/radii[j]**2 for j in range(3)]).normalized()
        old=v.normal.copy()
        if old.dot(envelope)<0:envelope.negate()
        factor=.78 if who=='Neoma' else .58
        factor*=max(0.,min(1.,(offset.z+.092)/.065))
        values.append(old.lerp(envelope,factor).normalized())
    card.data.normals_split_custom_set_from_vertices(values)
def join(objects,active):
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objects:ob.select_set(True)
    bpy.context.view_layer.objects.active=active
    bpy.ops.object.join()
join([ob for ob in parts if ob!=face],body)
join([body,face],face)
face.name='JayPreAetherMecha' if who=='Jay' else 'Neoma'
face.data.name=face.name
arm.select_set(True);face.select_set(True)
bpy.context.view_layer.objects.active=face
assert bpy.ops.export_scene.fbx(filepath=str(dest/f'SK_{who}_BeachPortrait.fbx'),use_selection=True,object_types={'MESH','ARMATURE'},bake_anim=False,add_leaf_bones=False,use_mesh_modifiers=False,mesh_smooth_type='FACE',axis_forward='-Y',axis_up='Z',path_mode='STRIP')=={'FINISHED'}
