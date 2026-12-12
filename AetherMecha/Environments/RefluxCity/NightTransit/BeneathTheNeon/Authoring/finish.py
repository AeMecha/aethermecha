"""Stage the working-height counters, community stools and a hand-aligned diagnostic insert."""
import math,sys,json
from pathlib import Path
import unreal as u
D=Path(__file__).resolve().parents[1]/'Source'
sys.path.insert(0,str(D.parents[1]/'Authoring'))
from assets import B,dream,load,E,save
P=B+'/BeneathTheNeon';L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem);U=u.get_editor_subsystem(u.UnrealEditorSubsystem);V=u.Vector;R=u.Rotator;F=u.FrameNumber
assert L.load_level(P+'/L_BeneathTheNeon')
seq=load(P+'/LS_BeneathTheNeon');world=U.get_editor_world();acts=A.get_all_level_actors();by={a.get_actor_label():a for a in acts}
anim=u.AnimPoseExtensions
def bone(clip,t,name):
 pose=anim.get_anim_pose_at_time(clip,t,u.AnimPoseEvaluationOptions())
 return anim.get_bone_pose(pose,name,u.AnimPoseSpaces.WORLD).translation
def loc(p):return V(*p)
def box(name,p,dim,mat,yaw=0):
 label='Service key / '+name
 a=by.get(label) or A.spawn_actor_from_class(u.StaticMeshActor,p,R(yaw=yaw));a.set_actor_label(label);a.set_folder_path('Maintenance bays / terminal');a.tags=['NightTransit']
 c=a.static_mesh_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_static_mesh(load('/Engine/BasicShapes/Cube'));c.set_material(0,load(dream+'/Materials/M_'+mat));a.set_actor_location(p,False,False);a.set_actor_scale3d(V(*(v/100 for v in dim)));a.set_actor_enable_collision(False)
 return a
for a in acts:
 name=a.get_actor_label();scale=a.get_actor_scale3d()
 if name.startswith('Broth / counter'):a.set_actor_scale3d(V(.95,.95,.76))
 if 'Repurposed station stool' in name:
  pp=a.get_actor_location()
  if pp.x>13000 and pp.y>1000:
   # The published bar take is recorded with an elevated seat. Match its
   # actual pelvis and ankle height, including the local stool model bounds.
   c=a.static_mesh_component;bounds=c.static_mesh.get_bounds();top=bounds.origin.z+bounds.box_extent.z
   miner=min([b for b in acts if b.get_actor_label().startswith('family / Ruby_Miner')],key=lambda b:b.get_actor_location().distance(pp))
   clip=load(json.loads((D/'assets.json').read_text())['A_Miner_Bar_Talking'])
   skeleton_pose=anim.get_reference_pose(clip.get_editor_property('skeleton'))
   names=[str(n) for n in anim.get_bone_names(skeleton_pose)]
   pelvis=next(n for n in names if n.lower().endswith(('pelvis','hips','hip')))
   hip=bone(clip,3,pelvis);assert hip.z>35,(pelvis,hip)
   hips=u.MathLibrary.transform_location(miner.get_actor_transform(),hip)
   dest=V(hips.x,hips.y,pp.z);a.set_actor_location(dest,False,False);a.set_actor_scale3d(V(1.04,1.04,(hips.z-pp.z-11)/top))
   print('STOOL',name,hip,pp,hips)
 # Normalized performance coordinates for cast rigs facing -Y.
 if isinstance(a,u.SkeletalMeshActor) and (' / Sample' in name or ' / passer Sample' in name) and not name.startswith(('club /','forgotten / Sample')):
  if ' / passer' in name:
   bind=next((b for b in seq.get_bindings() if a in seq.locate_bound_objects(b,world)),None)
   if bind:
    tr=bind.find_tracks_by_type(u.MovieScene3DTransformTrack)
    if tr:
     ch=tr[0].get_sections()[0].get_all_channels()[5];r=ch.get_default()
     # A heading authored for one of the +Y lead-character rigs.
     ch.set_default(-90 if 'Sample3' in name else 90)
  else:
   if not 'NeonHeading' in map(str,a.tags) and '40a Jay / calibration contact' not in by:
    a.set_actor_rotation(R(yaw=(a.get_actor_rotation().yaw+180)%360),False);a.tags=list(a.tags)+['NeonHeading']
 if name.startswith('Jay / diagnostic bench'):
  # The actor below carries his own small service key in the mechanics' aisle.
  pass
