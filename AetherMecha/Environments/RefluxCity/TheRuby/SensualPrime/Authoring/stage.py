from pathlib import Path
import unreal as u,math,json,random,bisect
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import projection_fault_cues as fault
S=Path(__file__).resolve().parents[1]/'Source';house_edit=json.loads((S/'HouseMotion/edit.json').read_text());tl=json.loads((S/'timeline.json').read_text())
speech,song,peak,off,end=[tl[k] for k in ('speech','song','climax','outage','end')]
words=json.loads((S/'word_times.json').read_text())
title=speech+round(next(row[1] for row in words if row[0]=='SENSUAL')*24)
voice_in=speech+round(words[0][1]*24);voice_out=speech+math.ceil(words[-1][2]*24)
B='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime';mapname=B+'/L_TheRuby_SensualPrime'
E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools();ed=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem);UE=u.get_editor_subsystem(u.UnrealEditorSubsystem)
V=u.Vector;R=u.Rotator
def load(p):
 a=E.load_asset(p);assert a,p;return a
assert ed.load_level('/Game/AetherMecha/Environments/RefluxCity/TheRuby/L_RefluxCity_TheRuby')
assert u.EditorLoadingAndSavingUtils.save_map(UE.get_editor_world(),mapname)
assert ed.load_level(mapname)
actors=list(A.get_all_level_actors());found={a.get_actor_label():a for a in actors}
for a in actors:
 if isinstance(a,u.LevelSequenceActor):
  p=a.playback_settings;p.auto_play=False;a.set_editor_property('playback_settings',p)
conduct=found['House choreography - soundtrack beat grid'];entries=list(conduct.get_editor_property('cast'));conduct.set_editor_property('house_show',None)
old={'DJ booth','Mixer worktop','Turntable brass rim','Deck platter','Mix fader','Fader cap','Stencilled booth fascia','Fascia end strap','Monitor arm','Spectral meter'}
for a in actors:
 n=a.get_actor_label();x,y,z=a.get_actor_location().to_tuple()
 if n in old or (5360<x<5567 and abs(y)<250 and 312<z<418 and isinstance(a,u.StaticMeshActor) and any(k in n.lower() for k in ['display','monitor','screen','module','console','deck','monitor','waveform'])):
  A.destroy_actor(a)
def spawn(cls,n,xyz,yaw=0,folder='Stage'):
 a=A.spawn_actor_from_class(cls,V(*xyz),R(yaw=yaw));a.set_actor_label(n);a.set_folder_path('Sensual Prime/'+folder);return a
def mesh(n,asset,xyz,yaw=0,scale=None,material=None):
 a=spawn(u.StaticMeshActor,n,xyz,yaw);a.static_mesh_component.set_static_mesh(load(asset));a.root_component.set_mobility(u.ComponentMobility.MOVABLE)
 if scale:a.set_actor_scale3d(V(*scale))
 if material:a.static_mesh_component.set_material(0,load(material))
 return a
booth=mesh('House sound | twin decks and mixer',B+'/Booth/SM_RubyBroadcastDeck',(5567,-40,303),90)
steel=B+'/Booth/MI_Deck_Powder'
for label,loc,sc in [('Microphone landing',(5594,117,195),(1.15,1.61,.12)),('Side step',(5605,222,177),(.83,.48,.20)),('Lower side step',(5605,252,157),(.84,.37,.20))]:
 mesh(label,'/Engine/BasicShapes/Cube',loc,0,sc,steel)
for x in (5554,5633):
 for y in (66,169):mesh('Landing support','/Engine/BasicShapes/Cube',(x,y,166),0,(.068,.068,.51),steel)
def skel(n,asset,xyz,yaw,scale=1):
 a=spawn(u.SkeletalMeshActor,n,xyz,yaw,'Performers');m=a.skeletal_mesh_component;m.set_skeletal_mesh_asset(load(asset));m.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE);m.set_editor_property('visibility_based_anim_tick_option',u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES);a.set_actor_scale3d(V(scale,scale,scale));return a
