"""Build a self-contained playable credits sequence on the Nightwood coast."""
from pathlib import Path
import random,sys,os
import unreal as u
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
from geography import *
from optics import camera
from build_assets import B,BE,load,save,make,E,AT
V=u.Vector;R=u.Rotator;L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem);UE=u.get_editor_subsystem(u.UnrealEditorSubsystem)
NWPATH='/Game/AetherMecha/Environments/Nightwood';BEACH='/Game/AetherMecha/Environments/BeachNight';RUBY='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/HandoffCast'
SC=B+'/Scenery/';level=B+'/L_Nightwood_TidalReach'
if E.does_asset_exist(level):
 assert L.load_level(level)
 for actor in A.get_all_level_actors():
  if 'TidalReach' in list(map(str,actor.tags)):A.destroy_actor(actor)
else:assert L.new_level(level,False)
def spawn(cls,label,p=(0,0,0),folder='Coast'):
 a=A.spawn_actor_from_class(cls,V(*p));a.set_actor_label(label);a.set_folder_path(folder);a.tags=['TidalReach'];return a
def mesh(label,asset,p=(0,0,0),scale=(1,1,1),yaw=0,materials=None,folder='Coast'):
 a=spawn(u.StaticMeshActor,label,p,folder);c=a.static_mesh_component;c.set_static_mesh(load(asset));a.set_actor_scale3d(V(*scale));a.set_actor_rotation(R(yaw=yaw),False);a.set_actor_enable_collision(False)
 if materials:
  for i,m in enumerate(materials):c.set_material(i,load(m))
 return a
for n,m in [('TidalStrand',SC+'M_LivingSurf'),('SeaOats',BE+'M_WindBentOats'),('SaltScrub',BE+'M_MaritimeScrub'),('WrackAndCockles',BE+'M_WrackLine'),('SwashShells',BE+'M_Cockle'),('Spindrift',BE+'M_SaltSpray')]:
 mesh(n,SC+'SM_SupportedStrand' if n=='TidalStrand' else BEACH+'/Meshes/SM_'+n,scale=(1,-1,1),materials=[m])
sky=mesh('Fractured moon and moving squall banks','/Engine/BasicShapes/Sphere',scale=(4900,4900,4900),materials=[SC+'M_BrokenSky']);sky.static_mesh_component.set_cast_shadow(False)
headland=mesh('Stormward headland',SC+'SM_BeddedPromontory',scale=(1,1,1),materials=[SC+'M_StormShelfRock',SC+'M_SaltGrass'])
mesh('Hanging purple filaments',SC+'SM_PromontoryVines',materials=[SC+'M_TidalVineRind',SC+'M_TidalVineLumen'])
# Modern remnants on the drowned shelf: the broken core reads from behind Lhaeira,
# the lower terraces frame the storm, and a split wall appears through the tidal arch.
for label,form,p,yaw in [('West lift core','LiftCore',(-28500,15100,-730),22),('Flooded terraces','Terraces',(-19300,-4280,-341),73),('Split seawall tower','SplitPylon',(-2950,-18200,-320),37)]:
 mesh(label,SC+'SM_Drowned'+form,p,yaw=yaw,materials=[SC+'M_SaltConcrete',SC+'M_SaltRebar'],folder='Ocean/Drowned city')
far_field=mesh('Windward grassland | five wind-swept rises',SC+'SM_WindwardMeadow',
 materials=[SC+'M_Windward'+k for k in ('Ground','Blades','Flowers')],folder='Ecology/Moon meadow')
far_field.static_mesh_component.set_cast_shadow(False)
flowers=mesh('Windflowers and luminous meadow leaves',SC+'SM_MeadowNightBlooms',materials=[SC+'M_NightBloom'+n for n in ('Leaf','Petal','Heart')],folder='Ecology/Moon meadow')
flowers.static_mesh_component.set_editor_property('bounds_scale',1.12)
for i in range(7):
 a=mesh('Moon meadow | drift '+str(i+1),SC+'SM_MoonMeadow%02d'%i,materials=[SC+'M_Meadow'+k for k in ('MoonGrass','SeedSilk','StarCorolla','Pollen')],folder='Ecology/Moon meadow')
 a.static_mesh_component.set_editor_property('bounds_scale',1.08)
