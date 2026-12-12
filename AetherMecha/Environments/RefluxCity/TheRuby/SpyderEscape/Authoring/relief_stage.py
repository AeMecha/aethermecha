"""Stage the civilian breach and defense of Lock Nine in both of the film's native levels."""
from pathlib import Path
import os,sys,math,json,gzip
import unreal as u
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
from relief_cues import *
from runner_exchange_gait import exchange_leg,exchange_height
from relief_breach_stage import attack,clear_lane,breach_camera,lights as breach_lights
from relief_vroid_cast import RESIDENT,evac_mesh
from relief_crowd_roles import roles,cast_mesh,cast_take
from relief_traffic import GROUND,WALL,BURN,wall
from relief_descent import END,OFFSETS
from relief_blocking import path_table,gait_sections,feeding
from relief_arc_breakup import stage as burn_creature
B='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape';D=B+'/Relief';E=u.EditorAssetLibrary;A=u.get_editor_subsystem(u.EditorActorSubsystem);L=u.get_editor_subsystem(u.LevelEditorSubsystem);T=u.AssetToolsHelpers.get_asset_tools();V=u.Vector
club='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime';S=here.parent/'Source';local=S/'Relief';tag='PumpExchangeLine'
def load(p):
 a=E.load_asset(p);assert a,p;return a
