"""Fit Lhaeira's brocade falls, trim and arm bands on a private copy of her native rig."""
import bpy, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
from pathlib import Path

character=Path('/mnt/MECHA/AetherMecha/Characters/Lhaeira')
out=Path(__file__).resolve().parents[1]/'Source/HandoffCast/SK_Lhaeira_Dance.fbx'
bpy.ops.wm.open_mainfile(filepath=str(character/'Lhaeira.blend'))
body=bpy.data.objects['Body']
arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
mesh=body.data;mesh.calc_loop_triangles()
vertices=[body.matrix_world@v.co for v in mesh.vertices]
def ease(v):
    v=min(1,max(0,v));return v*v*(3-2*v)
def store(o,v,values):
    for group in list(v.groups):o.vertex_groups[group.group].remove([v.index])
    for name,weight in values.items():
        if weight>.00001:(o.vertex_groups.get(name) or o.vertex_groups.new(name=name)).add([v.index],weight,'REPLACE')
def bind_at(o,v,world,binding):
    v.co=o.matrix_world.inverted()@world
    store(o,v,binding)
for side,sign in [('L',1),('R',-1)]:
    cells=[list(t.vertices) for t in mesh.loop_triangles if all(sign*vertices[i].x>.125 and abs(vertices[i].z-1.30)<.106 for i in t.vertices)]
    tree=BVHTree.FromPolygons(vertices,cells,all_triangles=True)
    upper='J_Bip_'+side+'_UpperArm';lower='J_Bip_'+side+'_LowerArm'
    def skin(x,direction):
        x=abs(x);center=Vector((sign*x,np.interp(x,[.108,.327,.541],[.0059,.0040,-.0136]),np.interp(x,[.108,.327,.541],[1.30745,1.29725,1.2968])))
        direction=Vector((0,direction.y,direction.z)).normalized()
        pos,normal,idx,_=tree.ray_cast(center+direction*.14,-direction,.23)
        assert pos is not None,(side,x,direction)
        tri=cells[idx]
        bary=barycentric_transform(pos,*[vertices[k] for k in tri],Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)))
        weights={}
        for idx,coeff in zip(tri,bary):
            for g in mesh.vertices[idx].groups:
                name=body.vertex_groups[g.group].name
                if name in (upper,lower,'J_Bip_'+side+'_Shoulder','J_Bip_'+side+'_Hand'):weights[name]=weights.get(name,0)+max(0,coeff)*g.weight
        total=sum(weights.values());assert total>.5
        return pos,{k:v/total for k,v in weights.items()}
    def drape(u,v):
        angle=1.30+3.68*u
        direction=Vector((0,-math.cos(angle),math.sin(angle)))
        scallop=math.sin(math.pi*u)
        # The top is sewn beneath the third upper-arm band. Keep the free hem
        # on the outside of the biceps and above the elbow flexion crease.
        start=.252+.006*math.sin(angle+1.40)
        end=.291+.019*scallop
        point,weights=skin(start+(end-start)*v,direction)
        flare=.0036+v*v*(.005+.007*scallop**2)+.0018*math.sin(math.pi*v)*math.cos(3*angle)
        point+=direction*flare+Vector((0,.004*scallop*v*v,-.010*scallop*v*v))
        return point,weights
    panel=bpy.data.objects['Detached draped sleeve '+side]
    for v in panel.data.vertices:
        row,col=divmod(v.index,25)
        bind_at(panel,v,*drape(col/24,row/13))
    lining=bpy.data.objects['Sleeve lining '+side]
    for j in range(37):
        u=j/36
        # The inset cord follows the actual polygon edge, including its weights.
        col=min(23,int(u*24));f=u*24-col
        left,lw=drape(col/24,1);right,rw=drape((col+1)/24,1)
        p=left.lerp(right,f);weights={k:(1-f)*lw.get(k,0)+f*rw.get(k,0) for k in lw.keys()|rw.keys()}
        ring=list(lining.data.vertices)[7*j:7*j+7]
        original=[lining.matrix_world@v.co for v in ring];center=sum(original,Vector())/7
        for vert,old in zip(ring,original):bind_at(lining,vert,p+(old-center)*.66,weights)
    for o in list(bpy.context.scene.objects):
        if o.name.startswith(tuple(s+' '+side for s in ('Arm band','Arm edging','Spiral bracer','Cuff stone','Sleeve fine drop','Sleeve drop'))):
            for v in o.data.vertices:
                point=o.matrix_world@v.co
                direction=point-Vector((point.x,.005,1.298))
                _,weights=skin(point.x,direction)
                store(o,v,weights)
        if o.name.startswith('Off shoulder braid '+side):
            # Ease from the original bodice attachment to the band instead of
            # allowing nearly coincident cloth vertices to pick different bones.
            rings=len(o.data.vertices)//7
            for v in o.data.vertices:
                s=(v.index//7)/(rings-1);t=ease((s-.45)/.55)
                if t<=0:continue
                old={o.vertex_groups[g.group].name:g.weight for g in v.groups}
                point=o.matrix_world@v.co
                dest=skin(max(.158,abs(point.x)),point-Vector((point.x,.005,1.298)))[1]
                store(o,v,{k:(1-t)*old.get(k,0)+t*dest.get(k,0) for k in old.keys()|dest.keys()})
    print('Sleeve fit',side,len(panel.data.vertices),len(lining.data.vertices))
# Preserve the source export's UVs, blend shapes, material slots and object transform.
face=bpy.data.objects['Face']
def join(obs,active):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:o.hide_set(False);o.select_set(True)
    bpy.context.view_layer.objects.active=active;bpy.ops.object.join()
join([o for o in bpy.context.scene.objects if o.type=='MESH' and o!=face],body)
join([body,face],face);face.name=face.data.name='Lhaeira'
arm.hide_set(False);arm.select_set(True)
bpy.ops.export_scene.fbx(filepath=str(out),use_selection=True,object_types={'MESH','ARMATURE'},bake_anim=False,
                         add_leaf_bones=False,use_mesh_modifiers=False,mesh_smooth_type='FACE',axis_forward='-Y',axis_up='Z',path_mode='STRIP')
print('Sleeves exported',out)
