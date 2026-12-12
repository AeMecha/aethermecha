"""Stage and bind the service landing and its practical effects in both opening-dream sequences."""
import gzip,json
from pathlib import Path
import unreal as u
from departure_stage import A,E,B,levels,V,N,F,cut_camera,key
from photography import shots,lens
from walker_cues import CUES
W=B+'/District/LanternBay/SM_Lantern_';origin=V(-5480,9300,-2902)
def apply():
 assert levels.load_level(B+'/L_OpeningDream')
 actors={x.get_actor_label():x for x in A.get_all_level_actors()}
 def spawn(name,cls,folder='Lantern tenements / Service loader'):
  if name not in actors:
   a=A.spawn_actor_from_class(cls,origin);a.set_actor_label(name);a.tags=['OpeningDream'];actors[name]=a
  a=actors[name];a.set_folder_path(folder);return a
 def mesh(label,unit):
  a=spawn(label,u.StaticMeshActor);c=a.static_mesh_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_static_mesh(E.load_asset(W+unit));a.set_actor_enable_collision(False)
  return a
 def meshname(label):
  if label.startswith('Hose'):return 'PressureHose'
  if label.startswith('Ram'):return 'Piston'
  if label.startswith(('Foot','Hand')):return label
  return label.removesuffix('Port').removesuffix('Starboard')
 def light(label,cls,at,aim,cd,color,radius,width):
  a=spawn(label,cls);p=origin+V(*at);a.set_actor_location_and_rotation(p,u.MathLibrary.find_look_at_rotation(p,origin+V(*aim)),False,False)
  c=a.light_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_light_color(u.LinearColor(*color,1));c.set_intensity_units(u.LightUnits.CANDELAS);c.set_intensity(cd);c.set_attenuation_radius(radius)
  c.set_volumetric_scattering_intensity(.13);c.set_cast_shadows(True)
  if cls==u.RectLight:c.set_editor_property('source_width',width);c.set_editor_property('source_height',width*.55)
  if label.startswith('Lantern loader | Spot'):c.set_volumetric_scattering_intensity(1.8)
  if cls==u.SpotLight:c.set_inner_cone_angle(12.);c.set_outer_cone_angle(24.);c.set_editor_property('source_radius',4.2)
  return a
 mesh('Lantern bay | eroded lintels','BayRock').set_actor_location(origin,False,False)
 mesh('Lantern bay | maintenance landing','ServiceLanding').set_actor_location(origin,False,False)
 actors['Relay | jade blade on the west tower'].set_actor_location(V(-5350,8695,-3665),False,False)
 actors['Relay glass on west wall'].set_actor_location(V(-5290,8595,-4265),False,False)
 mesh('Lantern bay | runoff sump','Sump').set_actor_location(origin,False,False)
 rig={};driver=spawn('Lantern loader | Pilot',u.SkeletalMeshActor);rig['Pilot']=driver
 miner=E.load_asset('/Game/AetherMecha/Characters/TheRuby/AnimeCast/Miners/SK_Ruby_Miner_Tomas');comp=driver.skeletal_mesh_component
 comp.set_skeletal_mesh_asset(miner);comp.set_forced_lod(1);comp.set_mobility(u.ComponentMobility.MOVABLE);comp.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE)
 controls=E.load_asset(B+'/Performance/A_LanternSeatedControls');idle=E.load_asset(B+'/Performance/A_PlatformWait_Operator');comp.set_animation(idle);comp.set_editor_property('visibility_based_anim_tick_option',u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES);comp.set_editor_property('enable_update_rate_optimizations',False);driver.set_actor_enable_collision(False)
 helmet=spawn('Lantern loader | operator visor',u.StaticMeshActor);hc=helmet.static_mesh_component;hc.set_mobility(u.ComponentMobility.MOVABLE);hc.set_static_mesh(E.load_asset(B+'/District/SM_Fleet_PilotHelmet'));helmet.set_actor_enable_collision(False)
 ref=actors['Kiln Gate local | sealed visor helmet'].root_component;snap=u.AttachmentRule.SNAP_TO_TARGET
 helmet.attach_to_component(comp,'Bip01-Head',snap,snap,snap,False)
 hc.set_relative_location(ref.relative_location,False,False);hc.set_relative_rotation(ref.relative_rotation,False,False);hc.set_relative_scale3d(ref.relative_scale3d)
 light('Lantern bay | gallery sidelight',u.RectLight,(135,-275,465),(0,0,161),40,(.90,.68,.47),820,144)
 light('Lantern bay | reflected station light',u.RectLight,(-169,-253,308),(0,0,170),29,(.37,.55,.78),708,175)
 light('Lantern bay | pipe inspection light',u.RectLight,(-132,229,371),(30,0,179),85,(.90,.47,.23),650,97)
 light('Lantern bay | gallery return practical',u.RectLight,(-477,90,370),(-580,2,204),52,(.85,.53,.31),457,115)
 light('Lantern bay | switchboard return practical',u.RectLight,(488,190,363),(595,297,190),45,(.72,.54,.40),436,102)
 light('Lantern bay | mineral graze',u.SpotLight,(287,260,277),(61,726,970),425,(1,.61,.33),2050,40)
 for name,intensity in [('Lantern tenements | gallery spill',476.),('Column archive | stair lighting',725.),('Lift cloister | maintenance wash',940.)]:
  c=actors[name].light_component;c.set_intensity(intensity);c.set_editor_property('source_width',62.);c.set_editor_property('source_height',22.)
 fog=spawn('Lantern bay | drifting shaft air',u.LocalFogVolume);fog.set_actor_location(origin+V(-98,-151,84),False,False);fog.set_actor_scale3d(V(1.23,1.23,1.23))
 fc=fog.get_component_by_class(u.LocalFogVolumeComponent)
 for k,v in dict(radial_fog_extinction=.195,height_fog_extinction=.24,height_fog_falloff=24.,height_fog_offset=-.09,fog_phase_g=.27,fog_albedo=u.LinearColor(.52,.59,.63,1),fog_emissive=u.LinearColor(.0006,.0018,.0025,1)).items():fc.set_editor_property(k,v)
 mist=spawn('Lantern bay | cross-draft over the lane',u.StaticMeshActor);mc=mist.static_mesh_component
 mc.set_mobility(u.ComponentMobility.MOVABLE);mc.set_static_mesh(E.load_asset('/Engine/BasicShapes/Cube'))
 mc.set_material(0,E.load_asset(B+'/Materials/M_BayMist'));mc.set_cast_shadow(False);mc.set_editor_property('translucency_sort_priority',1)
 mist.set_actor_enable_collision(False);mist.set_actor_location(origin+V(0,-180,180),False,False);mist.set_actor_scale3d(V(13,12,5.6))
 with gzip.open(Path(__file__).resolve().parents[1]/'Source/Walker/Loader_motion.json.gz','rt') as stream:motion=json.load(stream)
 for name,xf in next(iter(motion.values())).items():
  if name.startswith('Spot'):rig[name]=light('Lantern loader | '+name,u.SpotLight,(0,0,0),(0,-100,50),0,(1.,.55,.22),1770,36)
  elif name=='CabLight':rig[name]=light('Lantern loader | '+name,u.PointLight,(0,0,0),(0,1,0),0,(1.,.35,.078),146,20)
  elif name!='Pilot':
   actor=mesh('Lantern loader | '+name,meshname(name));rig[name]=actor
   if name=='Stairs':
    actor.static_mesh_component.set_collision_profile_name('BlockAll');actor.set_actor_enable_collision(True)
   if name.startswith(('Beam','Telemetry')):actor.static_mesh_component.set_cast_shadow(False);actor.static_mesh_component.set_editor_property('translucency_sort_priority',4)
  a=rig[name];a.set_actor_location_and_rotation(V(*xf[:3]),u.Rotator(roll=xf[3],pitch=xf[4],yaw=xf[5]),False,False);a.set_actor_scale3d(V(*xf[6:]))
 def binding(seq,a):
  return next((b for b in seq.get_bindings() if str(b.get_display_name())==a.get_actor_label()),None) or seq.add_possessable(a)
 def track(b,kind):
  return next((t for t in b.get_tracks() if isinstance(t,kind)),None) or b.add_track(kind)
 def fresh(tr):
  for section in list(tr.get_sections()):tr.remove_section(section)
  s=tr.add_section();s.set_range(0,N);return s
 for label in ('LS_OpeningDream','LS_OpeningDream_Clean'):
  seq=E.load_asset(B+'/Edit/'+label);ct=next(t for t in seq.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack))
  # Rebuild this one camera passage, including the cuts used by earlier versions.
  for section in list(ct.get_sections()):
   if 504<section.get_start_frame()<966:ct.remove_section(section)
  for i in (2,19,15,16,17,18):cut_camera(seq,actors,i,ct)
  for tr in list(seq.get_tracks()):
   if isinstance(tr,u.MovieSceneAudioTrack) and str(tr.get_display_name())=='Loader | hatch release':seq.remove_track(tr)
  for (sound,_,start,end,_offset),title in zip(CUES,('Loader | pressure seal','Loader | steps and weight transfer')):
   tr=next((t for t in seq.get_tracks() if isinstance(t,u.MovieSceneAudioTrack) and str(t.get_display_name())==title),None) or seq.add_track(u.MovieSceneAudioTrack)
   tr.set_display_name(title)
   for previous in list(tr.get_sections()):tr.remove_section(previous)
   sec=tr.add_section();sec.set_sound(E.load_asset(B+'/Audio/'+sound));sec.set_range(start,end)
  for name,a in rig.items():
   bind=binding(seq,a);ch=fresh(track(bind,u.MovieScene3DTransformTrack)).get_all_channels()
   frames=[(int(f),data[name]) for f,data in motion.items()]
   for j,channel in enumerate(ch):
    vals=[row[j] for _,row in frames];channel.set_default(vals[0])
    if max(vals)-min(vals)<1e-5:continue
    prior=vals[0];arr=[]
    for (f,_),val in zip(frames,vals):
     if j in (3,4,5):val=prior+(val-prior+180.)%360.-180.;prior=val
     arr.append(val)
    for k,((f,_),val) in enumerate(zip(frames,arr)):
     if 0<k<len(arr)-1 and abs(arr[k-1]-val)<.00001 and abs(arr[k+1]-val)<.00001:continue
     key(channel,f,val)
   if name=='Pilot':
    tr=track(bind,u.MovieSceneSkeletalAnimationTrack)
    for s in list(tr.get_sections()):tr.remove_section(s)
    for lo,hi,clip in [(0,648,idle),(648,984,controls),(984,N,idle)]:
     s=tr.add_section();s.set_range(lo,hi);params=s.params;params.animation=clip
     if lo==984:params.start_frame_offset=F(round((lo%192)*seq.get_tick_resolution().numerator/(24*seq.get_tick_resolution().denominator)))
     s.params=params
   if name.startswith('Spot') or name=='CabLight':
    lightcomp=a.light_component;sub=next(iter(bind.get_child_possessables()),None)
    if not sub:sub=seq.add_possessable(lightcomp);sub.set_parent(bind)
    tr=track(sub,u.MovieSceneFloatTrack);tr.set_property_name_and_path('Intensity','Intensity');c=fresh(tr).get_all_channels()[0]
    values=([(0,0),(780,0),(789,2.7),(797,6.8),(819,5.6),(N,5.6)] if name=='CabLight' else [(0,0),(799,0),(811,1260),(820,1170),(N,1170)])
    for f,v in values:key(c,f,v)
  assert E.save_loaded_asset(seq,False)
 assert levels.save_current_level()
 print('LANTERN_BAY_STAGED',len(rig))
if __name__=='__main__':apply()

