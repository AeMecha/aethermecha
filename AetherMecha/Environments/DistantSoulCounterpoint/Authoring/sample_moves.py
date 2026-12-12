"""Sample the project's continuous Rocketbox dance takes on one reference rig."""
import unreal as u,gzip,json
from pathlib import Path
src=Path(__file__).resolve().parents[1]/'Source'
folder='/Game/AetherMecha/Characters/TheRuby/AnimeCast/VRoid/HairSample/Dances/'
reference=json.loads((src.parents[1]/'Nightwood/Source/cast_motion.json').read_text())['source']
lib=u.AnimPoseExtensions;op=u.AnimPoseEvaluationOptions()
names=[k for k in reference if k.startswith('J_Bip_') and not k.endswith('_end')]
def pack(t):
 p,q=t.translation,t.rotation
 return [round(v,7) for v in [p.x,p.y,p.z,q.x,q.y,q.z,q.w]]
out={}
for move in ('m_dancing_cool0','m_dancing_cool1','m_dancing_aggressive1','f_dancing_affective0','f_dancing_affective1','f_dancing_cool0','f_dancing_cool1'):
 seq=u.load_asset(folder+'A_'+move);assert seq,move
 samples={k:[] for k in names}
 for i in range(1+round(seq.get_play_length()*30)):
  pose=lib.get_anim_pose_at_time(seq,min(i/30,seq.get_play_length()),op)
  for k in names:samples[k].append(pack(lib.get_bone_pose(pose,k,u.AnimPoseSpaces.LOCAL)))
 out[move]=samples
with gzip.open(src/'dance_takes.json.gz','wt',compresslevel=3) as f:json.dump(out,f,separators=(',',':'))
print('SAMPLED_DANCES',len(names))
