"""Standalone edit. The longer on-set sequence and its soundtrack have separate bindings."""
from pathlib import Path
import sys,math
import unreal as u
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
from relief_standalone_edit import CUTS,FRAMES
from relief_cues import BLAST,TOTAL
E=u.EditorAssetLibrary;A=u.get_editor_subsystem(u.EditorActorSubsystem);L=u.get_editor_subsystem(u.LevelEditorSubsystem);T=u.AssetToolsHelpers.get_asset_tools()
B='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape';D=B+'/Relief/';folder=B+'/Edit/';V=u.Vector
assert L.load_level(B+'/L_Reflux_PumpExchange')
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
actors={o.get_actor_label():o for o in A.get_all_level_actors()}
def take(name):a=E.load_asset(D+name);assert a,name;return a
def cut(name,src=None):
 path=folder+name
 if E.does_asset_exist(path):return E.load_asset(path)
 return E.duplicate_asset(folder+src,path) if src else T.create_asset(name,folder[:-1],u.LevelSequence,u.LevelSequenceFactoryNew())
def key(ch,f,v):ch.add_key(u.FrameNumber(f),float(v),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
def clear(ch):
 for k in list(ch.get_keys()):ch.remove_key(k)
body=cut('LS_LockNine_Standalone_Performance','LS_Reflux_HoldLine_Performance')
bindings=list(body.get_bindings());root={str(b.get_display_name()):b for b in bindings if not b.get_parent().is_valid()}
for owner in [body]+bindings:
 for tr in list(owner.find_tracks_by_type(u.MovieSceneAudioTrack)):owner.remove_track(tr)
for label,actor in actors.items():
 if label.startswith(('Night shift 08 |','Night shift 09 |')) or label in ('Service exit | last runner','Service exit | shutter survivor'):
  child=label.startswith('Night shift 08 |') or label.endswith('last runner')
  actor.modify();comp=actor.skeletal_mesh_component;comp.modify();comp.set_skeletal_mesh_asset(take('SK_LockNine_'+('Wren' if child else 'Sera')))
  comp.set_forced_lod(1)
  for tr in root[label].find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack):
   for sec in tr.get_sections():
    p=sec.params;name=p.animation.get_name()
    replacements={'A_Refuge_Aftershock':'A_SoloSleeveContact','A_Threshold8':'A_SoloThreshold8','A_Threshold9':'A_SoloThreshold9','A_Resident_ShutterHands':'A_SoloFarewell'}
    if name in replacements:p.animation=take(replacements[name]);sec.params=p
opening=root['Night shift 07 | Sample4']
for tr in opening.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack):
 for sec in tr.get_sections():
  params=sec.params
  if params.animation and params.animation.get_name()=='A_VR_Resident7' and sec.get_start_frame()==0:
   params.animation=take('A_SoloOpeningListener');sec.params=params
for binding in root.values():
 for track in binding.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack):
  for sec in track.get_sections():
   params=sec.params
   if params.animation and params.animation.get_name()=='A_Rail_KeeperTerror':
    params.animation=take('A_SoloKeeperPassage');sec.params=params
def light(label,events):
 parent=root[label]
 tracks=[t for c in parent.get_child_possessables() for t in c.find_tracks_by_type(u.MovieSceneFloatTrack) if t.get_property_name()=='Intensity']
 assert len(tracks)==1,label
 ch=tracks[0].get_sections()[0].get_all_channels()[0];clear(ch)
 for f,v in events:key(ch,f,v)
# The fleeing woman is gone when her tin stops. Something passing between
# the work lamp and the tin briefly takes its warm reflection with it.
light('Market | enamel across the drain',[(0,0),(98,0),(107,41),(116,67),
      (128,73),(131,64),(134,12),(136,7),(139,56),(142,39),(150,0)])
for label,power in [('silver',.18),('fever',.06)]:
 light('Inspection bay | '+label,[(0,0),(1122,0),(1140,power*.40),(1159,power),(1177,power*.72),(1317,power*.64),(1337,power*.28),(1356,0)])
for label,power in [('return',970),('under the jaw',560),('rail',430)]:
 light('Unit One | '+label,[(0,0),(479,0),(497,power*.56),(515,power),(535,power*.65),(564,power*.66),(697,power*.48),(818,power*.40),(BLAST,0)])
