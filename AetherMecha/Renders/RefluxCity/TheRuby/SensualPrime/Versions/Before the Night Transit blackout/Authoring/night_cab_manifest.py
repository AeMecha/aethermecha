"""Read the installed Azure Gate train assembly and its final assigned finishes."""
from pathlib import Path
import json,unreal as u
proj='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert L.load_level(proj+'/AzureGate/L_OpeningDream_AzureGate')
actors=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
data={}
for a in actors:
    name=a.get_actor_label()
    if not (name.startswith(('Azure Gate local','Kiln Gate local','Cab | ')) or 'sealed visor helmet' in name or 'traction tread' in name.lower()):continue
    c=a.root_component
    m=c.static_mesh if isinstance(c,u.StaticMeshComponent) else None
    path=lambda v:v.get_path_name().split('.')[0] if v else None
    data[name]=dict(mesh=path(m),type=c.get_class().get_name(),pos=c.relative_location.to_tuple(),rot=c.relative_rotation.to_tuple(),scale=c.relative_scale3d.to_tuple(),materials={str(n):path(c.get_material(c.get_material_index(n))) for n in c.get_material_slot_names()} if m else {})
(Path(__file__).resolve().parents[1]/'Source/AzureGate_Cab.json').write_text(json.dumps(data,indent=2))