# Bring the original pond, understorey and mist banks onto their own nearby set.
for label,folder,asset,pos,rot,scale,materials,casts in json.loads((ROOT/'Source/glade_placements.json').read_text()):
 pos=(pos[0]+GROVE_X,pos[1]+GROVE_Y,pos[2]+GROVE_Z)
 a=mesh(label,asset,pos,scale,folder='Original Nightwood/'+folder.split('/')[-1]);a.set_actor_rotation(R(roll=rot[0],pitch=rot[1],yaw=rot[2]),False)
 for i,m in enumerate(materials):
  if m:
   if 'M_NW_PondWater.' in m:m=SC+'M_StillwaterCoast'
   if 'MI_NW_ForestBed.' in m:m=SC+'MI_CoastalShroud'
   if 'MI_NW_GroundMist.' in m:m=SC+'MI_StillwaterLow'
   if 'MI_NW_HighMist.' in m:m=SC+'MI_StillwaterHigh'
   a.static_mesh_component.set_material(i,load(m))
 a.static_mesh_component.set_cast_shadow(casts)
 a.static_mesh_component.set_cull_distance(7600.0)
from glade_lamps import atmosphere
glade_flash=atmosphere(spawn)
# Living shells occupy the flooded edge and a few pockets of the offshore kelp.
shellmats=[SC+'M_Cockle'+k for k in ('Shell','Nacre','Ember','Mercury','Spark','Carapace')]
for i,(yy,d,sz,ang) in enumerate([(-135,-38,1.36,8),(-129,-57,.82,-34),(-150,-22,.61,40),(-112,-75,.94,32),(-98,-48,.75,-18),(-89,-71,.87,65),(150,-35,.83,-41),(490,-64,.94,18),(691,-86,1.05,122),(775,-133,.90,-13),(960,-77,.77,86)]):
 xx=strand(yy)+d
 mesh('Ember cockle '+str(i+1),SC+'SM_EmberCockle',(xx,yy,ground(xx,yy)-.12),(sz,)*3,ang,shellmats,'Ecology/Living shells')
# Instanced stands allow depth along the entire coastline, including the last walk beneath the moon.
rng=random.Random(7198)
def stand(name,model,transforms,materials=None):
 if not transforms:return
 a=spawn(u.InstancedStaticMeshActor,name) if hasattr(u,'InstancedStaticMeshActor') else None
 if a and a.get_component_by_class(u.InstancedStaticMeshComponent):
  c=a.get_component_by_class(u.InstancedStaticMeshComponent);c.set_static_mesh(load(model))
  if materials:
   for j,m in enumerate(materials):c.set_material(j,load(m))
  c.add_instances(transforms,False,True,False);return
 if a:A.destroy_actor(a)
 for j,tr in enumerate(transforms):
  actor=mesh(f'{name} {j+1}',model,materials=materials,folder='Ecology/'+name);actor.set_actor_transform(tr,False,True)
def tr(x,y,z,s,angle,sy=1):return u.Transform(V(x,y,z),R(yaw=angle),V(s,s*sy,s))
trees=[[] for j in range(6)];ferns=[[] for j in range(3)]
for i in range(205):
 y=rng.uniform(-4500,6300);d=rng.uniform(920,3200);x=strand(y)+d
 # The woodland opens into a field below the moon. Keep a distant fringe on the margins.
 along=.891*(x-435)+.454*(y-4275);cross=-.454*(x-435)+.891*(y-4275)
 if along>665 and abs(cross)<min(1470,220+(along-665)*1.15):continue
 # The last path threads a break in the first rank of trees.
 if (x-1285)**2+(y+925)**2<340**2:continue
 if x>500 and abs(y-(4330+.55*(x-500)))<1220:continue
 trees[i%6].append(tr(x,y,ground(x,y)-9,rng.uniform(.66,1.62),rng.uniform(0,360)))
# The beach trees use the original glade trunks; each matching vine mesh fits its bark.
for y,d,sz in [(-1550,740,.86),(-1080,730,.91),(-580,670,.69),(-230,781,.91),(175,695,.73),(630,810,.86),(940,825,.9),(3850,900,.84),(4000,780,.68),(4300,1485,.79),(5500,1010,.76),(5950,830,.94)]:
 x=strand(y)+d
 trees[int(abs(y))%3].append(tr(x,y,ground(x,y)-8,sz,rng.uniform(0,360)))
for j in range(22):
 angle=j*2.4;rad=365+(j%4)*77
 xx=1285+rad*cos(angle);yy=-925+rad*sin(angle)
 if yy>-760 and abs(xx-1285)<360:continue
 trees[j%5].append(tr(xx,yy,ground(xx,yy)-8,.68+.09*(j%6),angle*55))
for j in range(48):
 angle=j*2.399;rad=137+(j%9)*39;xx=1285+rad*cos(angle);yy=-925+rad*sin(angle)
 ferns[j%3].append(tr(xx,yy,ground(xx,yy),.36+.065*(j%7),angle*55))
