"""Retain the practical lighting, mist, water and plant rigs from the original sets."""
import json,math,bisect,os
from pathlib import Path
import unreal as u
from math import sin,cos,radians
src=Path(__file__).resolve().parents[1]/'Source'
plan=json.loads((src/'cut.json').read_text());end=plan['frames']
journey=json.loads((src.parents[1]/'RefluxCity/DreamsTunnel/Source/journey.json').read_text())
mus=json.loads((src/'timing.json').read_text())
E=u.EditorAssetLibrary;ed=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem);UE=u.get_editor_subsystem(u.UnrealEditorSubsystem);tools=u.AssetToolsHelpers.get_asset_tools()
folder='/Game/AetherMecha/Cinematics/DistantSoul/Undergrowth';env='/Game/AetherMecha/Environments/'
V=u.Vector
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from encroachment import forest_set,tunnel_set
trail=json.loads((src/'trail.json').read_text())
strikes=json.loads((src/'drums.json').read_text())
def lane(f):return trail[min(len(trail)-1,max(0,int(f)))]
def drag(t,a,b,kind):
 # Integrate short acceleration envelopes at real drum transients. The
 # integrated dolly always advances and comes to rest at each cut.
 def at(s):
  return sum(p*(.5+.5*math.erf((s-d)/.10)) for d,p in nearby)
 nearby=[(d,p) for d,p in strikes if a-.36<d<b+.36]
 amount=.18 if kind in ('steps','tracking','breach','arcade','boots','ruins','orbit','togetherwide','follow') else .046
 v=(t-a+amount*(at(t)-at(a)))/max(.01,b-a+amount*(at(b)-at(a)))
 v=max(0.,min(1.,v));return v*v*(3-2*v)
def get(path):
 o=E.load_asset(path);assert o,path;return o
def save(o):assert E.save_loaded_asset(o,False)
def section(t,a,b):
 s=t.add_section();s.set_range(a,b);return s
def spawn(cls,label,pos=(0,0,0)):
 a=A.spawn_actor_from_class(cls,V(*pos));a.set_actor_label(label);a.tags=['DSDuet'];a.set_folder_path('Distant Soul');return a
