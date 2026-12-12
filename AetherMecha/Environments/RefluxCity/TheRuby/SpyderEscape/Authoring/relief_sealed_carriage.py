"""Bake the closed survey canopy into the planted line pose and bridge the new forearm pivots."""
from pathlib import Path
import bpy,re
from mathutils import Matrix
D=Path(__file__).resolve().parents[1]/'Source/Relief'
scene=bpy.context.scene
scene.frame_set(795)
base=bpy.data.objects['Carriage'].matrix_world.copy()
scene.frame_set(816)
deps=bpy.context.evaluated_depsgraph_get()
delta=base @ bpy.data.objects['Carriage'].matrix_world.inverted()
objects=[]
for o in list(scene.objects):
 if o.type!='MESH' or o.hide_render or o.name.startswith(('Wake ','KilnGateSurvey','SurveyFix','Thigh','ShinPort','ShinStarboard','Foot','Toe','Ram','Gauntlet','Hand','Phalanx')) or re.match(r'(Port|Starboard)\d',o.name):continue
 obj=o.evaluated_get(deps);me=bpy.data.meshes.new_from_object(obj,depsgraph=deps);me.transform(delta @ obj.matrix_world)
 copy=bpy.data.objects.new('Closed '+o.name,me);scene.collection.objects.link(copy);objects.append(copy)
bpy.ops.object.select_all(action='DESELECT')
for o in objects:o.select_set(True)
bpy.context.view_layer.objects.active=objects[0];bpy.ops.object.join()
bpy.ops.export_scene.fbx(filepath=str(D/'SM_Line_SealedHull.fbx'),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',bake_anim=False,mesh_smooth_type='FACE')
file=Path(__file__).resolve().parents[2]/'SpyderTunnel/Authoring/bore.py';env={'__file__':str(file)};exec(file.read_text().split('b=Mesh()')[0],env);env['src']=D;m=env['Mesh']()
for side in (-1,1):
 for edge in (-1,1):
  path=[(side*(1.27+edge*.10),.02,2.68),(side*(1.43+edge*.11),-.35,2.48),(side*(1.52+edge*.11),-.90,2.45)]
  m.tube(path,.12,'Graphite',12)
  m.tube([(x,y,z+.094) for x,y,z in path],.045,'Steel',8)
 m.tube([(side*1.36,-.9,2.45),(side*1.68,-.9,2.45)],.215,'Graphite',40)
 m.tube([(side*1.65,-.9,2.45),(side*1.70,-.9,2.45)],.13,'Steel',40)
m.save('SM_Line_ArmSupport')