chuck=skel('Chuck | owner on the microphone','/Game/AetherMecha/Characters/Chuck/SK_Chuck',(5590,119,201),91)
dj=found['DJ - house resident'];dj.set_actor_rotation(R(yaw=90),False)
for i in (3,4):dj.skeletal_mesh_component.set_material(i,load(B+'/Booth/MI_BramHardware'+str(i)))
jay=found['Jay - projector technician'];original=found['Hologram - Unit 04']
lha=skel('Lhaeira | red projector return','/Game/AetherMecha/Characters/Lhaeira/SK_Lhaeira',(2995,616,79),74,1.47)
for i in range(lha.skeletal_mesh_component.get_num_materials()):lha.skeletal_mesh_component.set_material(i,load(B+'/Light/MI_RedLhaeira_'+str(i)))
onmic=load(B+'/Cast/A_Chuck_OnMic');djanim=load(B+'/Cast/A_ResidentMix');repair=jay.skeletal_mesh_component.get_editor_property('animation_data').anim_to_play
def attach(obj,actor,bone,anim,t,pos,quat,rest=False):
 m=actor.skeletal_mesh_component;pose=u.AnimPoseExtensions.get_anim_pose_at_time(anim,t,u.AnimPoseEvaluationOptions());read=u.AnimPoseExtensions.get_ref_bone_pose if rest else u.AnimPoseExtensions.get_bone_pose
 bt=read(pose,bone,u.AnimPoseSpaces.WORLD)
 obj.attach_to_component(m,bone,u.AttachmentRule.SNAP_TO_TARGET,u.AttachmentRule.SNAP_TO_TARGET,u.AttachmentRule.SNAP_TO_TARGET,False)
 rel=bt.inverse_transform_location(pos);obj.root_component.set_relative_location(rel,False,False)
 obj.root_component.set_relative_rotation((u.Quat(-bt.rotation.x,-bt.rotation.y,-bt.rotation.z,bt.rotation.w)*quat).rotator(),False,False)
 obj.root_component.set_relative_scale3d(V(*(1/v for v in bt.scale3d.to_tuple())))
def bone(anim,b,t,rest=False):
 p=u.AnimPoseExtensions.get_anim_pose_at_time(anim,t,u.AnimPoseEvaluationOptions());fn=u.AnimPoseExtensions.get_ref_bone_pose if rest else u.AnimPoseExtensions.get_bone_pose
 return fn(p,b,u.AnimPoseSpaces.WORLD)
mic=mesh('Chuck | house microphone',B+'/Booth/SM_HouseMicrophone',(0,0,0))
hand=bone(onmic,'J_Bip_R_Hand',9);head=bone(onmic,'J_Bip_C_Head',9);neutral=bone(onmic,'J_Bip_C_Head',9,True)
mouth=head.transform_location(neutral.inverse_transform_location(V(0,11,154.4)))
index_tip=bone(onmic,'J_Bip_R_Index3',9).translation
middle_base=bone(onmic,'J_Bip_R_Middle1',9).translation
little_base=bone(onmic,'J_Bip_R_Little1',9).translation
index_base=bone(onmic,'J_Bip_R_Index1',9).translation
grip=(index_tip+middle_base)*.5+V(-1.45,0,-.25)
aim=(index_base-little_base).normal()*.32+(mouth-grip).normal()*.68
attach(mic,chuck,'J_Bip_R_Hand',onmic,9,grip,u.MathLibrary.make_rot_from_z(aim).quaternion())
glasses=mesh('Resident | smoked garnet visor',B+'/Booth/SM_BramFittedGoggles',(0,0,0))
eyes=(bone(djanim,'Bip01-LEye',0,True).translation+bone(djanim,'Bip01-REye',0,True).translation)*.5
attach(glasses,dj,'Bip01-Head',djanim,0,eyes+V(0,3.15,-.52),R().quaternion(),True)
def lamp(n,xyz,target,intensity,color,radius=550,broad=48):
 a=spawn(u.SpotLight,n,xyz,folder='Lighting');a.set_actor_rotation(u.MathLibrary.find_look_at_rotation(V(*xyz),V(*target)),False);a.root_component.set_mobility(u.ComponentMobility.MOVABLE)
 c=a.light_component;c.set_editor_property('attenuation_radius',radius);c.set_editor_property('intensity_units',u.LightUnits.CANDELAS);c.set_intensity(intensity);c.set_light_color(u.LinearColor(*color,1));c.set_editor_property('inner_cone_angle',broad*.48);c.set_editor_property('outer_cone_angle',broad);c.set_cast_shadows(False);return a
