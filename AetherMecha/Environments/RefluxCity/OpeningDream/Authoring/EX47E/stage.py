"""Rebind an isolated copy of the latest Opening Dream to the modular EX-47E."""
import unreal as u
import gzip,json
from pathlib import Path
E=u.EditorAssetLibrary;L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
W=u.get_editor_subsystem(u.UnrealEditorSubsystem);T=u.AssetToolsHelpers.get_asset_tools()
R='/Game/AetherMecha/Environments/RefluxCity/OpeningDream';old=R+'/CloudPortrait';F=R+'/EX47E'
out=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/EX47E');out.mkdir(exist_ok=True)
src=Path(__file__).resolve().parents[2]/'Source/EX47E';V=u.Vector;Rot=u.Rotator
def save(asset):assert E.save_loaded_asset(asset,False),asset.get_name()
def copy(obj,path):
 a=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(obj.get_path_name(),path)
 assert a,path;return a
def mesh(n):return u.load_asset(F+'/Modules/SM_EX47E_'+n)
assert L.load_level(old+'/L_OpeningDream_CloudPortrait')
prior=u.load_asset(old+'/LS_OpeningDream_CloudPortrait');world=W.get_editor_world();ids={}
for b in prior.get_bindings():
 if not b.get_parent().is_valid():
  objects=prior.locate_bound_objects(b,world)
  if len(objects)==1 and isinstance(objects[0],u.Actor):ids[b.get_id().export_text()]=objects[0].get_name()
level=F+'/L_OpeningDream_EX47E'
if not E.does_asset_exist(level):assert u.EditorLoadingAndSavingUtils.save_map(world,level)
assert L.load_level(level)
world=W.get_editor_world();actors=A.get_all_level_actors();byid={a.get_name():a for a in actors}
by={a.get_actor_label():a for a in actors}
seq=copy(prior,F+'/LS_OpeningDream_EX47E')
def ct(s):return next(t for t in s.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack))
cuts=ct(seq).get_sections()
for b in list(seq.get_bindings()):
 if b.get_parent().is_valid() or seq.locate_bound_objects(b,world):continue
 fresh=seq.add_possessable(byid[ids[b.get_id().export_text()]])
 matched=[s for s in cuts if s.get_camera_binding_id().export_text()==seq.get_binding_id(b).export_text()]
 b.move_binding_contents(fresh)
 for s in matched:s.set_camera_binding_id(seq.get_binding_id(fresh))
 b.remove()
def loader(n):return by['Lantern loader | '+n]
def spawned(name,cls):
 label='EX-47E | '+name
 if label in by:return by[label]
 a=A.spawn_actor_from_class(cls,V(-5665,9300,-2744));a.set_actor_label(label);a.set_folder_path('Lantern tenements / EX-47E');by[label]=a;return a
def bind(s,a):
 return next((b for b in s.get_bindings() if a in s.locate_bound_objects(b,world)),None) or s.add_possessable(a)
snap=u.AttachmentRule.SNAP_TO_TARGET
def follow(a,parent):
 a.root_component.set_mobility(u.ComponentMobility.MOVABLE);a.attach_to_actor(parent,'',snap,snap,snap,False)
def setmesh(a,m):
 c=a.static_mesh_component;c.set_editor_property('override_materials',[]);c.set_static_mesh(mesh(m));assert c.static_mesh
car=loader('Carriage')
thermal=[car]
for part in ('Carriage','ShinGuard','Canopy'):setmesh(loader(part),part)
for side in ('Port','Starboard'):
 for part in ('UpperArm','Gauntlet','Thigh','Shin','Foot','Hand'):
  a=loader(part+side);setmesh(a,part+side)
  if part in ('UpperArm','Gauntlet','Thigh','Shin'):thermal.append(a)
 setmesh(loader('Lamp'+side),'Lamp')
# Old projected data across the glass is replaced by the on-board articulated terminal.
loader('Telemetry').static_mesh_component.set_static_mesh(None)
jmesh=u.load_asset('/Game/AetherMecha/Characters/Jay/ReferenceEdition/SK_Jay_Reference')
clipname='A_Jay_EX47E_Controls';path=F+'/'+clipname
if E.does_asset_exist(path):clip=u.load_asset(path)
else:
 fac=u.AnimSequenceFactory();fac.target_skeleton=jmesh.skeleton;clip=T.create_asset(clipname,F,u.AnimSequence,fac)