# Carry the woodland along the longer return path. Leave a sightline to the moon
# and keep the clear walking corridor wider than the crowns on either side.
lane=random.Random(22093)
for side in (-1,1):
 for j in range(23):
  along=620+145*j+lane.uniform(-60,60);cross=side*lane.uniform(485,845)
  if along>975:cross+=side*(along-975)*.85
  xx=435+.891*along-.454*cross;yy=4275+.454*along+.891*cross
  trees[j%5].append(tr(xx,yy,ground(xx,yy)-8,lane.uniform(.44,.82),lane.uniform(0,360)))
 for j in range(58):
  along=620+60*j+lane.uniform(-45,45);cross=side*lane.uniform(145,460)
  xx=435+.891*along-.454*cross;yy=4275+.454*along+.891*cross
  ferns[j%3].append(tr(xx,yy,ground(xx,yy),lane.uniform(.26,.56),lane.uniform(0,360)))
for group in trees:
 group[:]=[t for t in group if not (t.translation.y>3670 and (.891*(t.translation.x-435)+.454*(t.translation.y-4275))>160)]
for i,nn in enumerate(('GladeCrown1','GladeCrown2','GladeCrown3','GladeFir1','GladeFir2','GladeBroadleaf')):
 stand(nn,NWPATH+'/Meshes/SM_'+nn,trees[i])
 if i<5:
  trunk=nn.replace('GladeCrown','OldCanopy').replace('GladeFir','BlackFir')
  stand('Violet bark conduits '+trunk,NWPATH+'/Meshes/SM_NW_Vines_'+trunk,trees[i])
for j in range(96):
 y=rng.uniform(3630,5250);x=strand(y)+rng.uniform(820,2530)
 if abs(y-4470)<130 and x<1830:continue
 ferns[j%3].append(tr(x,y,ground(x,y),rng.uniform(.55,1.25),rng.uniform(0,360)))
for j in range(3):stand('Forest ferns '+str(j),NWPATH+'/Meshes/SM_Fern'+str(j+1),ferns[j])
plants=[[] for j in range(3)]
for j in range(104):
 y=rng.uniform(-3300,3980);x=strand(y)-rng.uniform(115,1410)
 for k in range(rng.randint(2,4)):
  xx=x+rng.uniform(-55,55);yy=y+rng.uniform(-52,52)
  if (xx+1100)**2/149**2+(yy-600)**2/221**2<1:continue
  plants[(j+k)%3].append(tr(xx,yy,-9,rng.uniform(.36,.92),rng.random()*360,-1))
# Her float lies inside a quiet clearing in the kelp bed.
for j in range(24):
 a=j*.2618;x=-1104+208*cos(a);y=616+220*sin(a)
 plants[j%3].append(tr(x,y,-9,.52+.083*sin(a),rng.random()*360,-1))
for j in range(3):stand('Pelagic lantern garden '+str(j+1),SC+'SM_LanternKelp'+str(j+1),plants[j],[SC+'M_KelpStem',SC+'M_KelpSail',SC+'M_KelpLumen'])
fog=spawn(u.ExponentialHeightFog,'Sea air',(-1000,0,0),'Light').component
for k,v in dict(fog_density=.020,fog_height_falloff=.28,start_distance=160.,fog_max_opacity=.43,fog_cutoff_distance=180000.,fog_inscattering_luminance=u.LinearColor(.027,.052,.077,1)).items():fog.set_editor_property(k,v)
# Independent high haze and ankle-deep banks retain the violet layers of the original woods.
# The wild air moves in world space inside soft ellipsoids. Keep the offshore skyline clear.
haze_rng=random.Random(675)
for suffix,hue,opacity,ext in [('GroundMist',(.036,.085,.110),.27,.0034),('HighMist',(.032,.055,.080),.19,.0021),('ForestGround',(.081,.043,.15),.27,.0034),('ForestHigh',(.052,.038,.105),.18,.0021)]:
 mist=make('MI_Tide'+suffix,'Scenery',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew)
 ml=u.MaterialEditingLibrary;ml.set_material_instance_parent(mist,load(NWPATH+'/Materials/MI_NW_'+{'ForestGround':'GroundMist','ForestHigh':'HighMist'}.get(suffix,suffix)))
 ml.set_material_instance_vector_parameter_value(mist,'MistColor',u.LinearColor(*hue,1))
 ml.set_material_instance_scalar_parameter_value(mist,'MaximumOpacity',opacity)
 ml.set_material_instance_scalar_parameter_value(mist,'Extinction',ext)
 ml.update_material_instance(mist);save(mist)
