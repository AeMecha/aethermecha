from pathlib import Path
import unreal as u
L=u.get_editor_subsystem(u.LevelEditorSubsystem);assert L.load_level('/Game/AetherMecha/Cinematics/RefluxCity/NightTransit/BeneathTheNeon/L_BeneathTheNeon')
by=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
for p in [(16900-392,-5480-50,285),(16900,-5480+40,245),(16900,-5480-350,270),(16900+250,-5480+50,350),(16650,-4230,210),(3800,3250,780),(11080,1170,1260)]:
 print('POINT',p)
 for a in by:
  comp=a.root_component
  if not isinstance(comp,u.StaticMeshComponent):continue
  o,b=a.get_actor_bounds(False)
  if all(abs(x-y)<=r for x,y,r in zip(p,o.to_tuple(),b.to_tuple())) and max(b.to_tuple())>79:print('IN',a.get_actor_label(),o.to_tuple(),b.to_tuple())