cams=body.find_tracks_by_type(u.MovieSceneCameraCutTrack)[0]
def shot(lo,hi,label,lens,aim,aperture=5.6,focus=None,grade=None,look_from=None):
 name='Lock Nine standalone | '+label
 actor=actors.get(name)
 if actor is None:
  actor=A.spawn_actor_from_class(u.CineCameraActor,V(0,0,0));actor.set_actor_label(name);actor.set_folder_path('Lock Nine/Standalone');actor.tags=['LockNineStandalone']
 b=root.get(name) or body.add_possessable(actor)
 tr=(b.find_tracks_by_type(u.MovieScene3DTransformTrack) or [None])[0] or b.add_track(u.MovieScene3DTransformTrack)
 sec=(tr.get_sections() or [None])[0] or tr.add_section();sec.set_range(lo,hi);chs=sec.get_all_channels()
 for ch in chs:clear(ch)
 focus_keys=[]
 for f in range(lo,hi):
  t=(f-lo)/max(1.,hi-1-lo);e=t*t*(3-2*t);pt,at=aim(f,e);r=u.MathLibrary.find_look_at_rotation(V(*pt),V(*at))
  if focus:
   # Focus is the distance along the optical axis; the two hands sit off centre.
   axis=[(v-u0)/math.dist(pt,at) for u0,v in zip(pt,at)]
   focus_keys.append(sum((v-u0)*d for v,u0,d in zip(focus(f,e),pt,axis)))
  if f==lo:
   actor.set_actor_location_and_rotation(V(*pt),r,False,False);dist=math.dist(pt,at)
  for ch,v in zip(chs,[*pt,0,r.pitch,r.yaw,1,1,1]):key(ch,f,v)
 cc=actor.get_cine_camera_component();fb=cc.filmback;fb.sensor_width=36;fb.sensor_height=20.25;cc.filmback=fb;cc.current_focal_length=lens;cc.current_aperture=aperture
 reference=look_from or {40:'The east wall is moving',55:'The east wall is moving',86:'The east wall is moving',53:'The east wall is moving',82:'The east wall is moving',351:'Rotary light on the faceplate',397:'Rotary light on the faceplate',64:'The east wall is moving',902:'Refuge | the pressure reaches the shutter',0:'Exchange 09 | the sound above her',656:'Refuge | the empty hand',940:'Refuge | the pressure reaches the shutter',140:'The keeper takes her elbow',714:'Unit Two | the pack closes on the marked cab',485:'Unit One | the trapped charge',517:'Unit One | the trapped charge',1140:'Service exit | a small hesitation',1166:'Service exit | a small hesitation',1258:'Service exit | the offered hand',1452:'Service exit | a small hesitation'}[lo]
 look=actors[reference].get_cine_camera_component().post_process_settings
 if grade:
  ev,blur,highlights=grade
  look.set_editor_property('override_auto_exposure_bias',True);look.auto_exposure_bias=ev;look.set_editor_property('override_motion_blur_amount',True);look.motion_blur_amount=blur
  look.set_editor_property('override_color_gain_highlights',True)
  look.set_editor_property('color_gain_highlights',u.Vector4(*highlights,1.))

 cc.post_process_settings=look;cc.post_process_blend_weight=1.
 fs=cc.focus_settings;fs.focus_method=u.CameraFocusMethod.MANUAL;fs.manual_focus_distance=focus_keys[0] if focus_keys else dist;fs.smooth_focus_changes=False;cc.focus_settings=fs
 if focus_keys:
  cb=next(iter(b.get_child_possessables()),None) or body.add_possessable(cc);cb.set_parent(b)
  prop='FocusSettings.ManualFocusDistance'
  ft=next((t for t in cb.find_tracks_by_type(u.MovieSceneFloatTrack) if str(t.get_property_path())==prop),None) or cb.add_track(u.MovieSceneFloatTrack)
  ft.set_property_name_and_path('ManualFocusDistance',prop)
  fs=next(iter(ft.get_sections()),None) or ft.add_section();fs.set_range(lo,hi)
  ch=fs.get_all_channels()[0];clear(ch)
  for f,d in enumerate(focus_keys,lo):key(ch,f,d)
 orig=next((s for s in cams.get_sections() if s.get_start_frame()==lo),None)
 if not orig:orig=cams.add_section()
 orig.set_range(lo,hi);orig.set_camera_binding_id(body.get_binding_id(b))
