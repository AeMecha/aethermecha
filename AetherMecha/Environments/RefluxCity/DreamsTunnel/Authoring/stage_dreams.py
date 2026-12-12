"""A continuous journey through the lower tram line, cut to the supplied song."""
from pathlib import Path
import json, math, random
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bisect import bisect_right
from feeder import supply, simplify, ease as smooth, beacons, battery_depth
from service_layout import vents,outlet,failed_bays
import unreal as u
from math import sin,cos,pi
s=Path(__file__).resolve().parents[1]/'Source'
B='/Game/AetherMecha/Environments/RefluxCity/DreamsTunnel';P=B+'/Performance'
map_path=B+'/L_DreamsTunnel'; seq_name='LS_JaysDreamsInReflux'
A=u.get_editor_subsystem(u.EditorActorSubsystem); ed=u.get_editor_subsystem(u.LevelEditorSubsystem)
E=u.EditorAssetLibrary; tools=u.AssetToolsHelpers.get_asset_tools()
V=u.Vector; R=u.Rotator
def load(p):
 a=u.load_asset(p);assert a,p
 return a
if E.does_asset_exist(map_path):
 assert ed.load_level(map_path)
 for a in A.get_all_level_actors():
  if 'DT_Song' in [str(k) for k in a.tags]:A.destroy_actor(a)
else:assert ed.new_level(map_path,False)
def spawn(cls,name,p,folder,rr=None):
 a=A.spawn_actor_from_class(cls,V(*p),rr or R());a.set_actor_label(name);a.set_folder_path(folder);a.tags=['DT_Song'];return a
def scenery(n,name,p=(0,0,0),folder='Lower line/Architecture',movable=False):
 a=spawn(u.StaticMeshActor,name,p,folder);c=a.static_mesh_component
 if movable:c.set_mobility(u.ComponentMobility.MOVABLE)
 c.set_static_mesh(load(B+'/Meshes/'+n))
 return a
for j in range(24):
 label=('Commercial concourse' if j<11 else 'Pumping hall' if j<16 else 'Condemned bore')+' | bay '+str(j+1).zfill(2)
 scenery('SM_DT_Bay_'+str(j).zfill(2),label)
scenery('SM_DT_Bulkhead','The sealed headrace')
for na in ('Pipeworks','CaveIn','GateLock','Tram','Seepage'):
 scenery('SM_DT_'+na,{'Pipeworks':'Condensate mains and inspection access','CaveIn':'Rockfall and buckled frames','GateLock':'Headworks | mechanical interlock','Tram':'Night tram | lower terminus','Seepage':'Leaking main pipe joints'}[na])
for j in range(1,9):
 scenery('SM_DT_Ballast'+str(j).zfill(2),'Ballast and partly buried paving | '+str(j))
scenery('SM_DT_ReliefSpouts','Pressure relief fittings')
for i,(side,y,z) in enumerate(vents):
 x,_,height=outlet(side,y,z);half=(146.,85.,103.)
 center=(100*x-side*half[0],100*y,100*height+half[2]-14.)
 a=spawn(u.StaticMeshActor,'Pressure bleed | '+str(i+1),center,'Lower line/Atmosphere')
 c=a.static_mesh_component;c.set_static_mesh(load('/Engine/BasicShapes/Cube'))
 a.set_actor_scale3d(V(*(v/50. for v in half)));a.set_actor_enable_collision(False)
 c.set_material(0,load(B+'/Materials/M_DT_PressureSteam'));c.set_cast_shadow(False)
 c.set_editor_property('visible_in_ray_tracing',False)
# Contiguous shallow volumes share world-space texture coordinates so the bank flows across bays.
for i in range(12):
 a=spawn(u.StaticMeshActor,'Ground fog | lower line %02d'%(i+1),(0,-2100+1000*i,50),'Lower line/Atmosphere')
 c=a.static_mesh_component;c.set_static_mesh(load('/Engine/BasicShapes/Cube'))
 a.set_actor_scale3d(V(10.8,10.,1.30));a.set_actor_enable_collision(False)
 c.set_material(0,load(B+'/Materials/M_DT_FloorInversion'));c.set_cast_shadow(False);c.set_editor_property('visible_in_ray_tracing',False)