with gzip.open(src/'Jay_SeatedControls.json.gz','rt') as f:tracks=json.load(f)
ctrl=clip.controller;ctrl.open_bracket('Preserve the support footrests, grips and latch press on Jay',False)
try:
 ctrl.remove_all_bone_tracks(False);ctrl.set_frame_rate(u.FrameRate(120,1),False);ctrl.set_frame_rate(u.FrameRate(24,1),False);ctrl.set_number_of_frames(u.FrameNumber(336),False)
 for name,rows in tracks.items():
  ctrl.add_bone_curve(name,False)
  if all(max(abs(a-b) for a,b in zip(r,rows[0]))<1e-7 for r in rows):rows=rows[:1]
  assert ctrl.set_bone_track_keys(name,[V(*k[:3]) for k in rows],[u.Quat(*k[3:7]) for k in rows],[V(*k[7:]) for k in rows],False)
finally:ctrl.close_bracket(False)
save(clip)
driver=loader('Pilot');skin=driver.skeletal_mesh_component;skin.set_skeletal_mesh_asset(jmesh);skin.set_editor_property('override_materials',[])
hidden=u.load_asset(F+'/Materials/M_EX47E_HiddenInsideHelmet')
for n in skin.get_material_slot_names():
 if str(n).split('_')[-1] in ('Hair','Lock','Knit','Scarf','Face','Liner','Brows','Mouth','Iris','Catchlight','Sclera','Lashes','EyeRim'):
  skin.set_material(skin.get_material_index(n),hidden)
skin.set_animation(clip)
tr=next(t for t in bind(seq,driver).get_tracks() if isinstance(t,u.MovieSceneSkeletalAnimationTrack))
for sec in tr.get_sections():
 prm=sec.params;prm.animation=clip;prm.start_frame_offset=u.FrameNumber(0);sec.params=prm
helmet=loader('operator visor');setmesh(helmet,'Helmet')
ev=u.AnimPoseExtensions;ref=ev.get_reference_pose(jmesh.skeleton)
def refbone(n):return ev.get_ref_bone_pose(ref,n,u.AnimPoseSpaces.WORLD)
head=refbone('J_Bip_C_Head')
eye=(refbone('J_Adj_L_FaceEye').translation+refbone('J_Adj_R_FaceEye').translation)*.5
helmet.attach_to_component(skin,'J_Bip_C_Head',snap,snap,snap,False)
hc=helmet.static_mesh_component;hc.set_relative_location(head.inverse_transform_location(eye+V(0,-1.6,0)),False,False)
inv=u.Quat(-head.rotation.x,-head.rotation.y,-head.rotation.z,head.rotation.w)
hc.set_relative_rotation((inv*Rot(yaw=90).quaternion()).rotator(),False,False);hc.set_relative_scale3d(V(*(1.04/s for s in head.scale3d.to_tuple())))
systems=spawned('cooling and cab systems',u.EX47ESystems);follow(systems,car)
for key,val in dict(chassis=car,windshield=loader('Canopy'),cylinders=[loader('HatchCylinder'+s) for s in ('Port','Starboard')],
 piston_rods=[loader('HatchRod'+s) for s in ('Port','Starboard')],circuit_modules=thermal).items():systems.set_editor_property(key,val)