# Let the first flinch and the listening eyeline read in the same shot.
from relief_cues import citizen,ramp
def listening(f,e):
 x,y,z=citizen(7,f/24)
 return (798-8*e,-471-7*e,149+3*e),(x-3,y+5,126+5*e)
shot(0,40,'under the return duct',39,listening,3.2,
     lambda f,e:(citizen(7,f/24)[0],citizen(7,f/24)[1]+7,145),(-.5,.33,(.88,.88,.83)))
# The shutter stays readable while the elbow gives way.
shot(656,700,'letting her reach fall',42,
     lambda f,e:((-210+6*e,2820+9*e,130-2*e),(-49,2852,117-10*e)),3.8,
     lambda f,e:(-54-2*e,2842+10*e,124-26*e),(-.30,.36,(.92,.84,.76)))
def remembering(f,e):
 down=ramp(f,956,1016)
 return (-111+7*e,2801,147-16*down),(-47-5*down,2865,137-18*down)
def cuff_focus(f,e):
 settle=ramp(f,962,1006)
 return (-45-13*settle,2858-12*settle,144-26*settle)
for cut_section in cams.get_sections():
 if cut_section.get_start_frame()==948:cut_section.set_start_frame(940)
shot(940,1080,'remembering his sleeve',29,remembering,3.5,cuff_focus,(-1.16,.32,(.82,.77,.73)))
# Stay at the passerby's eye level as the keeper clears her path.
shot(140,180,'watching her clear the line',38,lambda f,e:((1+8*e,838-5*e,151+e),(105+2*e,976+8*e,137+2*e)))
# A matched look, the actual animal behind the wired glass, and Wren's response.
shot(1140,1166,'behind the inspection grille',69,lambda f,e:((-31-4*e,3781+5*e,153.5+e),(-12-2*e,3878,150.4-2.1*e)),5.,
     lambda f,e:(-12,3875,153),(-3.35,.32,(.70,.77,.82)))
# Her face turns toward negative X to follow the animal. Frame from that side
# of the grille so the audience sees her eyes and the recoil in her shoulders.
behind=next(s for s in cams.get_sections() if s.get_start_frame() in (1180,1192))
behind.set_range(1192,1258)
# Hold Wren's near eye in focus. The approaching adult passes softly behind her.
shot(1166,1192,'Wren sees it',46,lambda f,e:((26+4.3*e,3808-1.5*e,129.4+.7*e),(94.4,3775.5,121.4+e*.65)),3.3,
     lambda f,e:(94.4,3775.5,123.2+.34*e))
# A three-quarter view keeps both forearms and the child's response in the offered-hand shot.
from relief_exit_blocking import position
def offered(f,e):
 y=position(8,(f-1080)/24)[1];return (183+3*e,y+113+2*e,110-2*e),(126,y+16,99-4*e)
def grip_focus(f,e):
 y=position(8,(f-1080)/24)[1]
 follow=ramp(f,1259,1274)
 return (116+11*follow,y+7+14*follow,107-19*follow)
shot(1258,1308,'taking her hand',44,offered,3.2,grip_focus,(-1.22,.27,(.84,.79,.76)))
from relief_standalone_hunt import install as stage_floor
from relief_refuge_grooms import bind as comb
gc={(p,b):E.load_asset((D+'GC_Breach_' if b else B+'/Set/GC_Pack_')+p) for p in ('Hide','Marrow','Alloy','Eyes','Feelers') for b in (False,True)}
assert all(gc.values())
stage_floor(root,body,clear,key,gc)
wide=next(s for s in cams.get_sections() if s.get_start_frame()==700)
wide.set_range(700,714)
resume=next((s for s in cams.get_sections() if s.get_start_frame()==750),None) or cams.add_section()
resume.set_range(750,763);resume.set_camera_binding_id(wide.get_camera_binding_id())
def feeding(f,e):
 return (357-5*e,1556+2*e,113-4*e),(238-4*e,1467+4*e,30+e)
shot(714,750,'at the fallen keeper',34,feeding,2.9,
     lambda f,e:(228,1483,40),(-.38,.42,(.87,.83,.80)))