spawn(u.PlayerStart,'Service entrance',(180,-900,120),'Performance')
f=json.loads((s/'fixtures.json').read_text())
palette={'Teal':(.11,.76,.93),'Rose':(.99,.12,.38),'Honey':(1.,.49,.17),'Ice':(.40,.64,.88),'RustLight':(.98,.22,.085)}
feeds=[]
def lamp(label,cls,pos,aim,power,col,rad,soft,shadow,vol,feed='mains'):
 if feed=='mains':power*=1.-smooth(1900.,4130.,pos[1])
 initial=power if feed in ('mains','hero') else 0.
 rr=u.MathLibrary.find_look_at_rotation(V(*pos),V(*aim))
 a=spawn(cls,label,pos,'Lower line/Lighting',rr);c=a.light_component;c.set_mobility(u.ComponentMobility.MOVABLE)
 c.set_editor_property('intensity_units',u.LightUnits.LUMENS);c.set_intensity(initial);feeds.append((a,power,feed))
 c.set_light_color(u.LinearColor(*col,1));c.set_editor_property('attenuation_radius',rad);c.set_cast_shadows(shadow);c.set_volumetric_scattering_intensity(vol)
 if cls==u.SpotLight:
  c.set_editor_property('inner_cone_angle',18.);c.set_editor_property('outer_cone_angle',40.);c.set_editor_property('source_radius',soft)
 if cls==u.PointLight:c.set_editor_property('source_radius',soft)
 if cls==u.RectLight:
  c.set_editor_property('source_width',soft);c.set_editor_property('source_height',soft*.72)
 return a
broken={}
for i,(pos,hue,energy,rad,kind,aim) in enumerate(f['lights']):
 pos=[x*100 for x in pos];aim=[x*100 for x in aim]
 if kind=='point':aim=[pos[0]*.7,pos[1],100.]
 practical=lamp('Circuit %02d | %s'%(i+1,hue),u.SpotLight if kind=='spot' else u.PointLight,pos,aim,energy,palette[hue],rad*100,12 if kind=='spot' else 24,kind=='spot',.66 if kind=='spot' else .28)
 bay=math.floor(pos[1]/520.)
 if kind=='spot' and pos[2]>580 and bay in failed_bays:broken[bay]=(practical,energy)
assert set(broken)==set(failed_bays),broken
# Raking side light separates flaking concrete and brick fragments on the dead line.
for idx,y in enumerate([3250,4670,5760,6830,7640,8640,9350]):
 side=(-1 if idx%2 else 1)
 lamp('Sump spill '+str(idx),u.RectLight,(side*420,y,275),(side*268,y+360,24),410 if idx<4 else 305,(.22,.44,.56),715,86,False,.27)
for j,y in enumerate(range(-1800,9550,575)):
 side=(-1 if j%2 else 1);cold=y>3000
 lamp('Reflected light on vault '+str(j),u.PointLight,(side*258,y,380),(0,y,670),2000 if not cold else 1510,(.39,.69,.72) if j%3 else (.80,.55,.34),860,44,False,.12)
 if j%2==0:
  lamp('Lining rake '+str(j),u.SpotLight,(-side*355,y+80,310),(side*355,y+260,577),3250,(.34,.58,.72) if cold else (.77,.55,.40),1540,11,True,.61)
lamp('Station canopy light',u.SpotLight,(-115,-2140,530),(-54,-2540,160),7100,(.53,.67,.72),1100,28,True,.44)
for xx in [-192,94]:
 lamp('Tram headlamp',u.SpotLight,(xx,-2516,159),(xx,-1790,27),980,(.97,.56,.23),1100,12,True,.72)
