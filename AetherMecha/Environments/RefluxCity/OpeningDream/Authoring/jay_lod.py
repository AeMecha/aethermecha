"""Keep LOD0 in both portrait cameras and reduce the lone actor only at city-view distance."""
import unreal as u,json
from pathlib import Path
S=Path(__file__).resolve().parents[1]/'Source';E=u.EditorAssetLibrary
sk=E.load_asset('/Game/AetherMecha/Environments/RefluxCity/OpeningDream/Performance/JayCinema_v4/SK_Jay_OpeningCinema_v4')
editor=u.get_editor_subsystem(u.SkeletalMeshEditorSubsystem)
assert editor.regenerate_lod(sk,2,False,False)
E.save_loaded_asset(sk,False)
counts=[editor.get_num_verts(sk,i) for i in range(2)];assert 0<counts[1]<counts[0],counts
p=S/'Jay_cinema_mesh.json';v=json.loads(p.read_text());v['LOD_vertices']=counts;v['LOD1_shots']=['High station','Title vista'];p.write_text(json.dumps(v,indent=2));print('JAY_DETAIL_READY',counts)