def aftershock(f,e):
 t=(f-902)/24.
 shake=math.exp(-1.7*t)*(math.sin(25*t)+.36*math.sin(39*t))
 kick=2.6*shake
 return ((-222+6*e+kick,2848+2*e,151+1.6*kick),(-62+e-kick,3306,229-6*e+2.6*kick))
shot(902,940,'pressure through the refuge',24,aftershock,5.,
     lambda f,e:(-73,3175,230),(-.12,.38,(.94,.90,.84)))
name='Lock Nine standalone | reflected work lamp'
lamp=actors.get(name) or A.spawn_actor_from_class(u.SpotLight,V(420,1308,138))
lamp.set_actor_label(name);lamp.set_folder_path('Lock Nine/Standalone');lamp.set_actor_rotation(u.MathLibrary.find_look_at_rotation(lamp.get_actor_location(),V(241,1451,39)),False)
lc=lamp.light_component;lc.set_mobility(u.ComponentMobility.MOVABLE);lc.set_light_color(u.LinearColor(.62,.72,.81));lc.set_intensity(0);lc.set_attenuation_radius(346);lc.set_outer_cone_angle(42);lc.set_inner_cone_angle(20);lc.set_lighting_channels(True,True,False)
lb=root.get(name) or body.add_possessable(lamp);cb=next(iter(lb.get_child_possessables()),None) or body.add_possessable(lc);cb.set_parent(lb)
tr=next(iter(cb.find_tracks_by_type(u.MovieSceneFloatTrack)),None) or cb.add_track(u.MovieSceneFloatTrack);tr.set_property_name_and_path('Intensity','Intensity')
sec=next(iter(tr.get_sections()),None) or tr.add_section();sec.set_range(0,1488);ch=sec.get_all_channels()[0];clear(ch)
for f,v in [(0,0),(697,0),(700,82),(714,170),(735,155),(751,96),(766,0)]:key(ch,f,v)
# Short soft sources at the practicals' height rake across the fingers.
def bounced_light(label,loc,aim,color,size,events):
 name='Lock Nine standalone | '+label
 actor=actors.get(name) or A.spawn_actor_from_class(u.RectLight,V(*loc))
 actor.set_actor_label(name);actor.set_folder_path('Lock Nine/Standalone')
 actor.set_actor_location_and_rotation(V(*loc),u.MathLibrary.find_look_at_rotation(V(*loc),V(*aim)),False,False)
 c=actor.light_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_light_color(u.LinearColor(*color,1.))
 c.set_editor_property('intensity_units',u.LightUnits.LUMENS);c.set_intensity(0.)
 c.set_source_width(size[0]);c.set_source_height(size[1]);c.set_attenuation_radius(220.);c.set_volumetric_scattering_intensity(.05)
 c.set_lighting_channels(True,True,False)
 b=root.get(name) or body.add_possessable(actor)
 cb=next(iter(b.get_child_possessables()),None) or body.add_possessable(c);cb.set_parent(b)
 tr=next(iter(cb.find_tracks_by_type(u.MovieSceneFloatTrack)),None) or cb.add_track(u.MovieSceneFloatTrack)
 tr.set_property_name_and_path('Intensity','Intensity')
 sec=next(iter(tr.get_sections()),None) or tr.add_section();sec.set_range(0,1488)
 ch=sec.get_all_channels()[0];clear(ch)
 for f,val in events:key(ch,f,val)
bounced_light('amber from the breaker', (633,-663,149),(712,-687,119),(.95,.57,.32),(46,32),[(0,92),(37,92),(41,0)])
bounced_light('return from shutter jamb',(-108,2907,156),(-50,2850,117),(.9,.47,.25),(62,29),[(0,0),(622,0),(624,83),(698,83),(700,0),(938,0),(945,67),(1077,67),(1080,0)])
bounced_light('rail light across their fingers',(68,3830,129),(128,3789,89),(1.,.61,.38),(48,24),[(0,0),(1253,0),(1258,48),(1308,48),(1316,0)])
bounced_light('soft return at the inspection window',(48,3792,153),(94,3777,122),(.69,.74,.78),(40,31),
              [(0,0),(1163,0),(1166,38),(1190,42),(1195,0)])
bounced_light('porcelain in the service light',(-25,3843,170),(-16,3884,155),(.70,.79,.85),(23,34),
              [(0,0),(1136,0),(1140,0),(1165,0),(1172,0),(1310,0)])
