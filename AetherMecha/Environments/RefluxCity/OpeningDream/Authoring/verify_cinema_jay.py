"""Audit the saved sequence, morphs, distance detail, skin materials and source audio imports."""
from pathlib import Path
import json, tempfile, wave, math
from array import array
import unreal as u
S=Path(__file__).resolve().parents[1]/'Source';B='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
e=u.EditorAssetLibrary
levels=u.get_editor_subsystem(u.LevelEditorSubsystem);assert levels.load_level(B+'/L_OpeningDream')
actors=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
jay=next(x for x in actors if x.get_actor_label()=='Jay | before Reflux')
c=jay.skeletal_mesh_component;sk=c.skeletal_mesh_asset
assert sk.get_name()=='SK_Jay_OpeningCinema_v4' and not c.get_editor_property('enable_update_rate_optimizations') and c.get_editor_property('force_mip_streaming')
assert sk.skeleton==u.load_asset('/Game/AetherMecha/Environments/BeachNight/Meshes/SK_Jay_BeachPortrait').skeleton
seq=u.load_asset(B+'/Edit/LS_OpeningDream');clean=u.load_asset(B+'/Edit/LS_OpeningDream_Clean')
marks={m.label for m in seq.get_marked_frames()};assert {'Recognition','Dark / city air'}<=marks
anim=u.load_asset(B+'/Performance/A_Jay_Above_Reflux_v3')
for edit in (seq,clean):
 clips=[];lodkeys=[]
 for binding in edit.get_bindings():
  for tr in binding.get_tracks():
   if isinstance(tr,u.MovieSceneSkeletalAnimationTrack):
    clips.extend(s.params.animation.get_name() for s in tr.get_sections() if s.params.animation)
   if isinstance(tr,u.MovieSceneIntegerTrack) and tr.get_property_name()=='ForcedLodModel':
    lodkeys=[(k.get_time().frame_number.value,k.get_value()) for k in tr.get_sections()[0].get_all_channels()[0].get_keys()]
 assert anim.get_name() in clips and lodkeys==[(0,1),(1080,2),(1284,1),(1440,2)],(clips,lodkeys)
curves={}
for suffix in ['EYE_Close_L','EYE_Close_R','BRW_Surprised','MTH_Up','MTH_A']:
 n=next(str(x) for x in sk.get_all_morph_target_names() if str(x).endswith('Fcl_'+suffix))
 times,values=u.AnimationLibrary.get_float_keys(anim,n)
 assert len(times)>=6
 if 'Close' in suffix:assert max(values)>.99 and min(values)<.02
 curves[suffix]={'key_count':len(times),'min':round(min(values),4),'max':round(max(values),4)}
sounds=[];roundtrip_error={}
with tempfile.TemporaryDirectory() as td:
 for tr in seq.get_tracks():
  if not isinstance(tr,u.MovieSceneAudioTrack):continue
  sec=tr.get_sections()[0];sound=sec.get_sound();assert sec.get_start_frame()==0 and sec.get_end_frame()==1800
  name=sound.get_name();f=Path(td)/(name+'.wav');job=u.AssetExportTask();job.object=sound;job.filename=str(f);job.automated=True;job.prompt=False;job.exporter=u.SoundExporterWAV();job.replace_identical=True
  assert u.Exporter.run_asset_export_task(job)
  with wave.open(str(f)) as actual,wave.open(str(S/f.name)) as src:
   assert actual.getframerate()==src.getframerate()==48000 and actual.getnchannels()==2
   assert actual.getnframes()==src.getnframes()
   largest=0
   while actual.tell()<actual.getnframes():
    a=array('h',actual.readframes(65536));b=array('h',src.readframes(65536))
    if a!=b:largest=max(largest,max(abs(x-y) for x,y in zip(a,b)))
   assert largest<=1,(name,largest)
   roundtrip_error[name]=largest
  sounds.append(name)
assert set(sounds)=={'SW_strangeWorld_Opening','SW_CityBelowStone_Opening'}
tool=u.get_editor_subsystem(u.SkeletalMeshEditorSubsystem);counts=[tool.get_num_verts(sk,i) for i in range(2)];assert counts[0]>counts[1]>0
textures={}
for s in sk.materials:
 n=str(s.material_slot_name)
 if not n.endswith(('_Face','_Lock','_Iris','_Cotton','_Skin')):continue
 tex=u.MaterialEditingLibrary.get_material_instance_texture_parameter_value(s.material_interface,'Surface')
 if tex:textures[n]=[tex.get_name(),tex.blueprint_get_size_x(),tex.blueprint_get_size_y()]
cfg=e.load_asset(B+'/Edit/MRQ_Opening_Review')
g=cfg.find_setting_by_class(u.MoviePipelineGameOverrideSetting)
assert not g.get_editor_property('use_lod_zero') and g.get_editor_property('texture_streaming')==getattr(u.MoviePipelineTextureStreamingMethod,'NONE')
# Compare local bone rotations in the native animation at the rail return. Eye turns precede the neck.
ext=u.AnimPoseExtensions
def local_angles(bone,ts):
 poses=[ext.get_anim_pose_at_time(anim,t,u.AnimPoseEvaluationOptions()) for t in ts]
 qs=[ext.get_bone_pose(p,bone,u.AnimPoseSpaces.LOCAL).rotation for p in poses]
 q0=qs[0];return [round(math.degrees(2*math.acos(min(1.0,abs(q.x*q0.x+q.y*q0.y+q.z*q0.z+q.w*q0.w)))),3) for q in qs]
tt=[53.25,53.5,54.5,55.5];attention={n:local_angles(n,tt) for n in ('J_Adj_L_FaceEye','J_Adj_R_FaceEye','J_Bip_C_Head','J_Bip_R_Ring2')}
assert attention['J_Adj_L_FaceEye'][1]>1.5 and attention['J_Adj_R_FaceEye'][1]>1.5 and attention['J_Bip_C_Head'][1]<.6,attention
report={'verified_actor':sk.get_name(),'native_stem_max_16bit_pcm_error':roundtrip_error,'facial_curves':curves,'attention_seconds':tt,'local_bone_angle_change_degrees':attention,'native_LOD_vertices':counts,'section_LOD_keys':lodkeys,'character_resident_textures':textures}
(S/'Jay_closeup_verification.json').write_text(json.dumps(report,indent=2));print('JAY_AND_AUDIO_VERIFIED',counts,sounds)

