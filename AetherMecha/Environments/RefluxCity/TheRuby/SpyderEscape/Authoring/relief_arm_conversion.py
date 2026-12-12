"""Field retrofit. Keep the factory shoulder and upper arm; the tool carriage begins at its elbow."""
from pathlib import Path
import bpy,re,math
from mathutils import Vector
D=Path(__file__).resolve().parents[1]/'Source/Relief'
scene=bpy.context.scene;scene.frame_set(795);deps=bpy.context.evaluated_depsgraph_get()
objects=[]
for o in list(scene.objects):
 if o.type!='MESH' or o.hide_render or o.name.startswith(('Wake ','KilnGateSurvey','SurveyFix','Thigh','ShinPort','ShinStarboard','Foot','Toe','Ram','Gauntlet','Hand','Phalanx')) or re.match(r'(Port|Starboard)\d',o.name):continue
 obj=o.evaluated_get(deps);me=bpy.data.meshes.new_from_object(obj,depsgraph=deps);me.transform(obj.matrix_world)
 copy=bpy.data.objects.new('Watch '+o.name,me);scene.collection.objects.link(copy);objects.append(copy)
bpy.ops.object.select_all(action='DESELECT')
for o in objects:o.select_set(True)
bpy.context.view_layer.objects.active=objects[0];bpy.ops.object.join()
bpy.ops.export_scene.fbx(filepath=str(D/'SM_Line_WatchHull.fbx'),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',bake_anim=False,mesh_smooth_type='FACE')
base=Path(__file__).resolve().parents[2]/'SpyderTunnel/Authoring/bore.py';env={'__file__':str(base)};exec(base.read_text().split('b=Mesh()')[0],env);env['src']=D;Mesh=env['Mesh']
for rotary in (True,False):
 m=Mesh()
 def shell(stations,mat):
  rings=[]
  for y,x,z in stations:
   rings.append([(x*a,y,z*b) for a,b in [(-.68,-1),(.68,-1),(1,-.62),(1,.55),(.63,1),(-.63,1),(-1,.55),(-1,-.62)]])
  for a,b in zip(rings,rings[1:]):
   for j in range(8):m.poly([a[j],b[j],b[(j+1)%8],a[(j+1)%8]],mat)
  m.poly(rings[0][::-1],mat);m.poly(rings[-1],mat)
 shell([(-.29,.19,.20),(-.16,.30,.30),(.12,.33,.31),(.43,.30,.23),(.68,.205,.17)],'Porcelain')
 for side in [-1,1]:
  m.tube([(0,0,0),(side*.35,0,0)],.156,'Graphite',32);m.tube([(side*.32,0,0),(side*.36,0,0)],.113,'Steel',32)
  for j in range(3):m.box((side*(.321-j*.015),.085+j*.105,.035),(.014,.065,.032),'CabGuide')
  m.tube([(side*.16,-.21,-.095),(side*.24,-.08,-.24),(side*.195,.38,-.18)],.032,'Rubber',12)
 if rotary:
  m.tube([(0,.50,0),(0,.75,0)],.198,'Iron',32)
 else:
  shell([(.49,.22,.207),(.67,.22,.198),(1.22,.155,.144),(1.56,.17,.151)],'Graphite')
  for side in [-1,1]:
   m.box((side*.172,.92,.065),(.034,.64,.043),'Steel')
   m.box((side*.173,.98,.088),(.037,.30,.009),'CabGuide')
  m.tube([(0,1.46,0),(0,1.72,0)],.165,'Steel',32);m.tube([(0,1.705,0),(0,1.725,0)],.119,'Graphite',32)
  m.tube([(0,1.723,0),(0,1.728,0)],.076,'Laser')
 m.save('SM_Line_'+('RotaryForearm' if rotary else 'PlasmaForearm'))