for j in range(53):
 y=-2600+j*156+haze_rng.uniform(-105,105)
 high=(j%4==1);offset=haze_rng.uniform(515,1020) if high else haze_rng.uniform(-230,440)
 x=strand(y)+offset;z=ground(x,y)+(haze_rng.uniform(120,257) if high else haze_rng.uniform(25,46))
 sx,sy,sz=(790,550,157) if high else (575,428,55)
 suffix=('ForestHigh' if high else 'ForestGround') if y>4070 and offset>490 else ('HighMist' if high else 'GroundMist')
 bank=mesh('Coastal mist bank '+str(j+1),'/Engine/BasicShapes/Cube',(x,y,z),(sx/50,sy/50,sz/50),materials=[SC+'MI_Tide'+suffix],folder='Ecology/Sea mist')
 bank.static_mesh_component.set_cast_shadow(False);bank.static_mesh_component.set_editor_property('translucency_sort_priority',-3)
post=spawn(u.PostProcessVolume,'Moonlit exposure',folder='Light');post.set_editor_property('unbound',True);pp=post.get_editor_property('settings')
for k,v in dict(auto_exposure_min_brightness=1.63,auto_exposure_max_brightness=1.63,auto_exposure_bias=.0,ambient_occlusion_intensity=.74,ambient_occlusion_radius=32.,bloom_intensity=.26,vignette_intensity=.16,motion_blur_amount=.115,dynamic_global_illumination_method=u.DynamicGlobalIlluminationMethod.NONE,reflection_method=u.ReflectionMethod.NONE).items():
 pp.set_editor_property('override_'+k,True);pp.set_editor_property(k,v)
post.set_editor_property('settings',pp)
def sun(n,pos,lum,col,only=False,shadows=False):
 a=spawn(u.DirectionalLight,n,pos,'Light');a.set_actor_rotation(u.MathLibrary.find_look_at_rotation(V(*pos),V()),False);c=a.light_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_light_color(u.LinearColor(*col,1));c.set_intensity(lum);c.set_cast_shadows(shadows)
 if only:c.set_editor_property('lighting_channels',u.LightingChannels(channel0=False,channel1=True,channel2=False))
 return c
