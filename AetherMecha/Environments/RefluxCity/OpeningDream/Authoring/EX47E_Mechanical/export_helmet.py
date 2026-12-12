"""Capture the live helmet socket for the stand-alone Blender inspection."""
from pathlib import Path
import json,gzip,unreal as u
d=Path(__file__).resolve().parents[2]/'Source/EX47E_Mechanical/Pilot'
folder='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/EX47E_Mechanical'
level=u.get_editor_subsystem(u.LevelEditorSubsystem);level.load_level(folder+'/L_OpeningDream_EX47E_Mechanical')
seq=u.load_asset(folder+'/LS_OpeningDream_EX47E_Mechanical');edit=u.LevelSequenceEditorBlueprintLibrary
edit.open_level_sequence(seq);actors=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
by={a.get_actor_label():a for a in actors};helmet=by['Lantern loader | operator visor'];cab=by['Lantern loader | Carriage'];operator=by['Lantern loader | Pilot']
rows={}
for f in range(648,985):
 edit.set_current_time(f);p=helmet.get_actor_location();r=helmet.get_actor_rotation()
 rows[f]=[p.x+185,p.y,p.z,r.roll,r.pitch,r.yaw,*helmet.get_actor_scale3d().to_tuple()]
with gzip.open(d/'HelmetSocket.json.gz','wt') as fp:json.dump(rows,fp,separators=(',',':'))
print('EX47 SUCCESS',len(rows))
