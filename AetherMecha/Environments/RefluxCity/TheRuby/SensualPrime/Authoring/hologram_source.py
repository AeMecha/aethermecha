"""Sample the existing stage-right hologram directly on its reference skeleton."""
import unreal as u,json,gzip
from pathlib import Path
S=Path(__file__).resolve().parents[1]/'Source'
E=u.EditorAssetLibrary
anim=E.load_asset('/Game/AetherMecha/Characters/TheRuby/AnimeCast/VRoid/Sample4/Dances/A_f_dancing_affective1')
m=E.load_asset('/Game/AetherMecha/Characters/TheRuby/AnimeCast/VRoid/Sample4/SK_Sample4')
rig=json.loads((S/'partner_rigs.json').read_text())['Sample4']['bones']
names=[n for n in rig if n.startswith('J_Bip_') or n in ('Root','Position')]
N=round(anim.get_play_length()*24)+1;tracks={n:[] for n in names}
for f in range(N):
 p=u.AnimPoseExtensions.get_anim_pose_at_time(anim,min(anim.get_play_length(),f/24),u.AnimPoseEvaluationOptions())
 for n in names:
  w=u.AnimPoseExtensions.get_bone_pose(p,n,u.AnimPoseSpaces.WORLD);tracks[n].append([*w.translation.to_tuple(),*w.rotation.to_tuple()])
with gzip.open(S/'Unit03_motion.json.gz','wt') as out:json.dump({'N':N,'tracks':tracks},out,separators=(',',':'))
print('HOUSE_HOLOGRAM',N,anim.get_path_name(),tracks['J_Bip_C_Hips'][0])
