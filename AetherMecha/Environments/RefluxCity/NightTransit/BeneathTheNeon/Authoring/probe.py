from pathlib import Path
import json,unreal as u
D=Path(__file__).resolve().parents[1]/'Source'
L=u.get_editor_subsystem(u.LevelEditorSubsystem); A=u.get_editor_subsystem(u.EditorActorSubsystem)
assert L.load_level('/Game/AetherMecha/Environments/RefluxCity/OpeningDream/AzureGate/L_OpeningDream_AzureGate')
rows=[]
for a in A.get_all_level_actors():
 n=a.get_actor_label()
 if 'Lantern loader' not in n and 'EX-47E' not in n:continue
 c=a.root_component
 if not isinstance(c,u.StaticMeshComponent) or not c.static_mesh or a.is_hidden_ed():continue
 m=c.static_mesh
 rows.append(dict(name=n,mesh=m.get_path_name().split('.')[0],p=a.get_actor_location().to_tuple(),r=a.get_actor_rotation().to_tuple(),s=a.get_actor_scale3d().to_tuple(),parent=a.get_attach_parent_actor().get_actor_label() if a.get_attach_parent_actor() else '',mat=[x.get_path_name().split('.')[0] if x else None for x in c.get_materials()]))
(D/'rig.json').write_text(json.dumps(rows))
print('MECHS',len(rows))