chkey=lamp('Chuck | crimson face special',(5420,-62,438),(5590,118,349),0,(1,.044,.030),650,34)
chedge=lamp('Chuck | red shoulder edge',(5640,234,404),(5590,118,347),0,(1,.031,.043),425,37)
for item in (chkey,chedge):item.light_component.set_lighting_channels(False,True,False)
for component in (chuck.skeletal_mesh_component,mic.static_mesh_component):component.set_lighting_channels(True,True,False)
mixlamp=lamp('Mixer practical',(5495,-100,395),(5570,-40,295),260,(.66,.79,1),420,55)
speech_look=spawn(u.PostProcessVolume,'PA | house dimmer',(4000,0,30),folder='Lighting')
speech_look.set_editor_property('unbound',True);speech_look.set_editor_property('priority',96);speech_look.set_editor_property('blend_weight',0.)
pa_pp=speech_look.get_editor_property('settings')
for k,v in [('auto_exposure_bias',-1.85),('color_gain',u.Vector4(.81,.76,.74,1)),('bloom_intensity',.24),('vignette_intensity',.38)]:
 pa_pp.set_editor_property('override_'+k,True);pa_pp.set_editor_property(k,v)
speech_look.set_editor_property('settings',pa_pp)
pulsers=[]
for i,(xx,yy,zz) in enumerate([(3240,-260,530),(4080,520,570),(4600,-500,584),(5240,-95,600),(3020,320,485)]):
 pulsers.append(lamp('Bus '+str(i+1)+' | red kick',(xx,yy,zz),(xx+70,yy*.27,65),0,(1,.012,.016),1180,61))
hkey=lamp('Projector red spill',(3000,610,475),(2980,590,110),0,(1,.025,.046),480,45)
jkey=lamp('Terminal reflection | recognition',(2856,695,215),(2785,610,158),0,(1,.24,.19),280,33)
post=spawn(u.PostProcessVolume,'House power | red grade',(4000,0,30),folder='Lighting');post.set_editor_property('unbound',True);post.set_editor_property('priority',95);post.set_editor_property('blend_weight',0.)
pp=post.get_editor_property('settings')
for k,v in [('auto_exposure_bias',-2.15),('blue_correction',0.),('expand_gamut',0.),('color_gain',u.Vector4(.94,.16,.065,1)),('color_gamma',u.Vector4(.98,.91,.89,1)),('color_gain_highlights',u.Vector4(.80,.45,.30,1)),('bloom_intensity',.22),('motion_blur_amount',.16),('vignette_intensity',.29)]:
 pp.set_editor_property('override_'+k,True);pp.set_editor_property(k,v)
post.set_editor_property('settings',pp)
post.add_or_update_blendable(load(B+'/Light/MI_RubyHighlightPrint'),1.)
path=B+'/Edit/LS_SensualPrime';seq=load(path) if E.does_asset_exist(path) else T.create_asset('LS_SensualPrime',B+'/Edit',u.LevelSequence,u.LevelSequenceFactoryNew())
for tr in list(seq.get_tracks()):seq.remove_track(tr)
for b in list(seq.get_bindings()):b.remove()
seq.delete_marked_frames();seq.set_display_rate(u.FrameRate(24,1));seq.set_playback_start(0);seq.set_playback_end(end);seq.set_work_range_start(0);seq.set_work_range_end(end/24);seq.set_view_range_start(0);seq.set_view_range_end(end/24)
binds={}
def bind(a):
 if a not in binds:binds[a]=seq.add_possessable(a)
 return binds[a]
def sec(tr,b,e):
 s=tr.add_section();s.set_range(b,e);return s
def key(ch,f,v,constant=False):
 ch.add_key(u.FrameNumber(int(f)),float(v),interpolation=u.MovieSceneKeyInterpolation.CONSTANT if constant else u.MovieSceneKeyInterpolation.LINEAR)
