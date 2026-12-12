"""Build an insert double from the seated pilot's own curved lens and the watch's fitted face."""
from pathlib import Path
import bpy, math
from mathutils import Vector
src=Path(__file__).resolve().parents[1]/'Source/Relief'
bpy.ops.wm.read_factory_settings(use_empty=True)
def source(name):
    prior=set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(src/(name+'.fbx')),use_anim=False)
    return next(o for o in bpy.data.objects if o not in prior and o.type=='MESH')
visor=source('SM_Line_SealedHull')
verts=[];faces=[];face_uv=[];slot=[];mats=[]
def collect(obj,lens):
    remap={}
    for poly in obj.data.polygons:
        name=obj.material_slots[poly.material_index].name.split('.')[0]
        if lens:
            if name!='Visor':continue
            name='SignalGlass'
        elif name not in ('Ryder_Brows','Ryder_Iris','Ryder_Highlight','Ryder_EyeHighlight','Ryder_White','Ryder_Face','Ryder_Lashes','Ryder_Liner','Ryder_EyeRim') and poly.material_index not in (2,3,4):continue
        if name not in mats:mats.append(name)
        ids=[];tex=[]
        for loop in poly.loop_indices:
            vi=obj.data.loops[loop].vertex_index
            p=obj.matrix_world@obj.data.vertices[vi].co
            if lens:
                uv=((p.x+.142)/.28,(p.z-3.207)/.242)
            else:
                uv=obj.data.uv_layers.active.data[loop].uv[:]
                # Fit the brow and cheeks behind the gasket. The pilot faces +Y in Blender.
                p=Vector((-.005-p.x*.79,.269-p.y*.80,3.345+(p.z-1.605)*.81))
            if vi not in remap:remap[vi]=len(verts);verts.append(tuple(p))
            ids.append(remap[vi]);tex.append(uv)
        faces.append(ids);slot.append(mats.index(name));face_uv.extend(tex)
collect(visor,True)
d=bpy.data.meshes.new('Pilot insert');d.from_pydata(verts,[],faces);d.update()
o=bpy.data.objects.new('LockNinePilotInsideGlass',d);bpy.context.collection.objects.link(o)
for name in mats:d.materials.append(bpy.data.materials.new('Insert_'+name))
uv=d.uv_layers.new(name='Lens and face')
for p,s in zip(d.polygons,slot):p.material_index=s;p.use_smooth=True
for j,x in enumerate(face_uv):uv.data[j].uv=x
bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.export_scene.fbx(filepath=str(src/'SM_LockNine_PilotGlass.fbx'),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',bake_anim=False,mesh_smooth_type='FACE')
print('PILOT GLASS',mats,len(faces))