comb(body,world,actors,A)
from relief_pilot_glass import stage as stage_pilot_glass
stage_pilot_glass(body,world,A,actors)
# Keep the sensor and pilot motion. Replace the four original red FX layers only in the cockpit.
for i,(side,lo) in enumerate((('near',809),('far',813))):
 for label,asset,registered in ((side+' shoulder splash','CabFlecks',False),(side+' impact vapor','WetHarness'+str(i),True)):
  label='Unit Two | '+label
  a=take('GC_LockNine_'+asset)
  ob=actors[label];bc=ob.get_geometry_cache_component();bc.set_geometry_cache(a);bc.set_material(0,a.materials[0])
  if registered:
   ob.set_actor_relative_location(V(),False,False);ob.set_actor_relative_rotation(u.Rotator(),False,False)
   ob.set_actor_relative_scale3d(V(1,1,1))
  tr=root[label].find_tracks_by_type(u.MovieSceneGeometryCacheTrack)[0]
  sec=tr.get_sections()[0];sec.set_range(lo,lo+23);params=sec.params;params.geometry_cache_asset=a;sec.params=params
from relief_standalone_joint_fit import install as fit_joint_motion
fit_joint_motion(body,D)
from relief_standalone_pressure import stage as stage_pressure
stage_pressure(body,root,actors,A,key,clear,D)
from relief_pale_stage import install as stage_pale_crawlers
stage_pale_crawlers(body,world,actors,root,A,cams,shot,bounced_light,key,clear)
from relief_counterattack import install as stage_counterattack
first_landing=stage_counterattack(body,actors,root,A,cams,key,clear,shot,bounced_light)
from relief_recharge import install as stage_recharge
first_landing(stage_recharge(body,actors,root,shot,key,clear,light,bounced_light))
from relief_gate_traffic import install as through_gate
through_gate(body,actors,root,key,clear)
from relief_blast_stage import install as run_from_blast
run_from_blast(body,actors,root,key,clear)
from relief_afterimage_stage import pressure,crossing
pressure(body,root,actors,key,clear,take)
from relief_shelter_pairs import stage as pair_survivors
pair_survivors(body,root,key,take)
bounced_light('landing service light',(-38,3528,202),(-57,3451,133),(.83,.56,.39),(76,51),
              [(0,0),(897,0),(901,125),(909,18),(917,82),(936,106),(1487,106)])
bounced_light('light from second doorway',(152,3545,205),(144,3467,137),(.59,.70,.76),(67,43),
              [(0,0),(897,0),(904,108),(913,33),(932,93),(1487,93)])
from relief_refuge_power import install as switch_shelter_power
switch_shelter_power(body,world,A.get_all_level_actors())
assert E.save_loaded_asset(body,False)
# Keep the original ensemble camera for the lost civilian and the return wide.
primary=body
body=cut('LS_LockNine_ExchangeInserts','LS_Reflux_HoldLine_Performance')
bindings=list(body.get_bindings())
root={str(b.get_display_name()):b for b in bindings if not b.get_parent().is_valid()}
for owner in [body]+bindings:
 for tr in list(owner.find_tracks_by_type(u.MovieSceneAudioTrack)):owner.remove_track(tr)
cams=body.find_tracks_by_type(u.MovieSceneCameraCutTrack)[0]
for s in list(cams.get_sections()):
 if s.get_start_frame() not in (351,517):cams.remove_section(s)
# Keep added effects and the off-set doubles out of the original source angles.
for actor in A.get_all_level_actors():
 label=actor.get_actor_label()
 if not label.startswith('Lock Nine standalone |') or isinstance(actor,(u.CineCameraActor,u.Light)):continue
 b=root.get(label) or body.add_possessable(actor)
 tr=next(iter(b.find_tracks_by_type(u.MovieSceneVisibilityTrack)),None) or b.add_track(u.MovieSceneVisibilityTrack)
 s=next(iter(tr.get_sections()),None) or tr.add_section();s.set_range(0,TOTAL)
 ch=s.get_all_channels()[0];clear(ch)
 keep=label.startswith(('Lock Nine standalone | unit 1 |','Lock Nine standalone | unit 2 |'))
 ch.set_default(keep);ch.add_key(u.FrameNumber(0),keep)
 if keep and label.endswith(('salvage wrist','salvage forearm')):
  from relief_grapple_motion import rig
  unit=int(label.split('unit ')[1][0])
  el,wr,_,p,y,h,_=rig(unit,0)
  row=(*el,p,0.,y,1.,1.,1.) if label.endswith('forearm') else (*wr,h,0.,y,1.,1.,1.)
  tr=next(iter(b.find_tracks_by_type(u.MovieScene3DTransformTrack)),None) or b.add_track(u.MovieScene3DTransformTrack)
  sec=next(iter(tr.get_sections()),None) or tr.add_section();sec.set_range(0,TOTAL)
  for ch,v in zip(sec.get_all_channels(),row):clear(ch);ch.set_default(v);key(ch,0,v)