lamp('Low amber work light',u.PointLight,(370,8300,90),(180,8190,85),1290,(.96,.42,.13),660,22,False,.25)
lamp('Light behind broken crown',u.PointLight,(-343,7240,446),(0,7200,120),1950,(.31,.59,.83),880,22,False,.45)
lamp('Inspection light on the gate',u.SpotLight,(-240,9040,495),(0,9310,260),4100,(.77,.45,.24),780,16,True,.9)
for i,(metres,side,z) in enumerate(beacons):
 y=metres*100
 a=scenery('SM_DT_EmergencyCage','Battery beacon | %02d'%(i+1),(side*464,y,z),'Lower line/Emergency circuit')
 a.set_actor_rotation(R(0,0,0 if side>0 else 180),False)
 power=(1960 if i%3 else 1530)*battery_depth(y)
 lamp('Battery pool | %02d'%(i+1),u.PointLight,(side*430,y,z),(0,y,30),power,(1.,.002,.0006),930,14,True,.85,'battery')
for label,pos,aim,power,color in [('Concourse bounce',(20,200,440),(150,0,15),.22,(.34,.44,.53)),('Old iron bounce',(-180,0,200),(340,240,250),.13,(.44,.36,.31))]:
 a=spawn(u.DirectionalLight,label,pos,'Lower line/Lighting',u.MathLibrary.find_look_at_rotation(V(*pos),V(*aim)));light=a.light_component;feeds.append((a,power,'hero'))
 light.set_mobility(u.ComponentMobility.MOVABLE);light.set_cast_shadows(False);light.set_intensity(power);light.set_light_color(u.LinearColor(*color,1));light.set_volumetric_scattering_intensity(0.)
fog=spawn(u.ExponentialHeightFog,'Suspended dust and pump mist',(0,0,-40),'Lower line/Atmosphere').component
for k,val in [('enable_volumetric_fog',True),('volumetric_fog_distance',5000.),('fog_density',.026),('fog_height_falloff',.26),('fog_inscattering_luminance',u.LinearColor(0.,0.,0.,1)),('start_distance',87.),('fog_max_opacity',.70)]:
 fog.set_editor_property(k,val)
post=spawn(u.PostProcessVolume,'Underground night exposure',(0,0,0),'Lower line/Lighting');post.set_editor_property('unbound',True);settings=post.get_editor_property('settings')
for k,val in [('dynamic_global_illumination_method',u.DynamicGlobalIlluminationMethod.NONE),('reflection_method',u.ReflectionMethod.NONE),('auto_exposure_min_brightness',3.45),('auto_exposure_max_brightness',3.45),('auto_exposure_bias',0.),('bloom_intensity',.64),('vignette_intensity',.26),('motion_blur_amount',.16),('ambient_occlusion_intensity',.9)]:
 settings.set_editor_property('override_'+k,True);settings.set_editor_property(k,val)
post.set_editor_property('settings',settings)
tim=json.loads((s/'timing.json').read_text());journey=json.loads((s/'journey.json').read_text());end=math.ceil(24*tim['duration'])
seq_path=P+'/'+seq_name
seq=E.load_asset(seq_path) if E.does_asset_exist(seq_path) else tools.create_asset(seq_name,P,u.LevelSequence,u.LevelSequenceFactoryNew())
for track in list(seq.get_tracks()):seq.remove_track(track)
for b in list(seq.get_bindings()):b.remove()
seq.set_display_rate(u.FrameRate(24,1));seq.set_playback_start(0);seq.set_playback_end(end)
def track(a,start=0,stop=end,b=None):
 b=b or seq.add_possessable(a);sec=b.add_track(u.MovieScene3DTransformTrack).add_section();sec.set_range(start,stop)
 ch=sec.get_all_channels();r=a.get_actor_rotation();p=a.get_actor_location();sc=a.get_actor_scale3d()
 for k,val in zip(ch,(p.x,p.y,p.z,r.roll,r.pitch,r.yaw,sc.x,sc.y,sc.z)):k.set_default(val)
 return b,ch
