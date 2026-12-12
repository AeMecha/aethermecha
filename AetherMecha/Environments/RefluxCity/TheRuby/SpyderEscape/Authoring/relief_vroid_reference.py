"""Cache the native VRoid bind poses and the complete, unmodified Unreal motion takes used for the exchange."""
import json,unreal as u
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'Source/Relief';T=u.AssetToolsHelpers.get_asset_tools();A=u.get_editor_subsystem(u.EditorActorSubsystem)
E=u.EditorAssetLibrary;ex=u.AnimPoseExtensions;opt=u.AnimPoseEvaluationOptions()
def vals(t):return [*t.translation.to_tuple(),*t.rotation.to_tuple(),*t.scale3d.to_tuple()]
for name in ('Sample1','Sample2','Sample3','Sample4','HairSample'):
 folder='/Game/AetherMecha/Characters/TheRuby/AnimeCast/VRoid/'+name
 mesh=u.load_asset(folder+'/SK_'+name);anim=u.load_asset(E.list_assets(folder+'/Dances',recursive=True)[0])
 actor=A.spawn_actor_from_class(u.SkeletalMeshActor,u.Vector());c=actor.skeletal_mesh_component;c.set_skeletal_mesh_asset(mesh);pose=ex.get_anim_pose_at_time(anim,0,opt)
 bones={str(b):[str(c.get_parent_bone(b)),vals(ex.get_ref_bone_pose(pose,b,u.AnimPoseSpaces.LOCAL)),vals(ex.get_ref_bone_pose(pose,b,u.AnimPoseSpaces.WORLD))] for b in [c.get_bone_name(i) for i in range(c.get_num_bones())]}
 (D/('VR_'+name+'.json')).write_text(json.dumps(bones))
 print('CAST',name,list(bones)[:11],str([str(a.material_slot_name) for a in mesh.materials])[:95]);A.destroy_actor(actor)
refs={}
for mode,path in [('run','Unarmed/Jog/MF_Unarmed_Jog_Fwd'),('walk','Unarmed/Walk/MF_Unarmed_Walk_Fwd'),('idle','Unarmed/MM_Idle'),('brace','Rifle/MF_Rifle_Idle_ADS'),('back','Rifle/Walk/MF_Rifle_Walk_Bwd')]:
 an=u.load_asset('/Game/Characters/Mannequins/Anims/'+path);count=round(an.get_play_length()*60);rows=[]
 names=['root','pelvis','spine_01','spine_02','spine_03','spine_04','spine_05','neck_01','head']+[b+'_'+s for s in 'lr' for b in ['clavicle','upperarm','lowerarm','hand','index_01','index_02','middle_01','pinky_01','thumb_01','thigh','calf','foot','ball']]
 names+=['%s_0%d_%s'%(digit,k,side) for side in 'lr' for digit in ('thumb','index','middle','ring','pinky') for k in range(1,4) if '%s_0%d_%s'%(digit,k,side) not in names]
 for i in range(count+1):
  pose=ex.get_anim_pose_at_time(an,an.get_play_length()*i/count,opt)
  rows.append({n:vals(ex.get_bone_pose(pose,n,u.AnimPoseSpaces.WORLD))[:7] for n in names})
 refs[mode]={'duration':an.get_play_length(),'frames':rows,'rest':{n:vals(ex.get_ref_bone_pose(pose,n,u.AnimPoseSpaces.WORLD)) for n in names}}
(D/'VR_Mocap.json').write_text(json.dumps(refs,separators=(',',':')));print('EX47 SUCCESS')