def key(ch,f,val):ch.add_key(u.FrameNumber(f),float(val),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
def actor_map():return {a.get_actor_label():a for a in A.get_all_level_actors()}
def add_transform(seq,obj,start,stop):
 b=seq.add_possessable(obj);s=section(b.add_track(u.MovieScene3DTransformTrack),start,stop);ch=s.get_all_channels()
 for k in ch[6:]:k.set_default(1.)
 return b,ch
def anim(seq,obj,clip,start,stop,speed):
 b=seq.add_possessable(obj);s=section(b.add_track(u.MovieSceneSkeletalAnimationTrack),start,stop);p=s.params;p.animation=clip;p.play_rate=u.MovieSceneTimeWarpExtensions.make_time_warp(speed);s.params=p
def mesh(label,pos,path,scale,yaw):
 a=spawn(u.StaticMeshActor,label,pos);c=a.static_mesh_component;c.set_static_mesh(get(path));a.set_actor_scale3d(V(scale,scale,scale));a.set_actor_rotation(u.Rotator(0,0,yaw),False);a.set_actor_enable_collision(False);return a
def lamp(label,where,aim,power,tint,radius,width):
 a=spawn(u.RectLight,label,where);a.set_actor_rotation(u.MathLibrary.find_look_at_rotation(V(*where),V(*aim)),False)
 c=a.light_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_editor_property('intensity_units',u.LightUnits.LUMENS);c.set_light_color(u.LinearColor(*tint,1));c.set_intensity(power);c.set_editor_property('attenuation_radius',radius);c.set_editor_property('source_width',width);c.set_editor_property('source_height',width*.62);c.set_cast_shadows(False);c.set_volumetric_scattering_intensity(.16);return a
def place(f):
 idx=min(len(journey['head'])-1,max(0,round(f*plan['speed']['Jay'])));y=journey['y'][idx];h=journey['head'][idx]
 return 28*sin(y/1775)+10*sin(y/714),y,h
def rehome(s,found):
 world=UE.get_editor_world()
 for b in list(s.get_bindings()):
  if b.get_parent().is_valid() or s.locate_bound_objects(b,world):continue
  name=str(b.get_name());a=found[name];dest=s.add_possessable(a);assert dest.binding_id!=b.binding_id,name
  b.move_binding_contents(dest);b.remove()
 missing=[str(b.get_name()) for b in s.get_bindings() if not s.locate_bound_objects(b,world)]
 assert not missing,missing

def cameras(seq,world,heads):
 tr=seq.add_track(u.MovieSceneCameraCutTrack)
 # Each portrait has lead room on the side toward the voice answering it.
 tunnel={'departure':(273,221,156,145,152,176,119,33),'verse':(222,186,-16,5,150,157,146,50),'portrait':(171,148,20,5,158,161,153,58),'face':(151,128,-15,2,157,162,156,62),'eyes':(97,78,17,4,164,163,161,79),'three':(308,260,32,17,131,139,121,45),'profile':(174,181,53,39,145,156,151,50),'tracking':(264,215,-41,-22,118,140,122,42),'wide':(590,488,-18,-7,198,162,97,34),'boots':(217,195,25,43,22,47,43,40),'follow':(545,460,156,170,173,193,112,30)}
 wood={'approach':(400,294,18,-3,145,143,111,41),'glade':(547,389,-20,3,100,147,87,35),'wide':(560,493,6,24,149,175,96,37),'portrait':(204,166,20,4,147,151,135,51),'profile':(184,171,-44,-23,145,147,139,54),'eyes':(139,122,-8,4,147,149,143,58),'whisper':(129,115,7,-2,145,149,143,67),'steps':(525,499,-7,4,94,116,84,36),'orbit':(348,298,-38,5,132,151,103,41),'canopy':(456,515,-41,-57,211,255,95,35),'withdraw':(345,594,5,-9,146,229,90,32)}
 for i,(start,stop,kind) in enumerate(plan[world]):
  is_tun=world=='Tunnel';spec=(tunnel if is_tun else wood).get(kind)
  focal=spec[-1] if spec else {'relay':37,'water':39,'sign':45,'pond':24,'root':50,'together':40,'overjay':54,'reverse':55,'duetclose':49,'overlhaeira':56,'togetherwide':34,'wake':36}.get(kind,40)
  cam=spawn(u.CineCameraActor,f'{world} {i+1:02d} | {kind}')
  cc=cam.get_cine_camera_component();film=cc.filmback;film.sensor_width=36.;film.sensor_height=15.1875;cc.filmback=film;cc.current_focal_length=focal
  cc.current_aperture=5.4 if kind in ('eyes','whisper','overjay','overlhaeira') else 5.9 if spec else 7.1
  fs=cc.focus_settings;fs.focus_method=u.CameraFocusMethod.MANUAL;cc.focus_settings=fs
  b,ch=add_transform(seq,cam,start,stop);cut=section(tr,start,stop);cut.set_camera_binding_id(seq.get_binding_id(b));comp=seq.add_possessable(cc);comp.set_parent(b)
  ft=comp.add_track(u.MovieSceneFloatTrack);ft.set_property_name_and_path('ManualFocusDistance','FocusSettings.ManualFocusDistance');focus=section(ft,start,stop).get_all_channels()[0]
  last=None
  for f in sorted(set([*range(start,stop,3),stop-1])):
   v=drag(f/24,start/24,(stop-1)/24,kind);x,y,h=place(f) if is_tun else (0,0,(0,0,143))
   if not is_tun:
    j=min(len(heads)-2,int(f/8));vhead=f/8-j
    h=[a+(b-a)*vhead for a,b in zip(heads[j],heads[j+1])]
   if spec:
    r0,r1,a0,a1,z0,z1,ht,_=spec
    angle=radians(a0+(a1-a0)*v);radius=r0+(r1-r0)*v
    loc=V(x+sin(angle)*radius,y+cos(angle)*radius,z0+(z1-z0)*v)
    close=kind in ('portrait','profile','face','eyes','whisper','verse')
    if is_tun:z=ht+(.82 if close else .15)*(h[2]-156);dx=h[0]*.75+(4. if close else 0);dy=h[1]*(.85 if close else 0)
    else:
     z=h[2]+({'eyes':2.7,'whisper':2.2,'portrait':-3.,'profile':.8}.get(kind,0)) if close else ht
     dx=h[0]*.75-3.5 if close else -2.;dy=h[1]+4. if close else 0.
    aim=V(x+dx,y+dy,z)
   elif kind=='breach':
    target=min([3730,4520,5270,5910,6520,7120,7650],key=lambda m:abs(m-place((start+stop)//2)[1]-215))
    loc=V(-115-47*v,target-335+52*v,96+31*v);aim=V(-353+18*v,target+24+24*v,119+39*v)
   elif kind=='arcade':
    loc=V(-50+65*v,-418+72*v,109+34*v);aim=V(25-30*v,155+82*v,137+42*v)
   elif kind=='ruins':
    loc=V(110-85*v,432-78*v,173+34*v);aim=V(-50-57*v,-163-144*v,146+43*v)
   elif kind=='relay':
    horizon=min((1090.,3760.,5330.,7370.),key=lambda q:abs(q-place((start+stop)//2)[1]-280.))
    loc=V(-138+85*v,horizon-520+104*v,75+56*v);aim=V(13-11*v,horizon,155-14*v)
   elif kind=='water':
    loc=V(117-59*v,y+105+25*v,39+14*v);aim=V(-21,y+426,7+12*v)
   elif kind=='sign':
    loc=V(-160+67*v,1635-72*v,173+20*v);aim=V(-476,1813+8*v,254-5*v)
   elif kind=='pond':
    loc=V(178-51*v,234-49*v,202+8*v);aim=V(67+11*v,-502,157-6*v)
   elif kind=='root':
    loc=V(154-24*v,200-27*v,36+12*v);aim=V(79-14*v,56-13*v,6+9*v)
   elif kind=='together':
    loc=V(-83+42*v,375-60*v,140+13*v);aim=V(-55+5*v,1,123+5*v)
   elif kind=='overjay':
    loc=V(-226+12*v,74+9*v,162);aim=V(-2+4*v,1,142)
   elif kind=='reverse':
    loc=V(114-11*v,64+7*v,157);aim=V(-109,12,153)
   elif kind=='duetclose':
    loc=V(-61+17*v,292-24*v,150+7*v);aim=V(-53-2*v,5,145)
   elif kind=='overlhaeira':
    loc=V(71-20*v,178-11*v,151+5*v);aim=V(-110,8,153)
   elif kind=='togetherwide':
    loc=V(-22+73*v,393+65*v,161+36*v);aim=V(-48,4,111-8*v)
   elif kind=='wake':
    loc=V(11+103*v,304+71*v,155+53*v);aim=V(-47+76*v,-9-198*v,123-41*v)
   else:raise ValueError(kind)
   if not is_tun and kind not in ('root','pond'):
    px,py,pz,heading,_=lane(f)
    # Matched two-shots retain the screen axis as the characters meet.
    d=V(px,py,pz);loc=loc+d;aim=aim+d
   rr=u.MathLibrary.find_look_at_rotation(loc,aim);yaw=rr.yaw if last is None else last+math.remainder(rr.yaw-last,360);last=yaw
   for c,val in zip(ch,[loc.x,loc.y,loc.z,0.,rr.pitch,yaw]):key(c,f,val)
   key(focus,f,(loc-aim).length())
   if f==start:cam.set_actor_location_and_rotation(loc,rr,False,True)

for world,who,base,level,old,actor in [
 ('Tunnel','Jay',env+'RefluxCity/DreamsTunnel','L_DreamsTunnel','LS_JaysDreamsInReflux','Jay | lower line'),
 ('Forest','Lhaeira',env+'Nightwood','L_Nightwood','LS_TheDoorBeneathTheNight','Lhaeira | forest song')]:
 if os.environ.get('DISTANT_SOUL_SET',world)!=world:continue
 mp=folder+'/L_DistantSoul_'+world;seqpath=folder+'/LS_DistantSoul_'+world;rigpath=seqpath+'Environment'
 if not E.does_asset_exist(mp):
  assert ed.load_level(base+'/'+level);assert u.EditorLoadingAndSavingUtils.save_map(UE.get_editor_world(),mp)
 assert ed.load_level(mp)
 for a in A.get_all_level_actors():
  if 'DSDuet' in map(str,a.tags):A.destroy_actor(a)
  elif isinstance(a,u.LevelSequenceActor):
   ps=a.playback_settings;ps.auto_play=False;a.set_editor_property('playback_settings',ps)
 found=actor_map()
 rig=get(rigpath) if E.does_asset_exist(rigpath) else E.duplicate_asset(base+'/Performance/'+old,rigpath)
 for t in list(rig.get_tracks()):
  if isinstance(t,(u.MovieSceneCameraCutTrack,u.MovieSceneAudioTrack)):rig.remove_track(t)
 for b in list(rig.get_bindings()):
  if str(b.get_name())=='CameraComponent' or (str(b.get_name()).startswith(('Shot ','Take '))):b.remove()
  elif str(b.get_name())==actor:
   for t in list(b.get_tracks()):
    if isinstance(t,u.MovieSceneSkeletalAnimationTrack):b.remove_track(t)
 rehome(rig,found);save(rig)
 seq=get(seqpath) if E.does_asset_exist(seqpath) else tools.create_asset(seqpath.split('/')[-1],folder,u.LevelSequence,u.LevelSequenceFactoryNew())
 for t in list(seq.get_tracks()):seq.remove_track(t)
 for b in list(seq.get_bindings()):b.remove()
 seq.set_display_rate(u.FrameRate(24,1));seq.set_playback_start(0);seq.set_playback_end(end)
 clip=get(folder+'/A_DistantSoul_'+who);speed=plan['speed'][who]
 sub=section(seq.add_track(u.MovieSceneSubTrack),0,end);sub.set_sequence(rig);sub.set_range(0,end);params=sub.parameters;params.time_scale=u.MovieSceneTimeWarpExtensions.make_time_warp(speed);sub.parameters=params
 a=found[actor];anim(seq,a,clip,0,end,speed);s=section(seq.add_track(u.MovieSceneAudioTrack),0,end);s.set_sound(get(folder.rsplit('/',1)[0]+'/SW_DistantSoul'))
 heads=[];gate=folder.rsplit('/',1)[0]+'/SM_DS_Threshold'
 if world=='Tunnel':
  tunnel_set(globals())
  for j,y in enumerate([1090,3760,5330,7370]):
   mesh('Relay winding '+str(j+1),(0,y,-4),gate,1.05 if j%2 else 1.21,(-6,12,-8,3)[j])
   lamp('Relay on ballast '+str(j+1),(90,y+90,238),(0,y,25),1470,(.44,.10,1.),630,96)
  vines=env+'Nightwood/Meshes/SM_NW_Vines_BlackFir1'
  for j,y in enumerate([3370,4145,4872,5350,5790,6310,6995]):
   mesh('Mycelium on the iron '+str(j+1),((-1 if j%2 else 1)*346,y,-22),vines,.72+.055*(j%3),j*57)
  keylight=lamp('Light from the other side',(-115,145,201),(0,0,149),290,(.82,.57,.72),460,102)
  keylight.light_component.set_editor_property('lighting_channels',u.LightingChannels(channel0=False,channel1=True,channel2=False))
  _,ch=add_transform(seq,keylight,0,end);rr=keylight.get_actor_rotation()
  for c,val in zip(ch[3:6],[rr.roll,rr.pitch,rr.yaw]):c.set_default(val)
  for f in [*range(0,end,8),end-1]:
   x,y,_=place(f)
   for c,val in zip(ch,[x-115,y+145,201]):key(c,f,val)
 else:
  # In the clearing duet she turns toward the man who was only a reflection.
  _,turn=add_transform(seq,a,0,end)
  forest_set(globals(),found)
  marks=[(0,0),(219,0),(225,16),(230,20),(239,16),(248,22),(254,14),(259,4),(262,0),(end/24+1,0)]
  for f in [*range(0,end,3),end-1]:
   px,py,pz,heading,_=lane(f);sec=f/24
   i=next(i for i in range(len(marks)-1) if marks[i][0]<=sec<=marks[i+1][0]);a0,w0=marks[i];a1,w1=marks[i+1]
   for c,val in zip(turn[:3],[px,py,pz]):key(c,f,val)
   key(turn[5],f,heading+w0+(w1-w0)*(sec-a0)/(a1-a0))
  turn[3].set_default(0.);turn[4].set_default(0.)
  # Give the faces one clean two-shot while the trailing bank keeps its drift.
  veil=found['Violet veil | face and shoulders']
  visibility=section(seq.add_possessable(veil).add_track(u.MovieSceneVisibilityTrack),0,end).get_all_channels()[0]
  visibility.set_default(True)
  for sec,value in [(0,True),(238.9,False),(248.1,True)]:visibility.add_key(u.FrameNumber(round(sec*24)),value)
  mesh('Relay in the water',(70,-499,-10),gate,1.18,13)
  lamp('Light from the drowned relay',(65,-435,210),(78,-505,-7),1660,(.28,.10,1.),780,148)
  mx,my,mz,_,_=lane(240*24)
  partner=spawn(u.SkeletalMeshActor,'Jay | beyond the threshold',(mx-109,my+10,mz));sc=partner.skeletal_mesh_component;sc.set_skeletal_mesh_asset(get('/Game/AetherMecha/Characters/Jay/ReferenceEdition/SK_Jay_Reference'))
  sc.set_editor_property('lighting_channels',u.LightingChannels(channel0=True,channel1=True,channel2=False));sc.set_editor_property('visibility_based_anim_tick_option',u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
  partner.set_actor_rotation(u.Rotator(0,0,-22),False);partner.set_actor_hidden_in_game(True)
  guest=get(folder+'/A_DistantSoul_ClearingJay');anim(seq,partner,guest,219*24,267*24,1.)
  vis=section(seq.add_possessable(partner).add_track(u.MovieSceneVisibilityTrack),0,end).get_all_channels()[0];vis.set_default(False)
  for when,v in [(0,False),(224.0,True),(262.9,False)]:vis.add_key(u.FrameNumber(round(when*24)),v)
  lamp('Soft return across Jay',(mx-239,my+155,mz+193),(mx-106,my+10,mz+144),258,(.94,.61,.48),380,115)
  lamp('Cool edge beyond the door',(mx-220,my-71,mz+184),(mx-103,my+9,mz+140),365,(.28,.5,1.),395,88)
  for f in range(0,end+16,8):
   pose=u.AnimPoseExtensions.get_anim_pose_at_time(clip,f*speed/24,u.AnimPoseEvaluationOptions())
   p=u.AnimPoseExtensions.get_bone_pose(pose,'J_Bip_C_Head',u.AnimPoseSpaces.WORLD).translation;heads.append((p.x,p.y,p.z))
 cameras(seq,world,heads)
 play=spawn(u.LevelSequenceActor,'Distant Soul | '+world);play.set_sequence(seq);ps=play.playback_settings;ps.auto_play=True;ps.hide_hud=True;ps.hide_player=True;play.set_editor_property('playback_settings',ps)
 save(seq);assert ed.save_current_level()
 actual=[str(b.get_name()) for b in seq.get_bindings() if not seq.locate_bound_objects(b,UE.get_editor_world())];assert not actual,actual
 print('DUET_SET_READY',world,len(plan[world]),len(rig.get_bindings()))