def key(c,f,v):c.add_key(u.FrameNumber(int(f)),float(v),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
def ang(a,b):return a+(b-a+180)%360-180
def stage(onset):
 mp=club+'/L_TheRuby_SensualPrime' if onset else B+'/L_Reflux_PumpExchange'
 if E.does_asset_exist(mp):assert L.load_level(mp)
 else:assert L.new_level(mp,False)
 for ob in A.get_all_level_actors():
  if tag in map(str,ob.tags):A.destroy_actor(ob)
 base_name='LS_Reflux_HoldLine';suffix='_OnSet' if onset else '';name=base_name+'_Performance'+suffix;path=B+'/Edit/'+name
 seq=load(path) if E.does_asset_exist(path) else T.create_asset(name,B+'/Edit',u.LevelSequence,u.LevelSequenceFactoryNew())
 for tr in list(seq.get_tracks()):seq.remove_track(tr)
 for b in list(seq.get_bindings()):b.remove()
 seq.delete_marked_frames();seq.set_display_rate(u.FrameRate(24,1));seq.set_playback_start(0);seq.set_playback_end(TOTAL);seq.set_work_range_end(TOTAL/24)
 def spawn(cl,n,pos=(0,0,0)):
  a=A.spawn_actor_from_class(cl,V(*pos));a.set_actor_label(n);a.tags=[tag];a.set_folder_path('Lock Nine');a.root_component.set_mobility(u.ComponentMobility.MOVABLE);a.set_actor_enable_collision(False);return a
 def attach(o,par):
  r=u.AttachmentRule.KEEP_RELATIVE;o.attach_to_actor(par,'',r,r,r,False)
 def mesh(n,asset,pos=(0,0,0),material=None):
  o=spawn(u.StaticMeshActor,n,pos);c=o.static_mesh_component;c.set_static_mesh(load(asset))
  if material:c.set_material(0,load(material))
  if asset.rsplit('/',1)[-1] in ('SM_Line_RotaryForearm','SM_Line_ArcForearm','SM_Rail_Rotor'):
   for index,sl in enumerate(c.static_mesh.static_materials):
    name=str(sl.material_slot_name).split('.')[0]
    if name in ('Charge','Iris','Lens','Laser'):continue
    finish='BlackEnamel' if name in ('Porcelain','Graphite','Carbon','Rubber') else 'OxideBlack'
    c.set_material(index,load(D+'/M_Rail_'+finish))
  return o
 def rotate(o,roll=0,pitch=0,yaw=0):o.set_actor_rotation(u.Rotator(roll=roll,pitch=pitch,yaw=yaw),False)
 def mainxf(o,lo=0,hi=N):
  b=seq.add_possessable(o);s=b.add_track(u.MovieScene3DTransformTrack).add_section();s.set_range(lo,TOTAL if hi==N else hi);ch=s.get_all_channels()
  tx=o.root_component.get_relative_transform();r=tx.rotation.rotator()
  for c,val in zip(ch,(*tx.translation.to_tuple(),r.roll,r.pitch,r.yaw,*tx.scale3d.to_tuple())):c.set_default(val)
  return b,ch
 def sample(o,fn,step=4,lo=0,hi=N):
  b,ch=mainxf(o,lo,hi);last=None
  for f in sorted({*range(lo,hi,step),hi-1}):
   row=list(fn(f/24))
   if last:
    for j in range(3,min(6,len(row))):row[j]=ang(last[j],row[j])
   for c,v in zip(ch,row):key(c,f,v)
   if f==lo:
    tr=u.Transform();tr.translation=V(*row[:3]);tr.rotation=u.Rotator(roll=row[3],pitch=row[4],yaw=row[5]).quaternion() if len(row)>=6 else o.get_actor_rotation().quaternion();tr.scale3d=V(*row[6:9]) if len(row)>=9 else o.get_actor_scale3d();o.set_actor_relative_transform(tr,False,False)
   last=row
  return b
 def light(n,p,col,power,rad,spot=None):
  o=spawn(u.SpotLight if spot else u.PointLight,n,p);c=o.light_component;c.set_editor_property('intensity_units',u.LightUnits.LUMENS);c.set_intensity(power);c.set_light_color(u.LinearColor(*col,1));c.set_editor_property('attenuation_radius',rad);c.set_editor_property('source_radius',16.);c.set_cast_shadows(bool(spot));c.set_volumetric_scattering_intensity(.67 if spot else .27)
  if spot:
   r=u.MathLibrary.find_look_at_rotation(V(*p),V(*spot));o.set_actor_rotation(r,False);c.set_editor_property('inner_cone_angle',16.);c.set_editor_property('outer_cone_angle',37.)
  return o
 def intensity(o,events):
  b=seq.add_possessable(o);c=seq.add_possessable(o.light_component);c.set_parent(b);tr=c.add_track(u.MovieSceneFloatTrack);tr.set_property_name_and_path('Intensity','Intensity');s=tr.add_section();s.set_range(0,TOTAL);ch=s.get_all_channels()[0];ch.set_default(0.)
  for f,v in sorted(dict(events).items()):key(ch,f,v)
 def skel(label,path,pos):
  o=spawn(u.SkeletalMeshActor,label,pos);c=o.skeletal_mesh_component;c.set_skeletal_mesh_asset(load(path));c.set_forced_lod(1);c.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE);return o
 def anim(b,o,items):
  tr=b.add_track(u.MovieSceneSkeletalAnimationTrack)
  for lo,hi,a in items:
   a=load(a);s=tr.add_section();s.set_range(lo,hi);pr=s.params;pr.animation=a;s.params=pr
   if lo==0:o.skeletal_mesh_component.set_animation(a)
 def hold_pose(binding,path):
  # Preserve the last performed stance on surviving extras during the extension.
  track=binding.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0]
  section=track.add_section();section.set_range(N,TOTAL);pr=section.params;pr.animation=load(path)
  rate=seq.get_tick_resolution();pr.start_frame_offset=u.FrameNumber(round(706*rate.numerator/(24*rate.denominator)))
  section.params=pr
 def visible(binding,changes):
  sec=binding.add_track(u.MovieSceneVisibilityTrack).add_section();sec.set_range(0,TOTAL);ch=sec.get_all_channels()[0];ch.set_default(changes[0][1])
  for f,value in changes:ch.add_key(u.FrameNumber(f),value)
 def cache(label,asset,par,i,obs=False,switch=None,enter=False):
  ob=spawn(u.GeometryCacheActor,label);c=ob.get_geometry_cache_component();gc=load(asset);c.set_geometry_cache(gc);c.set_cast_shadow(False);attach(ob,par)
  if obs:c.set_lighting_channels(False,True,False)
  b=seq.add_possessable(ob);tr=b.add_track(u.MovieSceneGeometryCacheTrack)
  tick=seq.get_tick_resolution();ticks=tick.numerator/(tick.denominator*24)
  def clip(lo,hi,rate=1.,phase=0.):
   s=tr.add_section();s.set_range(lo,hi);p=s.params;p.geometry_cache_asset=gc;p.play_rate=rate;p.first_loop_start_frame_offset=u.FrameNumber(round(phase*ticks));s.params=p
  if i>=GROUND:
   offset=OFFSETS[i-GROUND];handoff=END-offset;climbing='/GC_RailClimb_' in asset
   visible(b,[(0,climbing),(handoff,not climbing)]);clip(-offset if climbing else handoff,handoff if climbing else N,1. if climbing else 108/235)
  elif enter:
   end=feeding(i,0)[1] if i in FEEDERS else min(switch+96,N) if i==6 else N
   visible(b,[(0,False),(switch,True)]+([(end,False)] if end<N else []));clip(switch,end)
  else:
   end=switch if switch is not None else N
   if switch is not None:visible(b,[(0,True),(end,False)])
   for lo,hi,phase,rate in gait[i]:clip(lo,hi,rate,phase)
 def text_sign(msg,p,yaw,size,mat):
  ob=spawn(u.TextRenderActor,msg,p);cc=ob.text_render;cc.set_text(msg);cc.set_world_size(size);cc.set_horizontal_alignment(u.HorizTextAligment.EHTA_CENTER);rotate(ob,yaw=yaw)
  cc.set_text_render_color(u.Color(235,174,112,255))
 # A decayed exchange between the bore and the habs.
 mesh('Lock Nine | service market',D+'/SM_Line_Exchange');mesh('Lock Nine | standing water',D+'/SM_Line_Spill')
 text_sign('LOCK   09',(-8,2747,566),-90,63,'Warm');text_sign('PUMP  EXCHANGE',(-895,-448,226),0,19,'Warm')
 gate=mesh('Lock Nine | evacuation shutter',D+'/SM_Line_Shutter');sample(gate,lambda t:(0,2793,490*(1-ramp(t,25.28,27.22))-4,0,0,0),4)
 for x,y in [(-774,-470),(-780,10),(-753,-940),(797,-255),(842,395),(738,1025),(-820,754),(784,2000),(-813,1543),(-595,2384)]:
  bank=light('Market pool | '+str((x,y)),(x,y,320),(1,.48,.18) if x<0 else (.32,.64,.79),1020 if y<500 else 720,640)
  if y<1600:
   cut=43+round((y+940)*.067)+(8 if x<0 else 0);power=1020 if y<500 else 720
   intensity(bank,[(0,power),(cut-2,power),(cut,power*.12),(cut+2,power*.46),(cut+5,0),(719,0)])
 for x,y in [(0,-1340),(-208,160),(191,827),(-91,1650),(66,2493)]:
  fixture=light('Vault reflected light '+str(y),(x,y,540),(.29,.48,.59),1600,925,(x+23,y-90,0))
  if y<1000:
   f=54+round((y+1340)*.037);intensity(fixture,[(0,1600),(f-2,1600),(f+5,55),(719,55)])
 # Low practical strips make the failure visible in the reaction and the wide.
 for j,(x,y,h,cut) in enumerate([(879,-753,220,36),(922,-514,267,48),(-892,-401,227,73),(-813,-100,239,92),(698,480,273,118)]):
  hood=mesh('Breaker bank %d | enamel housing'%j,'/Engine/BasicShapes/Cube',(x,y,h),D+'/M_Arc_Carbon');hood.set_actor_scale3d(V(.13,.92,.15))
  face=mesh('Breaker bank %d | opal lens'%j,'/Engine/BasicShapes/Cube',(x-(8 if x>0 else -8),y,h),D+'/M_Line_Warm');face.set_actor_scale3d(V(.023,.72,.055))
  b=seq.add_possessable(face);visible(b,[(0,True),(cut,False),(cut+2,True),(cut+4,False)])
  spill=light('Breaker bank %d | local spill'%j,(x-(20 if x>0 else -20),y,h),(1,.38,.12),320,445)
  intensity(spill,[(0,320),(cut-1,320),(cut,8),(cut+2,172),(cut+4,0),(719,0)])
 light('Ceiling scrape | light across the listener',(832,-607,198),(.34,.53,.67),95,285,(710,-692,140))
 light('Ceiling scrape | spill under the return duct',(630,-1184,419),(.23,.43,.54),820,640,(357,-1391,207))
 light('Face across the stall',(-448,-326,199),(1,.57,.31),480,400,(-708,-476,131))
 light('Exit sign spill',(32,2610,337),(.25,.87,1),820,890,(0,1900,96))
 light('Shutter | light under the descending door',(-205,2518,247),(.35,.63,.85),1980,600,(0,2790,156))
 for x,y,_ in TROOPS:
  light('Rail bounce '+str(x),(x+32,y-156,159),(.27,.48,.61),210,315)
 for i,(x,y) in enumerate(MECH):
  light('EX47 | wet armor edge '+str(i),(x+204,y-225,349),(.70,.047,.024),1090,737,(x,y,239))
  light('EX47 | sodium quarter '+str(i),(x-191,y+119,389),(.21,.29,.36),306,575,(x,y,248))
  inside=light('EX47 | red cockpit '+str(i),(x+22,y-33,299),(1,.012,.005),74,142);inside.light_component.set_cast_shadows(False)
  for xo in [-101,101]:light('EX47 | rescue lamp '+str((i,xo)),(x+xo,y-52,378),(.91,.036,.015),1170,1180,(x+xo*.34,y-860,28))
 fog=spawn(u.ExponentialHeightFog,'Lock Nine | damp air',(0,0,14));fc=fog.component
 for k,v in [('enable_volumetric_fog',True),('volumetric_fog_distance',5500.),('fog_density',.031),('fog_height_falloff',.37),('fog_inscattering_luminance',u.LinearColor(.0018,.003,.004,1))]:fc.set_editor_property(k,v)
 if onset:fc.set_visibility(False)
 from relief_shelter import build as dress_refuge
 dress_refuge(dict(globals(),**locals()))
 # A crate and its tins are knocked off the counter as the lead creature passes.
 for i in range(7):
  ob=mesh('Canteen | loose ration tin '+str(i),'/Engine/BasicShapes/Cylinder',material=B+'/Set/M_Runner_'+('Oxide' if i%2 else 'Alloy'))
  def spill(t,i=i):
   f=max(0,t-2.96-i*.045);v=min(f,1.4);b=max(0,1.5-f)
   return (-735+i*2.7+min(f,1.4)*48,-485+i*5+v*(33+i*6),max(9,116-485*f*f)+10*b*abs(math.sin(max(f-.49,0)*13)),0,min(92,f*158),v*(i*22),.079,.079,.14)
  sample(ob,spill,2)
 for i,(who,x,y,st,speed) in enumerate(CIV):
  who=roles.get(i,RESIDENT[i]);p=cast_mesh(i)
  ob=skel('Night shift %02d | '%i+who,p,citizen(i,0))
  def human(t,i=i):
   x,y,z=citizen(i,t);nx,ny,_=citizen(i,t+.08);moving=t>CIV[i][3];rest=rest_angle(i);head=-math.degrees(math.atan2(nx-x,max(.002,ny-y))) if moving else 0
   if i==9 and y>2810:
    head-=157*ramp(t,24.40,25.92)+7*ramp(t,28.96,29.48)
   if i in (1,6,11,15,17,20) and y>2950:
    head+=(151+(i%4)*6)*ramp(t,24.6,26.7)+12*ramp(t,28.96,29.48)
   k=ramp(t,CIV[i][3]-.72,CIV[i][3]+.21);return (x,y,z,0,0,rest*(1-k)+head*k)
  b=sample(ob,human,2)
  if i in CASUALTIES:visible(b,[(0,True),(CASUALTIES[i]+42,False)])
  arrival=588 if i in (1,6,11,15,17,20) else N
  anim(b,ob,[(0,arrival,cast_take(i))])
  if i in (8,9):visible(b,[(0,True),(REFUGE_EXIT,False)])
  if i==9:anim(b,ob,[(N,REFUGE_EXIT,D+'/A_Refuge_Aftershock')])
  elif i in (1,6,8,11,15,17,20):anim(b,ob,[(arrival,REFUGE_EXIT if i==8 else TOTAL,D+'/A_RefugeShift'+str(i))])
  else:hold_pose(b,cast_take(i))
 from relief_shift_props import build as stage_tin
 tin_path=stage_tin(dict(globals(),**locals()))
 light('Refuge | door edge on an open hand',(-162,2821,175),(.35,.54,.67),84,230,(-54,2850,120))
 # Spyder emerges in the small runner ahead of its pursuers.
 ride=json.loads((S/'Ride.json').read_text())
 def rider(f,part=None,side=None):
  # Continuous forward travel; loop the straight, planted section on the landing.
  f=max(0,round(f*24));k=min(f,149) if f<150 else 50+(f-150)%97;r=ride[k];x,y,z=r['center'];nx=-259+24*math.sin(f/37);ny=-1350+f*14.5
  if not part:return (nx,ny,exchange_height(f),r['pitch'],r['bank'],0)
  leg=exchange_leg(f,side,exchange_height(f));a=leg[{'Upper':'hip','Lower':'knee','Foot':'ankle'}[part]]
  if part=='Foot':return (*a,leg['toe'],0,0)
  end=leg['knee' if part=='Upper' else 'ankle'];dx,dy,dz=[(v-w)/86 for w,v in zip(a,end)];h=math.sqrt(2*(1-dz));rot=u.Quat(dy/h,-dx/h,0,(1-dz)/h).rotator()
  return (*a,rot.roll,rot.pitch,rot.yaw)
 shell=mesh('Spyder | clear the occupied crossing',B+'/Set/SM_Runner_Cradle');sample(shell,rider,2)
 pilot=skel('Spyder | first through the exchange','/Game/AetherMecha/Characters/Spyder/SK_Spyder',(0,0,0));attach(pilot,shell);anim(seq.add_possessable(pilot),pilot,[(0,N,B+'/Performance/A_Spyder_Saddle')])
 for side in ('Port','Starboard'):
  for part in ('Upper','Lower','Foot'):
   ob=mesh('Skid | '+side+part,B+'/Set/SM_Runner_'+side+part);sample(ob,lambda t,s=side,p=part:rider(t,p,s),2)
 lamp=light('Walker | passing lamp',(0,54,43),(1,.62,.35),1250,725,(0,526,11));attach(lamp,shell)
 routes=path_table()
 from relief_sweep_contacts import contacts
 strike_frames,_=contacts(routes);gait={};print('PHOTOGRAPHED ARC CONTACTS',strike_frames)
 for i in range(GROUND):
  end=IMPACTS[PREDATORS[i]]-12 if i in PREDATORS else feeding(i,0)[0]-12 if i in FEEDERS else strike_frames.get(i,N)
  base=list(gait_sections(routes,i,0,end));chunks=[]
  for lo,hi,phase,rate in base:
   if chunks and abs(chunks[-1][3]-rate)<.065:
    a0,b0,p0,r0=chunks.pop();chunks.append((a0,hi,p0,((b0-a0)*r0+(hi-lo)*rate)/(hi-a0)))
   else:chunks.append((lo,hi,phase,rate))
  if i in strike_frames:
   bias=5-sum((hi-lo)*rate for lo,hi,_,rate in chunks)-chunks[0][2]
   chunks=[(lo,hi,(phase+bias)%16,rate) for lo,hi,phase,rate in chunks]
  gait[i]=chunks
 for i in range(GROUND+WALL):
  climbing=i>=GROUND
  par=spawn(u.TargetPoint,'Mill horde | '+str(i)+(' wall descent' if climbing else ''))
  def scramble(t,i=i):
   pose=list(wall(i-GROUND,t) if i>=GROUND else routes[min(N-1,strike_frames.get(i,N),round(t*24))][i])
   # During the matched wide the pack has flooded the near aisle. Clear the
   # camera-side extras on the cut, leaving a single crossing at the vacated mark.
   f=round(t*24)
   if 263<=f<=298 or 515<=f<=562 or f>=699:
    pose[6:9]=[s*.00001 for s in pose[6:9]]
   return pose
  sample(par,scramble,1)
  switch=IMPACTS[PREDATORS[i]]-12 if i in PREDATORS else feeding(i,0)[0]-12 if i in FEEDERS else strike_frames.get(i)
  for name in ('Hide','Marrow','Alloy','Eyes','Feelers'):
   cache('Hunter %02d | '%i+name,B+'/Set/GC_Pack_'+name,par,i,name in ('Hide','Marrow','Alloy'),switch)
   if climbing:cache('Grip %02d | '%i+name,D+'/GC_RailClimb_'+name,par,i,name in ('Hide','Marrow','Alloy'))
   if i in PREDATORS or i in FEEDERS:cache('Breach %02d | '%i+name,D+('/GC_VisorLunge_' if i==6 else '/GC_Breach_')+name,par,i,name in ('Hide','Marrow','Alloy'),switch,True)
  if i in strike_frames:burn_creature(dict(globals(),**locals()),par,i)
  if i in (0,2,6,9) or climbing:
   ob=light('Spill on a passing skull '+str(i),((-47,30,30) if climbing else (-33,67,126)),(.49,.37,.30) if not climbing else (.42,.58,.69),28 if not climbing else 67,190);ob.light_component.set_lighting_channels(False,True,False);ob.light_component.set_cast_shadows(False);attach(ob,par)
 for x,y,h,lum in [(-924,-512,395,600),(-923,-34,302,710),(892,-663,393,630),(-917,522,325,510),(909,209,357,383)]:
  ob=light('Wet shadows on masonry '+str((x,y)),(x,y,h),(.32,.52,.66),lum,450);ob.light_component.set_lighting_channels(True,True,False)
 for x,y,z,r,strength in [(-140,45,224,525,820),(208,-381,260,550,790),(-109,531,246,405,630)]:
  aisle=light('Exchange | escape aisle '+str(y),(x,y,z),(.62,.61,.51) if x<0 else (.24,.51,.65),strength,r,(x-57,y-158,86))
  f=96+round((y+381)*.095);intensity(aisle,[(0,strength),(f-2,strength),(f+3,strength*.14),(719,strength*.14)])
 for i in CASUALTIES:
  f=CASUALTIES[i];x,y,_=citizen(i,f/24)
  side=1 if i==16 else -1
  o=light('Emergency gutter | victim '+str(i),(x+side*91,y+69,189),(.45,.62,.73),245 if i==16 else 235,345,(x,y,82));o.light_component.set_lighting_channels(True,True,False)
  if i==14:
   kick=light('Failing work lamp | face then flood',(x-161,y+117,159),(.90,.45,.23),0,322,(x,y,111))
   intensity(kick,[(0,0),(343,0),(350,230),(363,210),(368,134),(375,38),(386,0),(719,0)])
 edge=light('Exchange | east wall copper return',(879,-768,358),(.95,.21,.075),290,373);edge.light_component.set_lighting_channels(True,True,False)
 light('A hand at the exit rail',(139,860,186),(.82,.63,.47),185,303)
 light('Refuge | the woman listens',(-103,3124,180),(.32,.49,.64),102,201)
 breach_lights(dict(globals(),**locals()))
 from relief_effects import spray
 spray(dict(globals(),**locals()))
 from relief_weapons import stage_line
 plasma_camera=stage_line(dict(globals(),**locals()))
 from relief_horror import stage_reverse
 reverse_camera=stage_reverse(dict(globals(),**locals()))
 from relief_visor_portrait import stage as stage_portrait
 visor_camera,visor_up=stage_portrait(dict(globals(),**locals()))
 from relief_last_light import stage as last_light
 final_camera=last_light(dict(globals(),**locals()))
 from relief_reflection import build as build_reflection,camera as waterline_camera
 build_reflection(dict(globals(),**locals()))
 from relief_service_exit import build as stage_service_exit
 from relief_exit_blocking import camera as exit_camera,position as position_at_exit
 stage_service_exit(dict(globals(),**locals()))
 cuts=seq.add_track(u.MovieSceneCameraCutTrack)
 for lo,hi,label,lens,p0,p1,a0,a1 in SHOTS:
  if lo==517:
   # The binding, lens, focus distance and the last sampled position all belong to
   # the establishing camera. Its transform section holds its final key for this cut.
   section=cuts.add_section();section.set_range(lo,hi);section.set_camera_binding_id(seq.get_binding_id(line_binding))
   mark=u.MovieSceneMarkedFrame();mark.frame_number=u.FrameNumber(lo);mark.label=label;seq.add_marked_frame(mark);continue
  def subject(t,v):
   if lo==1140:
    y=position_at_exit(8,t-REFUGE_EXIT/24)[1];return (164+2*v,y+97-3*v,119+v),(110,y,117+.7*v)
   if lo>=REFUGE_EXIT:return exit_camera(lo,t,v)
   if lo in (274,WARNING,763,805,826,880,SHELTER,940):return final_camera(lo,t,v)
   if lo==377:return waterline_camera()
   if lo==485:return (-159-13*v,800+19*v,280+6*v),(-382-4*v,1117-5*v,260+6*v)
   if lo in (328,427,445,479):return plasma_camera(389 if lo==427 else lo,t,v)
   if lo==587:return visor_camera(t)
   if lo in (517,562,605):return breach_camera(lo,t,v)
   if lo in (199,206,235):return reverse_camera(lo,t,v)
   if lo==119:
    x,y,z,*_=tin_path(t);return (x+62-13*v,y-120+14*v,28-6*v),(x-8+6*v,y,z+3)
   if lo==624:
    return (-215+16*v,2944-18*v,123-4*v),(-35,2838-16*v,118+5*v)
   if lo==656:
    return (-211+5*v,2824+6*v,135-v),(-47,2853,124-12*v)
   if lo==140:
    return (-9+15*v,825-8*v,141+2*v),(101+2*v,975+9*v,128+1.5*v)
   if lo==0:
    return (792-16*v,-483-13*v,153+4*v),(707+7*v,-690,140+13*v)
   if lo in (102,351):
    i=16 if lo==102 else 14;h=CASUALTIES[i];cx,cy,_=citizen(i,h/24)
    turn=1 if i==16 else -1;px,py,_=citizen(i,t);drop=ramp(t*24,h+1,h+28)
    if i==14:return (cx-274+54*v,cy+190-88*v,69-34*v),(px+8,py-11,102-50*drop)
    return (cx+turn*(242-21*v),cy+152-53*v,79-19*v),(px-6*turn,py-9,99-44*drop)
   if lo==40:
    x,y,z=wall(3,t)[:3];return (715+45*v,-392+4*v,213-92*v),(x-51,y+9,z-9+17*v)
   if lo==82:
    return (490-78*v,715+150*v,351+14*v),(-59-32*v,-330+175*v,108+4*v)
   return None
  first=subject(lo/24,0)
  if first:
   p0,a0=first;p1,a1=subject((hi-1)/24,1)
  o=spawn(u.CineCameraActor,label,p0);cc=o.get_cine_camera_component();fb=cc.filmback;fb.sensor_width=36;fb.sensor_height=20.25;cc.filmback=fb;cc.current_focal_length=lens;cc.current_aperture=18. if lo==826 else 3.6 if lo in (119,656) else 2.65 if lo in (102,351) else 2.4 if lo==264 else 5.6 if lo==235 else 4.8 if lo in (0,377) else 3.8 if lo in (1180,1258,1384,587) else 6.3;fs=cc.focus_settings;fs.focus_method=u.CameraFocusMethod.MANUAL;fs.manual_focus_distance=(math.dist(p0,a0)+math.dist(p1,a1))*.5+(23 if lo==264 else 0);cc.focus_settings=fs
  pp=cc.post_process_settings
  for k,v in [('auto_exposure_min_brightness',1.85),('auto_exposure_max_brightness',1.85),('auto_exposure_bias',-.85 if lo==805 else -1.04 if lo in (940,1080,1140,1180,1258,1308,1384) else -.40 if lo==377 else -.35 if lo in (1140,1328) else 0.),('bloom_intensity',.24 if lo==805 else .34),('motion_blur_amount',0. if lo==274 else .80 if lo==264 else .68 if lo in (40,102,351,562) else .82 if lo==605 else .86 if lo==763 else .69 if lo==805 else .61 if lo in (826,880) else .30),('vignette_intensity',.26),('reflection_method',u.ReflectionMethod.SCREEN_SPACE),('dynamic_global_illumination_method',u.DynamicGlobalIlluminationMethod.NONE)]:
   pp.set_editor_property('override_'+k,True);pp.set_editor_property(k,v)
  if lo>=940:
   pp.set_editor_property('override_color_gain_highlights',True);pp.set_editor_property('color_gain_highlights',u.Vector4(.85,.79,.76,1.))
  cc.post_process_settings=pp;cc.post_process_blend_weight=1
  def frame(t):
   v=ramp(t,lo/24,(hi-1)/24);p=tuple(x+(y-x)*v for x,y in zip(p0,p1));a=tuple(x+(y-x)*v for x,y in zip(a0,a1));
   active=subject(t,v)
   if active:p,a=active
   r=u.MathLibrary.make_rot_from_xz(V(*a)-V(*p),visor_up(t)) if lo==587 else u.MathLibrary.find_look_at_rotation(V(*p),V(*a));return (*p,r.roll if lo==587 else 0,r.pitch,r.yaw)
  b=sample(o,frame,1 if lo>=WARNING or lo in (140,274,562,587,605) else 3,lo,hi)
  if lo==180:
   line_binding=b;b.find_tracks_by_type(u.MovieScene3DTransformTrack)[0].get_sections()[0].set_range(180,562)
  s=cuts.add_section();s.set_range(lo,hi);s.set_camera_binding_id(seq.get_binding_id(b));mark=u.MovieSceneMarkedFrame();mark.frame_number=u.FrameNumber(lo);mark.label=label;seq.add_marked_frame(mark)
 for n,lo,hi in [(n,0,TOTAL) for n in ('Exchange','Pack','Panic','Fire','Rotary','Radio','Distress','Overheat','Reactor','Score')]+[('Charge',CHARGE_FRAME,DISCHARGE_FRAME+1),('Discharge',DISCHARGE_FRAME,DISCHARGE_FRAME+72)]:
  tr=seq.add_track(u.MovieSceneAudioTrack);tr.set_display_name('Lock Nine | '+n);s=tr.add_section();s.set_sound(load(D+'/SW_Line_'+n));s.set_range(lo,hi)
 pursuit=load(B+'/Edit/LS_Spyder_PumpRun'+('_OnSet' if onset else ''))
 for tr in list(pursuit.find_tracks_by_type(u.MovieSceneAudioTrack)):
  if str(tr.get_display_name())=='Lock Nine | command prelap':pursuit.remove_track(tr)
 assert E.save_loaded_asset(pursuit,False)
 fade=seq.add_track(u.MovieSceneFadeTrack).add_section();fade.set_range(-3,TOTAL);ch=fade.get_all_channels()[0];ch.set_default(0.);key(ch,-3,1.);key(ch,0,1.);key(ch,1,.78);key(ch,8,0);key(ch,TOTAL-24,0);key(ch,TOTAL-1,1)
 from relief_story_edit import LENGTH,EDIT,INTERCUTS
 from relief_intercuts import build as film_gallery
 body=seq;assert E.save_loaded_asset(body,False)
 def new_cut(name,length):
  path=B+'/Edit/'+name;cut=load(path) if E.does_asset_exist(path) else T.create_asset(name,B+'/Edit',u.LevelSequence,u.LevelSequenceFactoryNew())
  for track in list(cut.get_tracks()):cut.remove_track(track)
  for binding in list(cut.get_bindings()):binding.remove()
  cut.delete_marked_frames();cut.set_display_rate(u.FrameRate(24,1));cut.set_playback_start(0);cut.set_playback_end(length);cut.set_work_range_end(length/24)
  return cut
 seq=new_cut(base_name+'_Intercuts'+suffix,INTERCUTS[-1][1]);film_gallery(dict(globals(),**locals()));inserts=seq;assert E.save_loaded_asset(inserts,False)
 seq=new_cut(base_name+suffix,LENGTH);track=seq.add_track(u.MovieSceneCinematicShotTrack)
 for role,a,z,p in EDIT:
  source=body if role=='Performance' else inserts;sec=track.add_section();sec.set_sequence(source);sec.set_range(p,p+z-a)
  params=sec.parameters;params.start_frame_offset=u.FrameNumber(round(a*seq.get_tick_resolution().numerator/(24*seq.get_tick_resolution().denominator)));sec.parameters=params
  label=next((name for start,end,name in INTERCUTS if start==a),'Exchange') if role=='Intercuts' else 'Lock Nine'
  sec.set_shot_display_name(label);assert sec.parameters.start_frame_offset.value==a*1000
 if not onset:
  ob=spawn(u.LevelSequenceActor,'Play | Lock Nine');ob.set_sequence(seq);opts=ob.playback_settings;opts.auto_play=opts.hide_hud=opts.hide_player=True;ob.set_editor_property('playback_settings',opts);spawn(u.PlayerStart,'Exchange entrance',(80,300,100))
 else:
  obs=[o for o in A.get_all_level_actors() if tag in map(str,o.tags)];anchor=spawn(u.TargetPoint,'Lock Nine | origin')
  for ob in obs:
   if ob==fog or ob.get_attach_parent_actor():continue
   rule=u.AttachmentRule.KEEP_WORLD;ob.attach_to_actor(anchor,'',rule,rule,rule,False)
  anchor.set_actor_location(V(145000,0,0),False,False)
  master=load(club+'/Edit/LS_SensualPrime_WithSpyder');tr=master.find_tracks_by_type(u.MovieSceneCinematicShotTrack)[0]
  for sec in list(tr.get_sections()):
   if sec.get_sequence()==seq:tr.remove_section(sec)
  prev=next(sec for sec in tr.get_sections() if sec.get_sequence().get_name()=='LS_Spyder_PumpRun_OnSet');start=prev.get_end_frame()
  sec=tr.add_section();sec.set_sequence(seq);sec.set_range(start,start+LENGTH);sec.set_shot_display_name('Lock Nine | the pump exchange');master.set_playback_end(start+LENGTH);master.set_work_range_end((start+LENGTH)/24)
  for binding in list(master.get_bindings()):
   if str(binding.get_display_name())=='Lock Nine | damp air':
    for c in list(binding.get_child_possessables()):c.remove()
    binding.remove()
  b=master.add_possessable(fog);c=master.add_possessable(fc);c.set_parent(b);tr=c.add_track(u.MovieSceneBoolTrack);tr.set_property_name_and_path('bVisible','bVisible');s=tr.add_section();s.set_range(start,start+LENGTH);s.get_all_channels()[0].set_default(True)
  assert E.save_loaded_asset(master,False);print('LOCK NINE master',start,start+LENGTH)
 assert E.save_loaded_asset(seq,False);assert L.save_current_level()
def config():
 p=B+'/Edit/MRQ_LockNine1080';cfg=load(p) if E.does_asset_exist(p) else E.duplicate_asset(B+'/Edit/MRQ_PumpRun1080',p);s=cfg.find_or_add_setting_by_class(u.MoviePipelineOutputSetting);s.output_directory=u.DirectoryPath('/mnt/MECHA/AetherMecha/Renders/RefluxCity/TheRuby/SensualPrime/LockNineFrames');s.use_custom_playback_range=False;assert E.save_loaded_asset(cfg,False)
if __name__=='__main__':
 if os.getenv('LINE_MASTER')=='1':stage(True)
 else:stage(False);config()
 print('EX47 SUCCESS')