for label in ('EX-47E 1 | lowered rotary forearm','EX47 | port rotary bearing','EX-47E 2 | lowered plasma forearm'):
 for tr in root[label].find_tracks_by_type(u.MovieSceneVisibilityTrack):
  for sec in tr.get_sections():
   ch=sec.get_all_channels()[0];clear(ch);ch.set_default(False);ch.add_key(u.FrameNumber(0),False)
# Carry each physical rider through the original ensemble angle and the cut
# into the shoulder close-up. Both sections sample the same animated geometry.
for label,b in list(root.items()):
 if label.startswith(('Unit One | purchase on the canopy','Unit One | advancing windshield stress')):
  ch=b.find_tracks_by_type(u.MovieSceneVisibilityTrack)[0].get_sections()[0].get_all_channels()[0]
  clear(ch);ch.set_default(False);ch.add_key(u.FrameNumber(0),False)
for j in (0,1):
 name='Lock Nine standalone | Unit One hull climber '+str(j)
 b=root.get(name) or next(x for x in body.get_bindings() if str(x.get_display_name())==name)
 track=next(iter(b.find_tracks_by_type(u.MovieScene3DTransformTrack)),None) or b.add_track(u.MovieScene3DTransformTrack)
 sec=next(iter(track.get_sections()),None) or track.add_section();sec.set_range(0,TOTAL)
 for ch,value in zip(sec.get_all_channels(),(0,0,0,0,0,0,1,1,1)):
  clear(ch);ch.set_default(value)
 for suffix in ('','Hide','Marrow','Alloy','Eyes','Feelers'):
  tag='Lock Nine standalone | Unit One hull '+str(j)+' | '+suffix if suffix else name
  b=root.get(tag) or next(x for x in body.get_bindings() if str(x.get_display_name())==tag)
  ch=b.find_tracks_by_type(u.MovieSceneVisibilityTrack)[0].get_sections()[0].get_all_channels()[0]
  clear(ch);ch.set_default(False)
  for frame,shown in ((0,False),(517,True),(562,False)):ch.add_key(u.FrameNumber(frame),shown)
  if not suffix:continue
  track=next(iter(b.find_tracks_by_type(u.MovieSceneGeometryCacheTrack)),None) or b.add_track(u.MovieSceneGeometryCacheTrack)
  for sec in list(track.get_sections()):track.remove_section(sec)
  sec=track.add_section();sec.set_range(517,562);p=sec.params
  p.geometry_cache_asset=take('GC_LockNine_CastOff'+str(j)+suffix)
  p.play_rate=10./45.;sec.params=p
# The original loose double drops from a keeper already lost in this edit.
for label in ('Rail 00 | carbine skids across the drain','Lock keeper 00 | service carbine'):
 b=root[label]
 tr=next(iter(b.find_tracks_by_type(u.MovieSceneVisibilityTrack)),None) or b.add_track(u.MovieSceneVisibilityTrack)
 sec=next(iter(tr.get_sections()),None) or tr.add_section();sec.set_range(0,TOTAL)
 ch=sec.get_all_channels()[0]
 if not ch.get_keys():ch.set_default(True);ch.add_key(u.FrameNumber(0),True)
 ch.add_key(u.FrameNumber(517),False)
from relief_blocking import raw as hunter_pose
runner=root['Night shift 14 | Sample3']
vis=runner.find_tracks_by_type(u.MovieSceneVisibilityTrack)[0].get_sections()[0].get_all_channels()[0]
for k in list(vis.get_keys()):
 if 405<=k.get_time().frame_number.value<=423:vis.remove_key(k)