def float_track(target,name,prop,keys,parent=None):
 b=bind(target)
 if parent:b.set_parent(bind(parent))
 tr=b.add_track(u.MovieSceneFloatTrack);tr.set_property_name_and_path(name,prop);ch=sec(tr,0,end).get_all_channels()[0]
 for f,v in sorted(keys.items()):key(ch,f,v)
def ansec(tr,a,b,e,offset=0,rate=1):
 s=sec(tr,b,e);p=s.params;p.animation=a;p.first_loop_start_frame_offset=u.FrameNumber(round(offset*24000));p.play_rate=u.MovieSceneTimeWarpExtensions.make_time_warp(rate);s.params=p
def animation(o):return bind(o).add_track(u.MovieSceneSkeletalAnimationTrack)
def visible(a,points):
 tr=bind(a).add_track(u.MovieSceneVisibilityTrack);ch=sec(tr,0,end).get_all_channels()[0];ch.set_default(points[0][1])
 for f,v in points:ch.add_key(u.FrameNumber(f),v)
losses=[(f+2,False) for f,_ in fault.SLIPS]+[(f+4,True) for f,_ in fault.SLIPS]
visible(original,sorted([(0,True),*losses,(peak-7,False),(peak-5,True),(peak-3,False),(peak-2,True),(peak,False)]))
visible(mic,[(0,True),(voice_out,False)])
visible(chuck,[(0,True),(voice_out,False)])
exec(compile((Path(__file__).parent/'pa_fades.py').read_text(),'pa_fades.py','exec'))
flat=mesh('PA | black stage masking', '/Engine/BasicShapes/Cube',(5672,118,392),0,(.02,16.,6.9),B+'/Light/M_PA_OpticalScrim')
flat.set_actor_enable_collision(False);flat.static_mesh_component.set_cast_shadow(False)
material_scalar(flat,0,'Density',{0:0.,**dissolve(*black_in,0.,1.),**dissolve(*red_in,1.,0.)})
# Restore stage practicals later, allowing the announcement to belong solely to the host.
visible(dj,[(0,False),(song,True),(off,False)])
visible(glasses,[(0,False),(song,True),(off,False)])
visible(booth,[(0,False),(song,True),(off,False)])
haze=found['The Ruby - drifting haze and visible light shafts']
haze.static_mesh_component.set_material(0,load(B+'/Light/M_PrimeFloorBanks'))
material_scalar(haze,0,'HouseAtmosphere',{0:.12,**dissolve(*black_in,.12,0.),**dissolve(*red_in,0.,1.),off-1:1.,off:0.})
visible(haze,[(0,True),(off,False)])
for label,a in found.items():
 if label.startswith('Dance floor mist bank') or label=='Rolling fog - dance hall':
  a.set_actor_hidden_in_game(True)
 if label.startswith('Hologram - Unit') or label.startswith('Gallery patron'):
  loc=a.get_actor_location()
  actor_mesh=a.skeletal_mesh_component.skeletal_mesh_asset.get_path_name()
  native_forward=-1 if '/VRoid/' in actor_mesh else 1
  theta=(0. if loc.x<3910 else 180.)
  a.set_actor_rotation(R(yaw=theta-90.*native_forward),False)

visible(lha,[(0,False),(peak,True),(off,False)])
ansec(animation(chuck),onmic,0,voice_out)
tr=animation(dj);ansec(tr,djanim,0,song)
groove=load(B+'/Cast/A_ResidentDance')
beats=[song]+[f for f in tl['beats'] if f>song]
# Match eight-beat phrases to the track, including its small tempo fluctuations.
boundaries=beats[::8]+[off]
for b,e in zip(boundaries,boundaries[1:]):
 rate=104/(e-b) if e-b>=80 else 1.
 ansec(tr,groove,b,e,0,rate)
