import unreal as u,json,gzip
from pathlib import Path
S=u.AnimPoseSpaces;P=u.AnimPoseExtensions
root=Path('/mnt/MECHA/AetherMecha/Environments/RefluxCity/DreamsTunnel/Source/joints.json')
j=json.loads(root.read_text()); targetref=j['ref']
folder='/Game/AetherMecha/Characters/Jay/ShiftKit/A_Jay_Shift'
dest=Path(__file__).resolve().parents[1]/'Source'
def pack(t):return list(t.translation.to_tuple())+list(t.rotation.to_tuple())+list(t.scale3d.to_tuple())
for name in ['Berth','Stand','Speak','Repair']:
 anim=u.load_asset(folder+name);opts=u.AnimPoseEvaluationOptions();pose=P.get_anim_pose_at_time(anim,0,opts)
 bones=list(map(str,P.get_bone_names(pose)))
 ref={n:pack(P.get_ref_bone_pose(pose,n,S.WORLD)) for n in bones}
 shared=[n for n in targetref if n in bones and (n.startswith('J_Bip') or n.startswith('J_Adj') or n in ('Root','J_Root'))]
 samples=[]
 for f in range(round(anim.get_play_length()*24)+1):
  pose=P.get_anim_pose_at_time(anim,min(f/24,anim.get_play_length()),opts)
  samples.append([pack(P.get_bone_pose(pose,n,S.WORLD)) for n in shared])
 with gzip.open(dest/(name+'.json.gz'),'wt') as o:json.dump(dict(names=shared,ref=ref,samples=samples,seconds=anim.get_play_length()),o,separators=(',',':'))
 print('DONOR',name,anim.get_play_length(),len(bones),len(shared),bones[:12])
print('SHIFT_DONORS_SAVED')