vis.add_key(u.FrameNumber(423),False)
def root_channels(b):
 return b.find_tracks_by_type(u.MovieScene3DTransformTrack)[0].get_sections()[0].get_all_channels()
def drag(f):
 return .34*ramp(f,390,402)+.66*ramp(f,402,422)
ch=root_channels(runner)
for f in range(377,423):
 x,y,z=citizen(14,f/24)
 key(ch[0],f,x-21*drag(f));key(ch[1],f,y-104*drag(f))
# The two hunters turn inward and draw her across the aisle together.
# Their opposite approach angles leave a clear channel to see the trailing boots.
for i,offset in ((8,(55.,-24.)),(11,(36.,-40.))):
 ch=root_channels(root['Mill horde | '+str(i)])
 for f in range(377,423):
  row=hunter_pose(i,f)
  weight=ramp(f,377,394)
  for axis,distance,pull in zip((0,1),offset,(21,104)):
   key(ch[axis],f,row[axis]+distance*weight-pull*drag(f))
crossing(body,root,actors,A,key,clear,take)
stage_floor(root,body,clear,key,gc)
run_from_blast(body,actors,root,key,clear)
pressure(body,root,actors,key,clear,take)
def below_the_pack(f,e):
 d=drag(f)
 return (365.-13*e,482.-29*e,30.+3*e),(312.+11*ramp(f,377,391)-12*d,309.-48*d,27.+4*e)
shot(377,423,'below the pack',34,below_the_pack,4.2,
     lambda f,e:(324.-15*drag(f),327.-102*drag(f),18.+8*e),(-.50,.38,(.83,.87,.92)),
     'The second crossing | swallowed in the dark')
bounced_light('reflected gutter light',(397,386,80),(303,272,24),(.49,.65,.75),(48,17),
              [(0,0),(376,0),(377,83),(391,104),(403,104),(416,58),(422,43),(423,0)])
def market(f,e):
 return ((490-78*e,715+150*e,351+14*e),(-59-32*e,-330+175*e,108+4*e))
# A hooded work lamp rides just ahead of the open saddle; a weaker return
# skims the hair. Their light remains with the pilot as he crosses the unlit bays.
for suffix,offset,aim,color,power in (
 ('key',(73,93,155),(0,-11,113),(.99,.70,.46),88),
 ('edge',(-63,-48,150),(0,-9,112),(.45,.60,.79),92)):
 name='Runner work lamp | '+suffix
 ob=actors.get(name) or A.spawn_actor_from_class(u.SpotLight,V())
 ob.set_actor_label(name);ob.set_folder_path('Lock Nine/Standalone')
 c=ob.light_component;c.set_mobility(u.ComponentMobility.MOVABLE)
 snap=u.AttachmentRule.SNAP_TO_TARGET;ob.attach_to_actor(actors['Spyder | clear the occupied crossing'],'',snap,snap,snap,False)
 ob.set_actor_relative_location(V(*offset),False,False);ob.set_actor_relative_rotation(u.MathLibrary.find_look_at_rotation(V(*offset),V(*aim)),False,False)
 c.set_light_color(u.LinearColor(*color));c.set_intensity(0.);c.set_attenuation_radius(220.);c.set_inner_cone_angle(23);c.set_outer_cone_angle(39)
 c.set_lighting_channels(True,True,False);c.set_volumetric_scattering_intensity(.035)
 binding=root.get(name) or body.add_possessable(ob)
 child=next(iter(binding.get_child_possessables()),None) or body.add_possessable(c);child.set_parent(binding)
 tr=next(iter(child.find_tracks_by_type(u.MovieSceneFloatTrack)),None) or child.add_track(u.MovieSceneFloatTrack)
 tr.set_property_name_and_path('Intensity','Intensity')
 sec=next(iter(tr.get_sections()),None) or tr.add_section();sec.set_range(0,TOTAL);ch=sec.get_all_channels()[0];clear(ch)
 for frame,v in ((0,0),(30,0),(32,power),(81,power),(90,power*.55),(102,0)):key(ch,frame,v)
shot(32,102,'Spyder crosses behind the crowd',28,market,6.3,lambda f,e:market(f,e)[1],look_from='The market empties')
def line(f,e):
 return ((-229+50*e,599+18*e,116+6*e),(-83+81*e,1021,137))