moon_key=sun('Silver light from the broken moon',(650,450,790),1.92,(.54,.68,1),False,True)
moon_key.set_editor_property('light_source_angle',2.3)
moon_key.set_editor_property('contact_shadow_length',.068)
sun('Cyan from the tide',(-430,200,360),.42,(.19,.62,.88))
sun('Soft eye light',(80,640,220), .35,(1,.71,.70),True)
sun('Edge through wine-red strands',(-630,-530,480),2.38,(.55,.34,.72),True)
char=spawn(u.SkeletalMeshActor,'Lhaeira | The Door Beneath the Night',folder='Performance');sk=char.skeletal_mesh_component
sk.set_mobility(u.ComponentMobility.MOVABLE);sk.set_skeletal_mesh_asset(load(B+'/Performance/SK_Lhaeira_MoonTide'))
sk.set_editor_property('lighting_channels',u.LightingChannels(channel0=True,channel1=True,channel2=False));sk.set_editor_property('visibility_based_anim_tick_option',u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
silk='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/ForestSilk/'
for i,s in enumerate(sk.skeletal_mesh_asset.materials):
 k=str(s.material_slot_name).removeprefix('LH_')
 if k in ('Face','Body','Iris'):
  mi=make('MI_Tide'+k,'Scenery',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew)
  ml=u.MaterialEditingLibrary;ml.set_material_instance_parent(mi,load(NWPATH+'/Materials/MI_NW_Lhaeira'+k))
  param='IrisIntensity' if k=='Iris' else 'VeinIntensity'
  ml.set_material_instance_scalar_parameter_value(mi,param,{'Face':3.2,'Body':3.8,'Iris':2.5}[k])
  if k=='Body':ml.set_material_instance_texture_parameter_value(mi,'Veins',load(SC+'T_TidalBodyVeins'))
  ml.update_material_instance(mi);save(mi);sk.set_material(i,mi)
 if k=='DentalSilver':sk.set_material(i,load(NWPATH+'/Materials/MI_NW_Lhaeira'+k))
 if k in ('Hair','GarnetHair'):sk.set_material(i,load(SC+'M_VioletUndercoat'))
from film_surfaces import install_on
install_on(sk)
seq=make('LS_TheDoor_Ending','Performance',u.LevelSequence,u.LevelSequenceFactoryNew)
for track in list(seq.get_tracks()):seq.remove_track(track)
for b in list(seq.get_bindings()):b.remove()
seq.set_display_rate(u.FrameRate(24,1));seq.set_playback_start(0);seq.set_playback_end(N);seq.set_work_range_end(N/24)
def key(c,f,v):c.add_key(u.FrameNumber(int(f)),float(v),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
def transform(actor,a,b):
 bind=seq.add_possessable(actor);sec=bind.add_track(u.MovieScene3DTransformTrack).add_section();sec.set_range(a,b);ch=sec.get_all_channels()
 for k in ch[6:9]:k.set_default(1.)
 return bind,ch
import bisect
contacts=json.loads((ROOT/'Source/strand_contacts.json').read_text())
stance_frames=[f for f,feet in contacts];stance_offsets=[-min(p[4] for p in feet)-(.40 if (not grove(f) and (f<FLOAT or f>=RETURN)) else .17) for f,feet in contacts]
# Solve fine sole height at the ankle. The residual actor offset follows a
# short bell-shaped window, so a change of support cannot jerk the upper body.
raw_offsets=stance_offsets.copy()
for j,f in enumerate(stance_frames):
 if grove(f) or FLOAT<=f<RETURN:continue
 neighbours=[(k,math.exp(-.5*((stance_frames[k]-f)/3.4)**2)) for k in range(max(0,j-10),min(len(stance_frames),j+11)) if abs(stance_frames[k]-f)<=10 and not grove(stance_frames[k]) and (stance_frames[k]<FLOAT or stance_frames[k]>=RETURN)]
 stance_offsets[j]=sum(raw_offsets[k]*w for k,w in neighbours)/sum(w for _,w in neighbours)
def stance(f):
 if FLOAT<=f<CLIFF:return 0.
 j=bisect.bisect_left(stance_frames,f)
 if j==0 or j==len(stance_frames):return stance_offsets[min(j,len(stance_offsets)-1)]
 lo=stance_frames[j-1];hi=stance_frames[j]
 if hi-lo>3:return stance_offsets[j]
 k=(f-lo)/(hi-lo);return (1-k)*stance_offsets[j-1]+k*stance_offsets[j]
bind,ch=transform(char,0,N)
for f in sorted({0,N-1,*range(0,N),*[v+d for v in SEAMS for d in (-1,0,1)]}):
 x,y,z,yaw,roll,pitch=body(f)
 for c,v in zip(ch,(x,y,z+stance(f),roll,pitch,yaw)):key(c,f,v)
# Each mote follows a continuous breeze with its own phase. Keep the face clear in hero coverage.
drift=random.Random(22718)
for j in range(613):
 if j<305:
  y=drift.uniform(-1650,500);x=strand(y)+drift.uniform(-200,710);z=ground(x,y)+drift.triangular(9,289,64)
 elif j<382:
  y=drift.uniform(230,990);x=drift.uniform(-1490,-730);z=drift.uniform(17,158)
 elif j<460:
  y=drift.uniform(2750,3460);x=drift.uniform(-199,540);z=cliff_z(x,y)+drift.uniform(4,220)
 elif j>=555:
  x=GROVE_X+drift.uniform(-330,330);y=GROVE_Y+drift.uniform(-650,190);z=GROVE_Z+drift.uniform(12,214)
 else:
  y=drift.uniform(4070,5180);x=drift.uniform(115,1610);z=ground(x,y)+drift.uniform(18,245)
 size=drift.triangular(.028,.084,.050);phase=drift.uniform(0,2*math.pi)
 obj=mesh('Amber mote '+str(j+1),NWPATH+'/Meshes/SM_NW_Ember',(x,y,z),(size,)*3,folder='Ecology/Orange motes')
 obj.static_mesh_component.set_cast_shadow(False);obj.static_mesh_component.set_mobility(u.ComponentMobility.MOVABLE)
 mb,mc=transform(obj,0,N)
 for c in mc[6:9]:c.set_default(size)
 # Slow coherent air current and individually phased eddies in the lee of the trees.
 for frame in [*range(0,N,48),N-1]:
  t=frame/24;w=phase+.139*t
  for c,v in zip(mc,(x+31*sin(w)+12*sin(.53*w+j),y+41*cos(.68*w+j*.2)+9*sin(.33*t+phase),z+14*sin(.82*w+.6)+3*cos(.316*t+phase))):key(c,frame,v)
x,y,z,yaw,roll,pitch=body(0);char.set_actor_location_and_rotation(V(x,y,z+stance(0)),R(roll=roll,pitch=pitch,yaw=yaw),False,True)
# A large moving bounce follows the singer's orientation, including her back-float.
keylight=spawn(u.RectLight,'Bounce off the sea | face key',folder='Light');light=keylight.light_component
light.set_mobility(u.ComponentMobility.MOVABLE);light.set_cast_shadows(True);light.set_editor_property('intensity_units',u.LightUnits.LUMENS);light.set_intensity(42.)
light.set_light_color(u.LinearColor(.75,.84,1.,1));light.set_attenuation_radius(560)
light.set_editor_property('source_width',150.);light.set_editor_property('source_height',110.)
light.set_editor_property('lighting_channels',u.LightingChannels(channel0=False,channel1=True,channel2=False))
kb,kch=transform(keylight,0,N)
for f in sorted({0,N-1,*range(0,N,12),*[v+d for v in SEAMS for d in (-1,0,1)]}):
 x,y,z,yaw,roll,pitch=body(f);angle=radians(yaw);fw=V(-sin(angle),cos(angle),0);right=V(cos(angle),sin(angle),0)
 if FLOAT<=f<CLIFF:
  aim=V(x,y,z+10)-fw*133;pos=aim-fw*60-right*77+V(0,0,165)
 else:
  aim=V(x,y,z+138);pos=aim+fw*140-right*85+V(0,0,72)
 rot=u.MathLibrary.find_look_at_rotation(pos,aim)
 for c,val in zip(kch,(pos.x,pos.y,pos.z,0,rot.pitch,rot.yaw)):key(c,f,val)
 if f==0:keylight.set_actor_location_and_rotation(pos,rot,False,True)
# A strip of storm light grazes the jaw, open hand and trailing sleeve from
# the far side. It stays fixed in the set as the camera changes direction.
cx,cy,cz,*_=body(254*24)
edge=spawn(u.RectLight,'Squall light across the cliff', (cx-148,cy+167,cz+200),folder='Light')
comp=edge.light_component;comp.set_mobility(u.ComponentMobility.MOVABLE)
comp.set_editor_property('intensity_units',u.LightUnits.LUMENS);comp.set_intensity(62.)
comp.set_light_color(u.LinearColor(.45,.45,1.,1));comp.set_attenuation_radius(430.)
comp.set_editor_property('source_width',42.);comp.set_editor_property('source_height',155.)
comp.set_editor_property('lighting_channels',u.LightingChannels(channel0=False,channel1=True,channel2=False))
comp.set_cast_shadows(True)
edge.set_actor_rotation(u.MathLibrary.find_look_at_rotation(edge.get_actor_location(),V(cx,cy,cz+119)),False)
# Distant sheet lightning briefly outlines the singer, grazing her hair and shoulder
# from the same offshore direction as the cloud channel and its reflection.
flash=sun('Distant storm | edge on the headland',(-1100,120,380),0.,(.61,.67,1.),True)
flash_binding=seq.add_possessable(flash.get_owner())
light_binding=seq.add_possessable(flash);light_binding.set_parent(flash_binding)
ft=light_binding.add_track(u.MovieSceneFloatTrack);ft.set_property_name_and_path('Intensity','Intensity');fs=ft.add_section();fs.set_range(0,N);fc=fs.get_all_channels()[0]
key(fc,0,0);key(fc,N-1,0)
for arrival in (223.75,236.82,247.22,267.10,282.9601):
 strike=round(arrival*24)
 for offset,intensity in [(-6,0),(-3,.055),(-1,.18),(0,1.83),(1,.90),(2,.38),(3,.27),(4,.79),(5,.44),(7,.16),(11,.038),(16,0)]:
  key(fc,strike+offset,intensity*(1.05 if arrival>280 else .33))
gb=seq.add_possessable(glade_flash.get_owner());lb=seq.add_possessable(glade_flash);lb.set_parent(gb)
gt=lb.add_track(u.MovieSceneFloatTrack);gt.set_property_name_and_path('Intensity','Intensity');gs=gt.add_section();gs.set_range(0,N);gc=gs.get_all_channels()[0]
key(gc,0,0);key(gc,N-1,0)
for arrival in (7.9,76.6,90.3):
 for dt,power in [(-9,0),(-4,300),(0,7400),(2,2600),(5,4100),(10,1050),(19,0)]:key(gc,round(arrival*24)+dt,power)
anim=load(B+'/Performance/A_Lhaeira_Littoral');sk.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE);sk.set_animation(anim)
s=bind.add_track(u.MovieSceneSkeletalAnimationTrack).add_section();s.set_range(0,N);p=s.params;p.animation=anim;s.params=p
haircode=(SETS/'RefluxCity/TheRuby/SensualPrime/Authoring/handoff_cast.py').read_text()
scope=dict(u=u,UE=UE,A=A,load=load)
exec(haircode[haircode.index('def bind(seq,obj)'):haircode.index('def assign(sk,slot,mat)')],scope)
for tag,layer in [('mantle','Mantle'),('flyaways','Wisps')]:
 g='GR_Lhaeira_Ruby'+layer;release=.97 if layer=='Wisps' else .81
 air=load(B+'/Performance/TidalGuard'+layer+'air_strands_cache')
 gc=scope['groom'](char,seq,'Lhaeira | coastal '+tag,RUBY+'/'+g,load(SC+'M_VioletSilk'),air,u.Transform(),[(0,FLOAT,release,0),(FLOAT,CLIFF,.65 if layer=='Mantle' else .72,0),(CLIFF,N,release,0)])
 gc.get_owner().tags=['TidalReach']
 from ending_groom import apply as set_wind
 set_wind(seq,gc,layer)
from fitted_locks import install as install_front_locks
install_front_locks(seq,char)
s=seq.add_track(u.MovieSceneAudioTrack).add_section();s.set_sound(load(NWPATH+'/Performance/SW_TheDoorBeneathTheNight'));s.set_range(0,N)
track=seq.add_track(u.MovieSceneMaterialParameterCollectionTrack);track.set_editor_property('mpc',load(BE+'MPC_BeachTime'));s=track.add_section();s.set_range(0,N)
for f in (0,N):s.add_scalar_parameter_key('TideSeconds',u.FrameNumber(f*1000),f/24,u.MovieSceneKeyInterpolation.LINEAR)
# Composite contact and lingering wet impressions in the shore surface. These are
# evaluated at the same display frames as the actor, even across the camera changes.
pad_track=seq.add_track(u.MovieSceneMaterialParameterCollectionTrack);pad_track.set_editor_property('mpc',load(SC+'MPC_ContactSand'))
pads=pad_track.add_section();pads.set_range(0,N)
for j,name in enumerate(('Left','Right')):
 last=None;planted=False;stamp=-1000
 for f,pair in contacts:
  x,y,z,heading,gap=pair[j];walk_on=(not grove(f)) and (f<FLOAT or f>=RETURN)
  strength=max(0.,min(1.,1-max(0.,gap+stance(f))/3.9)) if walk_on else 0.
  if strength>.78 and not planted:
   if last is not None:stamp=f;imprint=last
   planted=True
  if planted:
   if strength>.53:last=(x,y,heading)
   else:
    if last is not None:imprint=last;stamp=f
    planted=False
  prev=(imprint if stamp>=0 else (x,y,heading));fade=max(0.,1-(f-stamp)/89.)*.70 if walk_on and 0<=f-stamp<89 else 0.
  pads.add_color_parameter_key(name+'Pad',u.FrameNumber(f*1000),u.LinearColor(x,y,heading,strength),u.MovieSceneKeyInterpolation.LINEAR)
  pads.add_color_parameter_key('Last'+name,u.FrameNumber(f*1000),u.LinearColor(*prev,fade),u.MovieSceneKeyInterpolation.LINEAR)
 for f in (FLOAT,CLIFF-1):
  for param in (name+'Pad','Last'+name):
   pads.add_color_parameter_key(param,u.FrameNumber(f*1000),u.LinearColor(-90000,-90000,0,0),u.MovieSceneKeyInterpolation.LINEAR)
 # The glade and the stone have physically separate receiving materials.
 shade=mesh(name+' foot contact','/Engine/BasicShapes/Plane',materials=[NWPATH+'/Materials/M_NW_BootContact'],folder='Performance')
 shade.static_mesh_component.set_cast_shadow(False);shade.static_mesh_component.set_mobility(u.ComponentMobility.MOVABLE)
 sb,sc=transform(shade,0,N)
 for f,pair in contacts:
  xx,yy,zz,heading,gap=pair[j];strength=max(.001,min(1,1-max(0.,gap+stance(f))/5)) if grove(f) or CLIFF<=f<RETURN else .001
  for k,val in [(0,xx),(1,yy),(2,zz),(5,heading),(6,.22*strength),(7,.36*strength)]:key(sc[k],f,val)
 for f in (FLOAT,CLIFF-1):
  key(sc[6],f,.0001);key(sc[7],f,.0001)
cuts=seq.add_track(u.MovieSceneCameraCutTrack)
seq.delete_marked_frames()
for i,(a,name) in enumerate(shots):
 b=shots[i+1][0] if i+1<len(shots) else N
 cam=spawn(u.CineCameraActor,f'{i+1:02} | {name}',folder='Coverage');cc=cam.get_cine_camera_component()
 film=cc.filmback;film.sensor_width=36;film.sensor_height=15.1875;cc.filmback=film
 cc.set_editor_property('constrain_aspect_ratio',False)
 if name=='cliffface':
  grade=cc.post_process_settings;grade.set_editor_property('override_auto_exposure_bias',True);grade.set_editor_property('auto_exposure_bias',-.82 if a<24*275 else -.94)
  cc.post_process_settings=grade;cc.post_process_blend_weight=1.
 if name.startswith('water'):
  grade=cc.post_process_settings
  grade.set_editor_property('override_color_gain',True);grade.set_editor_property('color_gain',u.Vector4(.69,.78,.99,1.))
  cc.post_process_settings=grade;cc.post_process_blend_weight=1.
 focus=cc.focus_settings;focus.focus_method=u.CameraFocusMethod.MANUAL;cc.focus_settings=focus
 cb,cch=transform(cam,a,b);cut=cuts.add_section();cut.set_range(a,b);cut.set_camera_binding_id(seq.get_binding_id(cb))
 optics=seq.add_possessable(cc);optics.set_parent(cb)
 ft=optics.add_track(u.MovieSceneFloatTrack);ft.set_property_name_and_path('ManualFocusDistance','FocusSettings.ManualFocusDistance');fs=ft.add_section();fs.set_range(a,b);fc=fs.get_all_channels()[0]
 last=None
 for f in sorted({a,b-1,*range(a,b,5)}):
  pos,aim,lens,iris=camera(name,f,(a,b));v=V(*pos);w=V(*aim);rot=u.MathLibrary.find_look_at_rotation(v,w);yaw=rot.yaw
  if last is not None:yaw=last+(yaw-last+180)%360-180
  last=yaw
  for c,val in zip(cch,(*pos,0,rot.pitch,yaw)):key(c,f,val)
  key(fc,f,(v-w).length())
  if f==a:
   cam.set_actor_location_and_rotation(v,rot,False,True);cc.current_focal_length=lens;cc.current_aperture=iris
   focus=cc.focus_settings;focus.manual_focus_distance=(v-w).length();cc.focus_settings=focus
   if i==0:UE.set_level_viewport_camera_info(v,rot)
for frame,label in [(0,'The tidal forest'),(FLOAT,'Back-float among the lantern kelp'),(CLIFF,'Stormward headland'),(RETURN,'The shattered moon')]:
 mark=u.MovieSceneMarkedFrame();mark.frame_number=u.FrameNumber(frame);mark.label=label;seq.add_marked_frame(mark)
from cliff_crane import install as install_cliff_crane
install_cliff_crane(seq)
from moonward_stage import install as place_moonward_plants
place_moonward_plants(seq)
from portrait_motes import protect_portrait
protect_portrait(seq,{a.get_actor_label():a for a in A.get_all_level_actors()},u)
sa=spawn(u.LevelSequenceActor,'Nightwood | ending sequence',folder='Performance');sa.set_sequence(seq)
p=sa.playback_settings;p.auto_play=True;p.hide_hud=True;p.hide_player=True;sa.set_editor_property('playback_settings',p)
spawn(u.PlayerStart,'Coast preview',(-430,180,90),'Performance')
save(seq);assert L.save_current_level()
for n,width,step in [('Proof',1280,131),('Final',1920,1)]:
 cfg=make('MRQ_Tide'+n,'Performance',u.MoviePipelinePrimaryConfig,u.MoviePipelinePrimaryConfigFactory)
 o=cfg.find_or_add_setting_by_class(u.MoviePipelineOutputSetting);o.output_directory=u.DirectoryPath(str(ROOT/('Frames'+n)));o.output_resolution=u.IntPoint(width,round(width*27/64));o.file_name_format='{frame_number}';o.zero_pad_frame_numbers=6;o.output_frame_step=step;o.use_custom_frame_rate=True;o.output_frame_rate=u.FrameRate(24,1);o.flush_disk_writes_per_shot=True
 cfg.find_or_add_setting_by_class(u.MoviePipelineDeferredPassBase);cfg.find_or_add_setting_by_class(u.MoviePipelineImageSequenceOutput_JPG)
 aa=cfg.find_or_add_setting_by_class(u.MoviePipelineAntiAliasingSetting);aa.spatial_sample_count=1;aa.temporal_sample_count=1;aa.engine_warm_up_count=16;aa.render_warm_up_count=8;aa.override_anti_aliasing=False
 game=cfg.find_or_add_setting_by_class(u.MoviePipelineGameOverrideSetting);game.cinematic_quality_settings=False;game.use_lod_zero=False
 cv=cfg.find_or_add_setting_by_class(u.MoviePipelineConsoleVariableSetting)
 for k,v in {'r.AntiAliasingMethod':2,'r.ScreenPercentage':100,'r.Shadow.Virtual.Enable':0,'r.ShadowQuality':4,'r.Shadow.MaxResolution':2048,'r.Lumen.DiffuseIndirect.Allow':0,'r.Lumen.Reflections.Allow':0,'r.VolumetricFog':0,'r.MotionBlurQuality':3,'r.DepthOfFieldQuality':3,'r.HairStrands.Visibility.MSAA.MeanSamplePerPixel':.68,'r.HairStrands.Visibility.Compute.MeanSamplePerPixel':.72,'r.Streaming.PoolSize':1800}.items():cv.add_or_update_console_variable(k,float(v))
 save(cfg)
print('TIDAL_STAGE_READY',N,len(shots))