def key(ch,f,v):ch.add_key(u.FrameNumber(int(f)),float(v),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
# Native scalar keys drive the light and tube emission on exactly the same frames.
mpc_track=seq.add_track(u.MovieSceneMaterialParameterCollectionTrack)
mpc_track.set_editor_property('mpc',load(B+'/Materials/MPC_DT_CeilingCircuits'))
mpc_section=mpc_track.add_section();mpc_section.set_range(0,end)
tick=seq.get_tick_resolution();rate=tick.numerator/tick.denominator/24.
individual={}
for bay,(practical,power) in broken.items():
 rnd=random.Random(621+bay);events={0:1.,end-1:1.};starts=[]
 frame=rnd.randint(24,125)
 while frame<end-55:
  starts.append(frame);frame+=rnd.randint(163,439)
 if bay==9:starts.extend([round(232.7*24),round(234.3*24)])
 for frame in sorted(starts):
  for offset,level in [(-1,1.),(0,.036),(3,.036),(4,.65),(7,.85),(8,.055),(12,.055),(14,.61),(18,.85),(23,1.)]:
   events[frame+offset]=level
 individual[practical]=(sorted(events),events)
 for frame,value in sorted(events.items()):
  mpc_section.add_scalar_parameter_key('Bay'+str(bay+5).zfill(2),u.FrameNumber(round(frame*rate)),value,u.MovieSceneKeyInterpolation.LINEAR)
seq.add_track(u.MovieSceneAudioTrack)
audio=seq.get_tracks()[-1].add_section();audio.set_sound(load(P+'/SW_JaysDreamsInReflux'));audio.set_range(0,end)
# The camera, performer and eye light share the same measured walking distance.
jay=spawn(u.SkeletalMeshActor,'Jay | lower line',(0,0,0),'Performance');comp=jay.skeletal_mesh_component
comp.set_mobility(u.ComponentMobility.MOVABLE);comp.set_skeletal_mesh_asset(load('/Game/AetherMecha/Characters/Jay/ReferenceEdition/SK_Jay_Reference'))
comp.set_editor_property('lighting_channels',u.LightingChannels(channel0=True,channel1=True,channel2=False))
comp.set_editor_property('visibility_based_anim_tick_option',u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
anim=load(P+'/A_Jay_DreamsInReflux');comp.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE);comp.set_animation(anim)
binding,ch=track(jay);st=binding.add_track(u.MovieSceneSkeletalAnimationTrack).add_section();st.set_range(0,end);par=st.params;par.animation=anim;st.params=par
def place(frame):
 frame=max(0,min(end,int(frame)));y=journey['y'][frame]
 return (28*sin(y/1775.)+10*sin(y/714.),y,0.)
followers=[(ch,(0,0,0))]
for label,pos,aim,power,tint,soft in [('Warm reflected key',(-115,145,209),(0,0,143),314,(1.,.76,.60),93),('Transit eye light',(60,144,156),(0,0,150),112,(.56,.79,.91),75),('Cold shoulder edge',(94,-120,208),(0,0,134),374,(.27,.64,.89),78)]:
 a=lamp(label,u.RectLight,pos,aim,power,tint,440,soft,False,0.,'hero')
 a.light_component.set_editor_property('lighting_channels',u.LightingChannels(channel0=False,channel1=True,channel2=False))
 _,ch=track(a);followers.append((ch,pos))
for label,pos,aim,power,feed in [
 ('Red spill on Jay',(-92,119,178),(0,0,148),510.,'spill'),
 ('Red rim on work jacket',(92,-87,184),(0,0,136),208.,'spill'),
 ('Last reflection across cheek',(84,41,165),(4,3,158.4),2.65,'cheek')]:
 narrow=feed=='cheek'
 a=lamp(label,u.SpotLight if narrow else u.RectLight,pos,aim,power,(1.,.002,.0005),205 if narrow else 380,3 if narrow else 70,False,0.,feed)
 c=a.light_component;c.set_editor_property('lighting_channels',u.LightingChannels(channel0=False,channel1=True,channel2=False))
 if narrow:c.set_editor_property('inner_cone_angle',2.1);c.set_editor_property('outer_cone_angle',5.2)
 _,ch=track(a);followers.append((ch,pos))
 if narrow:cheek_ch=ch
# Light that the adapted eye perceives, confined to the final first-person cut.
for label,pos,aim,power,radius,soft in [
 ('Vault grazed by the vent',(-338,8960,505),(-85,9275,209),16700,1430,54),
 ('Pale return on the pump',(-248,8595,201),(380,8640,168),6900,1040,76),
 ('Spill along the ballast',(290,9060,62),(-200,8480,36),5600,1070,49),
 ('Light on the sealed mechanism',(250,9110,333),(40,9270,271),13600,840,43)]:
 a=lamp(label,u.RectLight,pos,aim,power*.21,(.82,.88,1.),radius,soft,True,.21,'vision')
# Place the cut first, then raise the revealed detail over the next second.
def nearest(t):return t if t>tim['beats'][-1] else min(tim['beats'],key=lambda x:abs(x-t))
noir_frame=round(24*nearest(356.0))
def scotopic(frame):return smooth(noir_frame,noir_frame+39,frame)
# Exactly the same power envelope governs the practicals, their reflected emission and the atmosphere.
line_frames,levels=supply(journey['y'])
mpc_track=seq.add_track(u.MovieSceneMaterialParameterCollectionTrack)
mpc_track.set_editor_property('mpc',load(B+'/Materials/MPC_DT_LinePower'))
line_section=mpc_track.add_section();line_section.set_range(0,end)
for i,n in enumerate(('Mains','Emergency')):
 for frame,value in simplify(line_frames,[levels(f)[i] for f in line_frames]):
  line_section.add_scalar_parameter_key(n,u.FrameNumber(round(frame*rate)),value,u.MovieSceneKeyInterpolation.LINEAR)
for frame in [0,noir_frame,*range(noir_frame+2,noir_frame+39,2),noir_frame+39,end]:
 line_section.add_scalar_parameter_key('NoirSight',u.FrameNumber(round(frame*rate)),scotopic(frame),u.MovieSceneKeyInterpolation.LINEAR)
for a,power,feed in feeds:
 b=seq.add_possessable(a);component=seq.add_possessable(a.light_component);component.set_parent(b)
 intensity=component.add_track(u.MovieSceneFloatTrack);intensity.set_property_name_and_path('Intensity','Intensity')
 sec=intensity.add_section();sec.set_range(0,end);channel=sec.get_all_channels()[0]
 frames=([0,noir_frame,*range(noir_frame+2,noir_frame+39,2),noir_frame+39,end] if feed=='vision' else line_frames);local=individual.get(a)
 if local and power>0:frames=sorted(set(frames).union(local[0]))
 values=[]
 for frame in frames:
  grid,battery,spill,cheek=levels(frame)
  fraction={'mains':grid,'hero':grid,'battery':battery,'spill':spill*(1.-smooth(.78,.955,journey['y'][frame]/journey['y'][-1])),'cheek':cheek,'vision':scotopic(frame)}[feed]
  if local and fraction>0 and power>0:
   localframes,events=local;j=max(0,bisect_right(localframes,frame)-1);left=localframes[j];right=localframes[min(j+1,len(localframes)-1)]
   fraction*=events[left]+(events[right]-events[left])*(frame-left)/max(1,right-left)
  values.append(power*fraction)
 for frame,value in simplify(frames,values,max(.00001,power*.0006)):key(channel,frame,value)
for fno in [*range(0,end,4),end]:
 p=place(fno)
 hx,hy,hz=journey['head'][fno]
 for ch,off in followers:
  for k in (0,1):key(ch[k],fno,p[k]+off[k]+((hx,hy)[k]*.75 if ch is cheek_ch else 0))
  if ch is cheek_ch:key(ch[2],fno,off[2]+.83*(hz-156.))
for i,loc in enumerate(f['fans']):
 a=scenery('SM_DT_ServiceRotor','Air return | cast impeller '+str(i+1),(math.copysign(473.,loc[0]),loc[1]*100.,loc[2]*100.),'Lower line/Moving plant',True)
 _,ch=track(a); speed=(108 if loc[1]<31 else 78 if loc[1]<58 else (26 if i%2 else 44))
 for frame in [*range(0,end,24),end]:key(ch[3],frame,speed*frame/24+17*i)
# Camera design. Numbers are nominal seconds, resolved to the measured percussion grid.
cues=[(0,'marquee'),(6,'follow'),(13,'low'),(18,'verse'),(26,'three'),(35,'portrait'),(43,'shop'),(49,'tracking'),(56,'face'),(61.3,'refrain'),(65,'wide'),(74,'three'),(81,'tram'),(84.4,'tracking'),(91.6,'boots'),(93.2,'three'),(96,'profile'),(106,'face'),(116,'overhead'),(124,'arches'),(132,'three'),(137,'echo'),(144,'portrait'),(153,'fan'),(160,'tracking'),(169,'verse'),(178,'refrain'),(187,'wide'),(196,'plant'),(199.6,'steam'),(206,'three'),(217,'follow'),(226,'profile'),(232,'battery'),(235,'sign'),(242,'tracking'),(250,'portrait'),(261,'water'),(268,'refrain'),(278,'wide'),(288,'three'),(298,'portrait'),(309,'fall'),(317,'verse'),(326,'shoulder'),(333,'face'),(344,'near'),(352,'last'),(356.0,'noir')]
frames=[0]+[round(24*nearest(t)) for t,_ in cues[1:]]+[end]
cuts=seq.add_track(u.MovieSceneCameraCutTrack)
# radius, horizontal front azimuth, camera elevation, target elevation, focal length
looks={
 'verse':(236,192,-17,7,151,146,145,51),'portrait':(185,155,23,6,156,161,155,57),
 'face':(154,139,-12,1,157,160,157,62),'three':(327,268,28,42,144,136,126,46),'refrain':(317,268,-23,4,148,138,126,41),
 'wide':(590,490,-21,-7,204,168,99,33),'low':(456,365,-24,-10,31,56,86,34),
 'tracking':(278,230,-35,-16,118,146,126,43),'profile':(204,179,58,42,159,149,146,48),
 'follow':(612,482,160,170,163,194,117,31),'overhead':(515,447,145,160,330,265,100,34),
 'boots':(231,200,33,56,22,36,43,42),'shoulder':(246,218,66,53,150,153,145,46),'near':(182,150,34,16,149,152,153,54),'last':(148,114,12,-5,154,158,157,59)}
shotlog=[]
for i,(_,kind) in enumerate(cues):
 beg,fin=frames[i:i+2]
 cam=spawn(u.CineCameraActor,'Shot %02d | %s'%(i+1,kind),(0,0,0),'Performance/Cameras')
 cc=cam.get_cine_camera_component();film=cc.filmback;film.sensor_width=36;film.sensor_height=15.1875;cc.filmback=film
 focal=29 if kind=='noir' else looks.get(kind,(0,)*7+(38,))[7];cc.current_focal_length=focal
 cc.current_aperture=4.8 if kind in ('face','portrait','verse','profile','echo','last','near') else 6.3
 if kind=='noir':
  pp=cc.get_editor_property('post_process_settings')
  for k,value in [('color_saturation',u.Vector4(1.,1.,1.,0.)),('color_contrast',u.Vector4(1.,1.,1.,1.09)),('vignette_intensity',.34),('film_grain_intensity',.19),('bloom_intensity',.28)]:
   pp.set_editor_property('override_'+k,True);pp.set_editor_property(k,value)
  cc.set_editor_property('post_process_settings',pp);cc.set_editor_property('post_process_blend_weight',1.)
 fs=cc.focus_settings;fs.focus_method=u.CameraFocusMethod.MANUAL;fs.manual_focus_distance=220.;cc.focus_settings=fs
 b,ch=track(cam,beg,fin);cut=cuts.add_section();cut.set_range(beg,fin);cut.set_camera_binding_id(seq.get_binding_id(b))
 cb=seq.add_possessable(cc);cb.set_parent(b);ft=cb.add_track(u.MovieSceneFloatTrack);ft.set_property_name_and_path('ManualFocusDistance','FocusSettings.ManualFocusDistance');sec=ft.add_section();sec.set_range(beg,fin);focus=sec.get_all_channels()[0]
 mid=(beg+fin)//2;xx,yy,_=place(mid);prev=None
 for frame in sorted(set([*range(beg,fin,5),fin-1])):
  v=(frame-beg)/max(1,fin-1-beg);ease=v*v*(3-2*v);x,y,_=place(frame);zhead=journey['head'][frame][2];hx,hy=journey['head'][frame][:2]
  if kind in looks:
   r0,r1,a0,a1,z0,z1,h,_=looks[kind]; a=math.radians((a0+(a1-a0)*ease)*(1 if i%4 in [0,3] or kind in ('follow','last','overhead') else -1))
   r=r0+(r1-r0)*ease
   loc=V(x+sin(a)*r,y+cos(a)*r,z0+(z1-z0)*ease)
   close=kind in ('face','portrait','verse','profile','last','near'); aim=V(x+(hx*.75 if close else 7*sin(i*1.7)),y+(hy+3 if close else 3),h+(.70 if close else .18)*(zhead-156))
   if kind=='last':aim.x+=3.+2.*ease
  elif kind=='noir':
   # Eye height follows Jay's performance; the gaze lifts from the visible ground to the lock.
   loc=V(x+hx,y+hy+21,5.+zhead)
   aim=V(335-303*ease,y+465+321*ease,129+116*ease+3*sin(v*2*pi))
  elif kind=='marquee':
   loc=V(-133+71*ease,-435+254*ease,285+39*ease);aim=V(-69+39*ease,272,418-31*ease)
  elif kind=='tram':
   loc=V(102-74*ease,-1750-169*ease,127+28*ease);aim=V(-56,-2530,207+29*ease)
  elif kind=='arches':
   loc=V(235-116*ease,y-445+38*ease,73+35*ease);aim=V(-87,y+345,333-30*ease)
  elif kind=='steam':
   loc=V(17+64*ease,4980+83*ease,160+10*ease);aim=V(247-29*ease,5250,277+23*ease)
  elif kind=='battery':
   loc=V(-158-52*ease,4730+45*ease,143+16*ease);aim=V(-460,4940,252)
  elif kind=='plant':
   loc=V(-210+60*ease,4860+72*ease,97+27*ease);aim=V(307,5100+95*ease,288+47*ease)
  elif kind=='fall':
   loc=V(-86-54*ease,6700+113*ease,72+47*ease);aim=V(-205+76*ease,7260,244-28*ease)
  elif kind=='rift':
   loc=V(83-41*ease,7790+95*ease,48+24*ease);aim=V(335,8250,132+51*ease)
  elif kind=='shop':
   loc=V(-116-67*ease,1635-72*ease,173+22*ease);aim=V(-476,1813+8*ease,254+29*ease)
  elif kind=='fan':
   fp=min(f['fans'],key=lambda p:abs(p[1]*100-yy));side=1 if fp[0]>0 else -1
   cy=fp[1]*100;loc=V(side*(176+62*ease),cy-137+68*ease,112+38*ease);aim=V(side*480,cy,209+8*ease)
  elif kind=='echo':
   loc=V(-154-111*ease,2850-95+66*ease,160+9*ease);aim=V(-440,2860,175)
  elif kind=='sign':
   loc=V(164-52*ease,5003+74*ease,242+30*ease);aim=V(63,5450,404-27*ease)
  elif kind=='water':
   loc=V(298-55*ease,5920+102*ease,21+12*ease);aim=V(183-60*ease,6160+87*ease,4+34*ease)
  elif kind=='gate':
   loc=V(-168+69*ease,8410+153*ease,125+52*ease);aim=V(15-15*ease,9300,268+20*ease)
  rr=u.MathLibrary.find_look_at_rotation(loc,aim); yaw=rr.yaw if prev is None else prev+math.remainder(rr.yaw-prev,360.);prev=yaw
  for k,val in enumerate((loc.x,loc.y,loc.z,0.,rr.pitch,yaw)):key(ch[k],frame,val)
  key(focus,frame,(loc-aim).length())
  if frame==beg:cam.set_actor_location_and_rotation(loc,rr,False,True)
 shotlog.append([beg,fin,kind])
play=spawn(u.LevelSequenceActor,'Jay’s Dreams in Reflux | play',(0,0,0),'Performance');play.set_sequence(seq)
ps=play.get_editor_property('playback_settings');ps.set_editor_property('auto_play',True);ps.set_editor_property('hide_hud',True);ps.set_editor_property('hide_player',True);play.set_editor_property('playback_settings',ps)
assert E.save_loaded_asset(seq,False);assert ed.save_current_level()
(s/'cuts.json').write_text(json.dumps(shotlog))
print('DREAMS_STAGED',len(shotlog),end,'frames',len(A.get_all_level_actors()),'actors')