# Displace the projected figure across its emitter. The pedestal and the workbench stay bolted down.
image_track=sec(bind(original).add_track(u.MovieScene3DTransformTrack),0,end).get_all_channels()
pos=original.get_actor_location()
rot=original.get_actor_rotation()
for ch,val in zip(image_track,[pos.x,pos.y,pos.z,rot.roll,rot.pitch,rot.yaw,*original.get_actor_scale3d().to_tuple()]):ch.set_default(val)
for f,amplitude in fault.SLIPS:
 for dt,shift in [(-1,0.),(0,1.),(1,1.),(4,-.56),(6,-.24),(8,0.)]:
  key(image_track[1],f+dt,pos.y+19*amplitude*shift,True)
  key(image_track[2],f+dt,pos.z+4.5*amplitude*shift,True)
exec(compile((Path(__file__).parent/'clearing.py').read_text(),'clearing.py','exec'))
exec(compile((Path(__file__).parent/'troubleshoot_stage.py').read_text(),'troubleshoot_stage.py','exec'))
ansec(animation(lha),fire_dance,peak-8,off,3.25,1.0)
for n,f0,f1 in [('Ruby_Room',0,song),('PAPickup',0,72),('Chuck_PA',speech,speech+round(load(B+'/Audio/SW_Chuck_PA').duration*24)),('Sensual_Prime',song,off),('RadioShutdown',off,off+house_edit['shutdown_frames']),('Jay_Troubleshoot',line_in,line_in+trace_cue['voice_frames'])]:
 tr=seq.add_track(u.MovieSceneAudioTrack);tr.set_display_name(n.replace('_',' '));w=sec(tr,f0,f1);w.set_sound(load(B+'/Audio/SW_'+n));w.set_range(f0,f1)
 if n=='Sensual_Prime':
  volume=w.get_all_channels()[0];volume.set_default(1.)
  for f,v in [(song,1.),*trace_cue['duck_keys'],(off-1,1.)]:key(volume,f,v)
for f,label in [(0,'The Ruby | house open'),(speech-51,'Chuck raises mic'),(speech,'Chuck | recorded PA'),*[(v[0],v[1]) for v in tl['reactions']],(title,'Spoken title | red house reveal'),(song,'Sensual Prime | floor takes over'),(song+round(72.89*24),'Four on the floor'),(song+round(180.58*24),'Double attacks'),(setup_in,'Unit 04 | monitor the house bus'),(line_in,'Jay | recorded diagnostic'),(line_in+291,'Unit 04 | external stream'),(peak-7,'Unit 04 loses lock'),(peak,'Lhaeira resolves'),(peak+16,'Jay recognizes her'),(off,'Mains failure | radio collapses')]:
 q=u.MovieSceneMarkedFrame();q.frame_number=u.FrameNumber(f);q.label=label;seq.add_marked_frame_to_sequence(q,u.MovieSceneTimeUnit.DISPLAY_RATE)
(S/'markers.json').write_text(json.dumps([(x.label,x.frame_number.value) for x in seq.get_marked_frames_from_sequence(u.MovieSceneTimeUnit.DISPLAY_RATE)],indent=2)+'\n')
grade_keys={0:0,**dissolve(*red_in,0.,.95),**dissolve(song-35,song+48,.95,.97),peak-3:.97,peak+7:.62,off-1:.62,off:0}
float_track(speech_look,'BlendWeight','BlendWeight',{0:0,**dissolve(*black_in,0.,1.),**dissolve(*red_in,1.,.18),**dissolve(song-39,song+46,.18,0.)})
for item,energy in ((chkey,57.),(chedge,48.)):
 float_track(item.light_component,'Intensity','Intensity',{0:energy*.36,**dissolve(*black_in,energy*.36,energy),**dissolve(*red_in,energy,energy*.88),voice_out-1:energy*.88,voice_out:0},item)
for house in [*actors,mixlamp]:
 if not isinstance(house,u.Light) or not u.SystemLibrary.is_valid(house) or house.get_actor_location().x<2490:continue
 comp=house.light_component;energy=comp.intensity
 if energy<=0:continue
 comp.set_mobility(u.ComponentMobility.MOVABLE)
 float_track(comp,'Intensity','Intensity',{0:energy*.32,**dissolve(*black_in,energy*.32,0.),**dissolve(song-31,song+65,0.,energy*.092)},house)