jay=by['bay / Jay'];clip=load(P+'/A_JayAtBench');pose=bone(clip,6,'J_Bip_R_Index3');w=u.MathLibrary.transform_location(jay.get_actor_transform(),pose)
z=105;print('JAY CONTROL world',w)
box('cast pedestal',V(w.x+1.8,w.y+2.2,(w.z-4+z)*.5),(6.5,6.5,w.z-z-4),'Iron')
box('terminal rim',V(w.x,w.y,w.z-3.3),(14,11,4.5),'RailSkirt',35)
box('vitreous face',V(w.x,w.y,w.z-1.05),(12.0,9.0,.6),'BlockGlass',35)
box('phosphor key',V(w.x,w.y,w.z-.55),(3.2,1.6,.30),'IceLamp',35)
for k in range(3):box('readout '+str(k),V(w.x+2.1-k*.6,w.y-2.4-k*.42,w.z-.63),(3.8-k*.5,.20,.25),'Amber',35)
# Offset only the terminal gesture inside its dedicated insert, with both joins at cuts.
lo=4894;hi=4966
bind=next(b for b in seq.get_bindings() if str(b.get_display_name())=='bay / Jay')
tr=bind.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0]
for s in tr.get_sections():tr.remove_section(s)
for a,b,offset in [(4296,lo,0),(lo,hi,3.5),(hi,5520,((hi-4296)/24)%12)]:
 sect=tr.add_section();sect.set_range(a,b);q=sect.params;q.animation=clip;q.first_loop_start_frame_offset=F(round(offset*24000));sect.params=q
label='40a Jay / calibration contact'
cam=by.get(label) or A.spawn_actor_from_class(u.CineCameraActor,w+V(60,-48,33),R());cam.set_actor_label(label);cam.tags=['NightTransit'];cam.set_folder_path('Cameras / bay')
cc=cam.get_cine_camera_component();fb=cc.filmback;fb.sensor_width=36;fb.sensor_height=20.25;cc.filmback=fb;cc.current_focal_length=40;cc.current_aperture=5.6
fs=cc.focus_settings;fs.focus_method=u.CameraFocusMethod.MANUAL;fs.manual_focus_distance=70;cc.focus_settings=fs
for b in list(seq.get_bindings()):
 if str(b.get_display_name())==label:b.remove()
b=seq.add_possessable(cam);sec=b.add_track(u.MovieScene3DTransformTrack).add_section();sec.set_range(lo,hi);chs=sec.get_all_channels()
for f in range(lo,hi+1,4):
 k=(f-lo)/(hi-lo);e=k*k*(3-2*k)
 target=w+V(0,0,3-e*2);pos=w+V(54-e*6,-43+e*4,35-e*3)
 ro=u.MathLibrary.find_look_at_rotation(pos,target)
 for ch,val in zip(chs,(*pos.to_tuple(),0,ro.pitch,ro.yaw,1,1,1)):ch.add_key(F(f),float(val),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
cuts=seq.find_tracks_by_type(u.MovieSceneCameraCutTrack)[0]
for s in cuts.get_sections():
 if s.get_start_frame()==lo and s.get_end_frame()==5026:s.set_start_frame(hi)
 elif s.get_start_frame()==lo and s.get_end_frame()==hi:cuts.remove_section(s)
s=cuts.add_section();s.set_range(lo,hi);s.set_camera_binding_id(seq.get_binding_id(b))
marks=json.loads((D/'edit.json').read_text())
if not any(n==label for a,b,n in marks):
 marks=[(hi if a==lo else a,b,n) for a,b,n in marks]+[(lo,hi,label)];marks.sort()
 (D/'edit.json').write_text(json.dumps(marks,indent=2))
 f=u.MovieSceneMarkedFrame();f.frame_number=F(lo);f.label=label;seq.add_marked_frame(f)
seq.delete_marked_frames()
for frame,end,label_text in marks:
 marker=u.MovieSceneMarkedFrame();marker.frame_number=F(frame);marker.label=label_text;seq.add_marked_frame(marker)
for name,lo,hi in [('Crowd',1922,3839),('Bay',4822,5026)]:
 base=P+'/MRQ_Neon';cfg=load(base+name) if E.does_asset_exist(base+name) else E.duplicate_asset(base+'Master',base+name)
 dst=cfg.find_or_add_setting_by_class(u.MoviePipelineOutputSetting);dst.output_directory=u.DirectoryPath(str(D.parent/'Frames'/name));dst.use_custom_playback_range=True;dst.custom_start_frame=lo;dst.custom_end_frame=hi;save(cfg)
save(seq);assert L.save_current_level()
print('COMMUNITY AND CONTACT READY')