lights=[]
for side in ('Port','Starboard'):
 hand=spawned(side+' replaceable gripper',u.EX47EHand);follow(hand,loader('Hand'+side))
 hand.set_editor_property('starboard',side=='Starboard');hand.set_editor_property('finger_meshes',[mesh('Phalanx'+str(i)) for i in range(3)])
 hand.rerun_construction_scripts() if hasattr(hand,'rerun_construction_scripts') else None
 hand.set_grip(.21 if side=='Port' else .27)
 # Set the three segments even when the editor was started without property notifications.
 for cmp in hand.get_components_by_class(u.StaticMeshComponent):
  k=int(cmp.get_name().split('Link')[-1]);cmp.set_static_mesh(mesh('Phalanx'+str(k)))
 spot=loader('Spot'+side);lamp=loader('Lamp'+side);beam=loader('Beam'+side)
 spot.light_component.set_light_color(u.LinearColor(1,.95,.88,1));beam.static_mesh_component.set_material(0,u.load_asset(F+'/Materials/M_EX47E_SearchBeam'))
 yoke=spawned(side+' searchlight pan yoke',u.StaticMeshActor);yoke.root_component.set_mobility(u.ComponentMobility.MOVABLE);setmesh(yoke,'Gimbal');yoke.set_actor_enable_collision(False)
 yoke.set_actor_location_and_rotation(lamp.get_actor_location(),Rot(yaw=lamp.get_actor_rotation().yaw),False,False)
 source=next(t for t in bind(seq,lamp).get_tracks() if isinstance(t,u.MovieScene3DTransformTrack)).get_sections()[0].get_all_channels()
 yb=bind(seq,yoke);yt=next((t for t in yb.get_tracks() if isinstance(t,u.MovieScene3DTransformTrack)),None) or yb.add_track(u.MovieScene3DTransformTrack)
 for sec in yt.get_sections():yt.remove_section(sec)
 sec=yt.add_section();sec.set_range(0,1944);dest=sec.get_all_channels()
 for i,(sc,dc) in enumerate(zip(source,dest)):
  dc.set_default(0 if i in (3,4) else (sc.get_default() if sc.has_default() else 1 if i>=6 else 0))
  if i in [0,1,2,5]:
   for key in sc.get_keys():dc.add_key(key.get_time().frame_number,key.get_value(),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
 st=u.EX47ESearchlight()
 for k,v in dict(spot=spot,housing=lamp,yoke=yoke,fog_beam=beam).items():st.set_editor_property(k,v)
 lights.append(st)
systems.set_editor_property('searchlights',lights)
assert list(systems.get_readout_text())==['ONLINE','94%','37%','NOMINAL','63%']
by['Opening Dream | master sequence'].set_sequence(seq);save(seq)
# Four additional inspection cameras belong to their own sequence.
review=copy(seq,F+'/LS_EX47E_Inspection');track=ct(review)
for sec in list(track.get_sections()):track.remove_section(sec)
review.set_playback_start(816);review.set_playback_end(840)
origin=V(-5665,9300,-2902);target=origin+V(0,0,183)
for idx,(name,offset) in enumerate([('front',V(0,-416,192)),('three quarter',V(231,-362,209)),('side',V(344,-20,201)),('rear',V(8,310,201))]):
 cam=spawned('inspection '+name,u.CineCameraActor);pos=origin+offset
 cam.set_actor_location_and_rotation(pos,u.MathLibrary.find_look_at_rotation(pos,target),False,False)
 cc=cam.get_cine_camera_component();fb=cc.filmback;fb.sensor_width=36;fb.sensor_height=27;cc.filmback=fb
 cc.current_focal_length=(pos-target).length()*.064;cc.current_aperture=9.
 focus=cc.focus_settings;focus.manual_focus_distance=(pos-target).length();cc.focus_settings=focus
 bb=bind(review,cam);sec=track.add_section();sec.set_range(816+idx*6,822+idx*6);sec.set_camera_binding_id(review.get_binding_id(bb))
# Inspection lights only receive intensity in the separate inspection sequence.
for name,offset,energy in [('key',V(-215,-235,398),1250.),('rim',V(160,190,365),1500.),('fill',V(240,-85,215),630.)]:
 light=spawned('inspection '+name,u.RectLight);pos=origin+offset
 light.set_actor_location_and_rotation(pos,u.MathLibrary.find_look_at_rotation(pos,target),False,False)
 c=light.light_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_intensity_units(u.LightUnits.CANDELAS);c.set_intensity(0);c.set_attenuation_radius(740);c.set_volumetric_scattering_intensity(0)
 c.set_editor_property('source_width',110.);c.set_editor_property('source_height',90.)
 parent=bind(review,light);sub=next(iter(parent.get_child_possessables()),None)
 if not sub:sub=review.add_possessable(c);sub.set_parent(parent)
 lt=next((t for t in sub.get_tracks() if isinstance(t,u.MovieSceneFloatTrack)),None) or sub.add_track(u.MovieSceneFloatTrack)
 lt.set_property_name_and_path('Intensity','Intensity')
 for section in list(lt.get_sections()):lt.remove_section(section)
 sec=lt.add_section();sec.set_range(816,840);sec.get_all_channels()[0].set_default(energy)
save(review)
assert len(cuts)==19 and seq.get_playback_end()==1944
assert all(seq.locate_bound_objects(b,world) for b in seq.get_bindings())
assert L.save_current_level()
for n,lo,hi,w,h in [('Inspection',816,840,1280,960),('Bay',696,966,3840,1608)]:
 cfg=copy(u.load_asset(R+'/CinematicLighting/MRQ_Transit'),F+'/MRQ_'+n)
 o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting);o.use_custom_playback_range=True
 o.custom_start_frame=lo;o.custom_end_frame=hi;o.output_resolution=u.IntPoint(w,h);o.output_directory=u.DirectoryPath(str(out/n));save(cfg)
print('EX47 SUCCESS',len(thermal),len(tracks),len(cuts))
