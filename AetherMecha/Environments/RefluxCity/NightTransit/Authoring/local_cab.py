"""Keep the complete leading coach of the film's Azure Gate local, at its original scale."""
from pathlib import Path
import bpy,bmesh
root=Path(__file__).resolve().parents[1]
source=root.parent/'OpeningDream/Source'
parts=[('Body','PlatformDoors/SM_KilnVestibuleCar'),('Armour','KilnFoundry/SM_KG_Armour'),
       ('Works','KilnFoundry/SM_KG_WorksPlate'),('Left','PlatformDoors/SM_KilnDoorLeft'),
       ('Right','PlatformDoors/SM_KilnDoorRight'),('Casings','PlatformDoors/SM_KilnDoorCasings')]
for name,part in parts:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(source/(part+'.fbx')))
    obj=next(o for o in bpy.context.scene.objects if o.type=='MESH')
    # Only remove the other two coaches. The whole front, its glazing, studs,
    # light guides, instrument recesses and running gear are the film geometry.
    bm=bmesh.new();bm.from_mesh(obj.data)
    remove=[v for v in bm.verts if (obj.matrix_world@v.co).x<5.82]
    bmesh.ops.delete(bm,geom=remove,context='VERTS')
    assert len(bm.faces)>0,(name,len(bm.verts))
    bm.to_mesh(obj.data);bm.free();obj.data.update()
    obj.name='SM_NightGate_'+name
    bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
    bpy.ops.export_scene.fbx(filepath=str(root/'Source'/(obj.name+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',bake_anim=False,mesh_smooth_type='FACE')
    print('AZURE LEAD',name,len(obj.data.polygons))

