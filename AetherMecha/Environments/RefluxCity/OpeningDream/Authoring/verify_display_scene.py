"""Audit the saved scene, both editions, display materials and projection animation."""
import unreal as u
from pathlib import Path
import json
base='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(base+'/L_OpeningDream')
actors=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
named={a.get_actor_label():a for a in actors}
for name in ['Kiln Gate | rose neon over canopy','Relay | jade blade on the west tower','Night market | two-color marquee','Lower Transit | departures and transfer board','The Bellows | live pressure board','Outer ring | lift landing indicator','Kiln Gate | projected line orrery','Canary | Body','Canary | Near','Canary | Far']:
 c=named[name].static_mesh_component
 assert c.static_mesh and all(m and 'DefaultMaterial' not in m.get_name() for m in c.get_materials()),name
report={}
for edit in ['LS_OpeningDream','LS_OpeningDream_Clean']:
 seq=u.load_asset(base+'/Edit/'+edit)
 tracks=[t for t in seq.get_tracks() if isinstance(t,u.MovieSceneAudioTrack)]
 names=[]
 for t in tracks:
  sections=t.get_sections();assert len(sections)==1
  s=sections[0];assert s.get_start_frame()==0 and s.get_end_frame()==1800
  names.append(s.get_sound().get_name())
 assert sorted(names)==['SW_CityBelowStone_Opening','SW_strangeWorld_Opening'],names
 lengths={}
 for b in seq.get_bindings():
  label=str(b.get_display_name())
  if label in ('Kiln Gate | projected line orrery','Canary | Near','Canary | Far'):
   track=next(t for t in b.get_tracks() if isinstance(t,u.MovieScene3DTransformTrack));chs=track.get_sections()[0].get_all_channels()
   keys=chs[5 if 'orrery' in label else 3].get_keys()
   vals=[k.get_value() for k in keys];assert len(keys)>100 and max(vals)-min(vals)>40
   lengths[label]=len(keys)
 assert len(lengths)==3
 report[edit]={'audio':names,'animated_projection_keys':lengths}
(Path(__file__).resolve().parents[1]/'Source/Neon_scene_verification.json').write_text(json.dumps(report,indent=2));print('NEON_SCENE_VERIFIED',report)