# Grazing light catches the turbine and brick directly behind Chuck. Separate zones bring the same cue to the full hall.
for idx,(position,target,energy,radius,cone) in enumerate([
 ((5540,-278,552),(5752,132,395),66,770,52),((5440,488,370),(5730,130,410),85,850,55),
 ((3070,-520,420),(3300,240,105),150,1500,64),((3720,770,460),(3900,-190,68),165,1430,70),
 ((4280,-730,485),(4440,285,96),170,1490,68),((4950,685,467),(4850,-210,84),163,1550,70)]):
 wash=lamp('Spoken title | red wash '+str(idx+1),position,target,0,(1,.012,.018),radius,cone)
 float_track(wash.light_component,'Intensity','Intensity',{0:0,**dissolve(*red_in,0.,energy),**dissolve(song-8,song+56,energy,energy*.61),off-1:energy*.61,off:0},wash)
# Soft, oblique face light gives the featured couples a readable profile through the floor color.
for idx,(x,y) in enumerate([(3576,-246),(4466,-543),(4404,-257),(4193,211),(3533,539),(2960,-255)]):
 side=1 if y<0 else -1
 soft=lamp('Floor profile | reflected rose '+str(idx+1),(x-132,y+side*109,217),(x+4,y,132),0,(1,.12,.058),315,46)
 float_track(soft.light_component,'Intensity','Intensity',{0:0,**dissolve(*red_in,0.,10.),**dissolve(song-30,song+48,10.,15.),off-1:15.,off:0},soft)
boot_light=lamp('Floor profile | edge at the fog line',(4380,-418,92),(4315,-552,23),0,(1,.27,.12),238,38)
float_track(boot_light.light_component,'Intensity','Intensity',{0:0,**dissolve(*red_in,0.,8.),**dissolve(song-31,song+45,8.,24.),off-1:24.,off:0},boot_light)

for comp,vals in [(hkey,{0:0,peak-8:0,peak:560,peak+5:135,off-1:135,off:0}),(jkey,{0:0,peak:0,peak+12:170,peak+31:98,off-1:98,off:0})]:
 float_track(comp.light_component,'Intensity','Intensity',vals,comp)
for idx,a in enumerate(pulsers):
 # A broad beat breathes below separate, shorter kick transients. Both survive a 24 fps shutter.
 beats=tl['beats'];kicks=dict(tl['kicks']);values={0:0,song-1:0}
 for f in range(song,off):
  i=bisect.bisect_right(beats,f);u0=beats[i-1] if i else song;u1=beats[i] if i<len(beats) else u0+13
  phase=(f-u0)/max(1,u1-u0);base=330+270*(.5+.5*math.cos(phase*2*math.pi+idx*.26))
  hit=max([kicks.get(f-j,0)*v for j,v in [(0,1),(1,.88),(2,.38),(3,.09)]])
  v=(base+1180*hit)*min(1,(f-song+1)/61)*(1+.10*math.sin(f*.009+idx))
  if f%2==0 or hit or f in kicks:values[f]=round(v,1)
 values[off]=0
 float_track(a.light_component,'Intensity','Intensity',values,a)
# Give the nearest regulars recorded reaction beats. The rest of the floor keeps its own dance phases.
salute=load(B+'/Cast/A_CrowdSalute');rng=random.Random(127);beats=tl['beats']
exec(compile((Path(__file__).parent/'house_light_show.py').read_text(),'house_light_show.py','exec'))
exec(compile((Path(__file__).parent/'couples.py').read_text(),'couples.py','exec'))
for en in entries:
 a=en.get_editor_property('performer');anim=en.get_editor_property('loop')
 if not a or not anim or a==dj or a.get_actor_label() in duos:continue
 tr=animation(a);phase=en.get_editor_property('beat_offset')*.5;name=a.get_actor_label()
 react=[]
 if anim.get_editor_property('skeleton')==salute.get_editor_property('skeleton') and (name.startswith('Floor dancer') or name.startswith('Gallery patron')):
  for j,(f,tag,strength) in enumerate(tl['reactions']):
   if rng.random()<.18+strength*.37:
    b=f+rng.randint(-3,12);react.append((b,b+rng.randint(48,84)))
 points={0,speech,song,off}
 for b,e in react:points.update([b,e])
 points.update(beats[::32]);points.add(peak if a==original else off)
 ordered=sorted(f for f in points if 0<=f<=off)
 pos=phase
 for b,e in zip(ordered,ordered[1:]):
  if a==original and b>=peak:break
  if any(b==f for f,_ in react):ansec(tr,salute,b,e,0,.98);continue
  speed=.98 if b<speech else (.53+.05*math.sin(phase) if b<song else .5*(bisect.bisect_left(beats,e)-bisect.bisect_left(beats,b))*24/max(1,e-b))
  if b>=song:speed=min(1.22,max(.82,speed))
  ansec(tr,anim,b,e,pos%anim.get_play_length(),speed);pos+=(e-b)/24*speed
