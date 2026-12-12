"""Preserve the field mech's castings and materials while restoring its leg pivots."""
from pathlib import Path
import bpy
from mathutils import Matrix
import json
scene=bpy.context.scene;scene.frame_set(795);dg=bpy.context.evaluated_depsgraph_get()
d=Path(__file__).resolve().parents[1]/'Source/Relief';pivots={}
for side in ('Port','Starboard'):
    for joint in ('Thigh','Shin','Foot','Ram'):
        name=joint+side
        orig=bpy.data.objects[name]
        pivot=orig.matrix_world.translation.copy()
        pivots[name]=[100*pivot.x,-100*pivot.y,100*pivot.z]
        objects=[orig]
        if joint=='Foot':
            objects += [ob for ob in scene.objects if ob.type=='MESH' and ob.name.startswith('Toe') and (('Starboard' in ob.name)==(side=='Starboard'))]
        copies=[]
        for ob in objects:
            ev=ob.evaluated_get(dg);mesh=bpy.data.meshes.new_from_object(ev,depsgraph=dg)
            mesh.transform(Matrix.Translation(-pivot)@ev.matrix_world)
            cp=bpy.data.objects.new('Bearing '+ob.name,mesh);scene.collection.objects.link(cp);copies.append(cp)
        bpy.ops.object.select_all(action='DESELECT')
        for cp in copies:cp.select_set(True)
        bpy.context.view_layer.objects.active=copies[0]
        if len(copies)>1:bpy.ops.object.join()
        assert bpy.ops.export_scene.fbx(filepath=str(d/('SM_LockNine_Load'+name+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',bake_anim=False,mesh_smooth_type='FACE')=={'FINISHED'}
(d/'LoadBearingPivots.json').write_text(json.dumps(pivots,indent=2))
print('PIVOTS EXPORTED')

