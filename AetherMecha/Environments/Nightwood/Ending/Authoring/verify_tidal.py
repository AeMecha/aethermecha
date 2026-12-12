"""Read back the saved sequence, its graded materials and the sung vowels at playback time."""
import sys
from pathlib import Path
import unreal as u
sys.path.insert(0,str(Path(__file__).parent))
from geography import *
b='/Game/AetherMecha/Environments/Nightwood/Ending'
assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(b+'/L_Nightwood_TidalReach')
seq=u.load_asset(b+'/Performance/LS_TheDoor_Ending')
actors=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
performer=next(a for a in actors if a.get_actor_label().startswith('Lhaeira | The Door'))
sk=performer.skeletal_mesh_component;anim=u.load_asset(b+'/Performance/A_Lhaeira_Littoral')
mesh=sk.skeletal_mesh_asset;eyes=[str(n) for n in mesh.get_all_morph_target_names()]
song=seq.find_tracks_by_type(u.MovieSceneAudioTrack)[0].get_sections()[0].get_sound()
assert song.get_name()=='SW_TheDoorBeneathTheNight'
assert seq.get_playback_end()==N
cuts=seq.find_tracks_by_type(u.MovieSceneCameraCutTrack)[0].get_sections()
assert len(cuts)==len(shots) and sum(s.get_end_frame()-s.get_start_frame() for s in cuts)==N
assert all(s.get_end_frame()==t.get_start_frame() for s,t in zip(cuts,cuts[1:]))
body=next(m for m in sk.get_materials() if m.get_name()=='MI_TideBody')
assert u.MaterialEditingLibrary.get_material_instance_texture_parameter_value(body,'Veins').get_name()=='T_TidalBodyVeins'
assert sum(a.get_actor_label().startswith('Ember cockle ') for a in actors)==11
for label in ('West lift core','Flooded terraces','Split seawall tower'):
 a=next(a for a in actors if a.get_actor_label()==label)
 assert a.static_mesh_component.static_mesh.get_num_triangles(0)>80,label
assert sum(isinstance(a,u.LocalFogVolume) for a in actors)>=23
assert len(next(a for a in actors if a.get_actor_label()=='Ember cockle 1').static_mesh_component.static_mesh.static_materials)==6
grooms=[s.get_editor_property('params').get_editor_property('groom_cache').get_name() for binding in seq.get_bindings() for track in binding.find_tracks_by_type(u.MovieSceneGroomCacheTrack) for s in track.get_sections()]
assert len(grooms)==6 and all(n.startswith('TidalGuard') for n in grooms)
src=json.loads((ROOT/'Source/sung_vowels.json').read_text())
import bisect
errs=[]
for s,data in src.items():
 k=next(n for n in eyes if n.endswith('Fcl_MTH_'+s))
 tt,v=u.AnimationLibrary.get_float_keys(anim,k)
 assert len(tt)>800 and max(v)>.20,(k,len(tt),max(v))
 for f in range(0,N-2,7):
  t=f/24;j=max(0,min(len(v)-2,bisect.bisect_right(tt,t)-1));p=max(0,min(1,(t-tt[j])/(tt[j+1]-tt[j])))
  errs.append(abs(v[j]*(1-p)+v[j+1]*p-data[f]))
assert max(errs)<.002, max(errs)
print('TIDAL_FILM_VERIFIED',N,len(cuts),len(grooms),max(errs),song.duration)
