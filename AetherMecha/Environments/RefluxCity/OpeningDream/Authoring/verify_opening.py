from pathlib import Path
import unreal as u, json
S=Path(__file__).resolve().parents[1]/'Source';B='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
E=u.EditorAssetLibrary
assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(B+'/L_OpeningDream')
a=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
names={x.get_actor_label():x for x in a}
seq=u.load_asset(B+'/Edit/LS_OpeningDream')
assert seq.get_playback_end()==1800 and seq.get_display_rate().numerator==24
rows={};info={}
for tr in seq.get_tracks():
 s=tr.get_sections()
 if isinstance(tr,u.MovieSceneCameraCutTrack):
  cuts=[(z.get_start_frame(),z.get_end_frame()) for z in s]
  assert cuts==[(0,228),(228,504),(504,792),(792,1080),(1080,1284),(1284,1440),(1440,1800)]
  info['camera_frame_ranges']=cuts
 if isinstance(tr,u.MovieSceneAudioTrack):
  n=s[0].get_sound();rows[n.get_name()]=float(n.duration);assert abs(float(n.duration)-75)<.002
assert set(rows)=={'SW_strangeWorld_Opening','SW_CityBelowStone_Opening'};info['audio_tracks']=rows
for n in ['Kiln Gate local','Outer ring express','Jay | before Reflux','Suspended vapor | tapered at Jay’s hands','Enclosing karst | floor, walls and ceiling','Great fluted stalactites','Shadow across the Bellows','The Bellows | white arc','The Bellows | copper rake','Dripstone curtains','Dust caught in the updraft','Two railway block signal circuits','The Bellows | district heat exchange']:assert n in names,n
anim=u.load_asset(B+'/Performance/A_Jay_Above_Reflux_v3')
ext=u.AnimPoseExtensions
heights={}
for t in [0,4,12,20,40,56,74]:
 p=ext.get_anim_pose_at_time(anim,float(t),u.AnimPoseEvaluationOptions())
 v={n:ext.get_bone_pose(p,'J_Bip_'+n,u.AnimPoseSpaces.WORLD).translation for n in ['C_Head','C_Hips','L_Foot','R_Hand','L_Hand']}
 assert abs(v['C_Head'].y-v['L_Foot'].y)>120 and abs(v['C_Head'].z-v['L_Foot'].z)<32
 heights[t]={n:[round(x,2) for x in q.to_tuple()] for n,q in v.items()}
info['posed_landmarks_cm']=heights
info['marked_anchors']=len(seq.get_marked_frames());info['instance_modules']=['DistrictBlock%02d'%i for i in range(9)]+['Retorts','SawtoothKilns','LiftTower']
for n in ('Review','Final'):
 cfg=u.load_asset(B+'/Edit/MRQ_Opening_'+n);o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting);aa=cfg.find_setting_by_class(u.MoviePipelineAntiAliasingSetting)
 info[n+'_preset']=[o.output_resolution.x,o.output_resolution.y,aa.spatial_sample_count]
assert info['Review_preset']==[1920,804,2] and info['Final_preset']==[3840,1608,8]
(S/'scene_verification.json').write_text(json.dumps(info,indent=2));print('DREAM_VERIFIED')