exec(compile((Path(__file__).parent/'blink_performance.py').read_text(),'blink_performance.py','exec'))
# Author the powered-off room. The short final sections make all actors restore on a reverse scrub.
for a in list(A.get_all_level_actors()):
 if a in (original,lha,mic,chuck,dj,glasses,booth,haze,flat) or isinstance(a,(u.CineCameraActor,u.PostProcessVolume,u.LevelSequenceActor,u.PlayerStart)):continue
 if isinstance(a,(u.StaticMeshActor,u.SkeletalMeshActor,u.Light,u.TextRenderActor)) or any(x in a.get_class().get_name() for x in ('Fog','Keyboard')):
  tr=bind(a).add_track(u.MovieSceneVisibilityTrack);s=sec(tr,off,end);s.get_all_channels()[0].set_default(False)
fade=sec(seq.add_track(u.MovieSceneFadeTrack),0,end).get_all_channels()[0]
for f,v in [(0,0),(off-1,0),(off,1),(end,1)]:key(fade,f,v,True)
exec(compile((Path(__file__).parent/'cameras.py').read_text(),str(Path(__file__).parent/'cameras.py'),'exec'))
float_track(post,'BlendWeight','BlendWeight',grade_keys)
# Remain in complete blackout until the full radio tail has died away.
delivery_end=house_edit['end']
seq.find_tracks_by_type(u.MovieSceneFadeTrack)[0].get_sections()[0].set_end_frame(delivery_end)
last_camera=max(cuts.get_sections(),key=lambda s:s.get_start_frame());last_camera.set_end_frame(delivery_end)
seq.set_playback_end(delivery_end);seq.set_work_range_end(delivery_end/24);seq.set_view_range_end(delivery_end/24)
stats[-1][1]=delivery_end;(S/'camera_edit.json').write_text(json.dumps(stats))

player=spawn(u.LevelSequenceActor,'The Ruby | Sensual Prime master',(0,0,0),folder='Edit');player.set_sequence(seq);p=player.playback_settings;p.auto_play=True;p.hide_player=True;p.hide_hud=True;player.set_editor_property('playback_settings',p)
assert E.save_loaded_asset(seq,False);assert ed.save_current_level()
print('PRIME_STAGE_SAVED',len(binds),delivery_end,peak,off)

# Rebuilders retain the cast fitted for the feature, including their hair tracks.
if E.does_asset_exist('/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/HandoffCast/SK_Chuck_Handoff'):
    import sys
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'SensualPrime/Authoring'))
    from handoff_cast import update_scene
    update_scene('club')

# Rebuild the parent edit against the actors spawned into this copy of the map.
if E.does_asset_exist(B+'/Edit/LS_SensualPrime_WithSpyder'):
    import runpy
    runpy.run_path(str(S.parents[1]/'SpyderTunnel/Authoring/club_edit.py'),run_name='__main__')

# Reconnect the order at the rail when this performance and its native assets have been built.
if E.does_asset_exist('/Game/AetherMecha/Cinematics/RefluxCity/RyderBar/Performance/A_Ryder_AzureCloud'):
    import runpy
    runpy.run_path(str(S.parents[1]/'RyderBar/Authoring/stage.py'),run_name='__main__')

if E.does_asset_exist(B+'/Cast/A_RailTurn_House'):
    import runpy
    runpy.run_path(str(Path(__file__).with_name('stage_rail_pickups.py')),run_name='__main__')