shot(179,213,'the line answers across the exchange',27,line,6.3,lambda f,e:line(f,e)[1],(-.22,.23,(.90,.85,.79)),'The line lets the residents through')
assert E.save_loaded_asset(body,False)
insert=body
# A separate opening sequence lets the entire crowd start in motion while
# preserving the original actors' later falls, the rail encounter and the shelter.
body=cut('LS_LockNine_MarketFlight','LS_LockNine_ExchangeInserts')
root={str(b.get_display_name()):b for b in body.get_bindings() if not b.get_parent().is_valid()}
cams=body.find_tracks_by_type(u.MovieSceneCameraCutTrack)[0]
for s in list(cams.get_sections()):cams.remove_section(s)
shot(0,40,'under the return duct',39,listening,3.2,
     lambda f,e:(citizen(7,f/24)[0],citizen(7,f/24)[1]+7,145),(-.75,.32,(.86,.89,.92)))
shot(40,110,'the runners reach the switchboard',28,market,6.3,lambda f,e:market(f,e)[1],(-.43,.33,(.87,.91,.97)),look_from='The market empties')
from relief_market_stage import install as market_flight
market_flight(body,root,actors,take,key,clear)
bounced_light('amber from the breaker',(633,-663,149),(712,-687,119),(.95,.57,.32),(46,32),
              [(0,69),(11,68),(14,33),(18,46),(26,62),(36,58),(42,0)])
assert E.save_loaded_asset(body,False)
market_sequence=body;body=primary
master=cut('LS_LockNine_Standalone')
for tr in list(master.get_tracks()):master.remove_track(tr)
master.set_display_rate(u.FrameRate(24,1));master.set_playback_start(0);master.set_playback_end(FRAMES);master.set_work_range_end(FRAMES/24)
tr=master.add_track(u.MovieSceneCinematicShotTrack);pos=0
for kind,lo,hi,label in CUTS:
 s=tr.add_section();s.set_sequence({"body":body,"insert":insert,"market":market_sequence}[kind]);s.set_range(pos,pos+hi-lo);p=s.parameters;p.start_frame_offset=u.FrameNumber(1000*lo);s.parameters=p;s.set_shot_display_name(label);pos+=hi-lo
assert pos==FRAMES
job=u.AssetImportTask();job.filename=str(here.parent/'Source/Relief/LockNine_Standalone.wav');job.destination_path=D[:-1];job.destination_name='SW_LockNine_Standalone';job.save=job.automated=job.replace_existing=True;T.import_asset_tasks([job]);wav=take('SW_LockNine_Standalone')
assert abs(wav.duration-FRAMES/24)<.01;wav.set_sound_asset_compression_type(u.SoundAssetCompressionType.PCM);wav.set_editor_property('loading_behavior',u.SoundWaveLoadingBehavior.FORCE_INLINE);assert E.save_loaded_asset(wav,False)
tr=master.add_track(u.MovieSceneAudioTrack);tr.set_display_name('Standalone mix');s=tr.add_section();s.set_sound(wav);s.set_range(0,FRAMES)
# Rebuilding the core edit keeps its optional finishing layers.
from relief_visual_refinements import FOLDER, PASSES, attach as attach_visual_refinements
if all(E.does_asset_exist(FOLDER+'/LS_'+short) for short, label in PASSES):
 from relief_vessels import mesh_performances
 mesh_performances(master)
 from relief_contact_edit import install as install_contact
 install_contact(master)
assert E.save_loaded_asset(master,False);player=actors['Play | Lock Nine'];player.modify();player.set_sequence(master)
cfgpath=folder+'MRQ_LockNine_Standalone1080'
cfg=E.load_asset(cfgpath) if E.does_asset_exist(cfgpath) else E.duplicate_asset(folder+'MRQ_LockNine1080',cfgpath)
out=cfg.find_or_add_setting_by_class(u.MoviePipelineOutputSetting)
out.output_directory=u.DirectoryPath('/mnt/MECHA/AetherMecha/Renders/RefluxCity/TheRuby/SensualPrime/LockNineStandaloneFrames')
out.use_custom_playback_range=False
camera=cfg.find_or_add_setting_by_class(u.MoviePipelineCameraSetting);camera.shutter_timing=u.MoviePipelineShutterTiming.FRAME_OPEN
assert E.save_loaded_asset(cfg,False)
assert L.save_current_level()
print('EX47 SUCCESS')

