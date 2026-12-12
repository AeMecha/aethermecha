from pathlib import Path
import unreal as u,sys,math,random
D=Path(__file__).resolve().parents[1];sys.path.insert(0,str(D/'Authoring'))
from photography import lens,shots,ease
from transit import kiln_local_x,lower_shuttle_x
import display_stage,gate_stage,station_air
B='/Game/AetherMecha/Environments/RefluxCity/OpeningDream';TUN='/Game/AetherMecha/Environments/RefluxCity/DreamsTunnel/Materials/M_DT_'
render=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/StationAir')
E=u.EditorAssetLibrary;A=u.get_editor_subsystem(u.EditorActorSubsystem);levels=u.get_editor_subsystem(u.LevelEditorSubsystem);tools=u.AssetToolsHelpers.get_asset_tools();U=u.get_editor_subsystem(u.UnrealEditorSubsystem)
V=u.Vector;R=u.Rotator;N=1992;rng=random.Random(17604);cache={}
def asset(p):
 if p not in cache:cache[p]=u.load_asset(p)
 assert cache[p],p
 return cache[p]
def spawn(cls,n,p=(0,0,0),rot=None,folder='City'):
 a=A.spawn_actor_from_class(cls,V(*p),rot or R());a.set_actor_label(n);a.tags=['OpeningDream'];a.set_folder_path(folder);return a
def mesh(n,which,p,scale=(1,1,1),yaw=0,folder='City',override=None):
 a=spawn(u.StaticMeshActor,n,p,R(yaw=yaw),folder);c=a.static_mesh_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_static_mesh(asset(which if which[0]=='/' else B+'/District/SM_'+which))
 if override:c.set_material(0,asset(override))
 a.set_actor_scale3d(V(*scale));a.set_actor_enable_collision(False);return a
M=B+'/Materials/M_'
def local_mist(n,p,half,material,folder):
 a=mesh(n,'/Engine/BasicShapes/Cube',p,tuple(x/50 for x in half),folder=folder,override=M+material);a.static_mesh_component.set_cast_shadow(False);return a
mapname=B+'/L_OpeningDream'
if E.does_asset_exist(mapname):
 assert levels.load_level(mapname)
 for a in A.get_all_level_actors():
  if 'OpeningDream' in map(str,a.tags):A.destroy_actor(a)
else:assert levels.new_level(mapname,False)
world=U.get_editor_world()
for m,n in [('EnclosingKarst','Enclosing karst | floor, walls and ceiling'),('HangingCathedrals','Great fluted stalactites'),('RevealFissure','Shadow across the Bellows'),('VaultFringe','Dripstone curtains'),('StoneButtresses','Natural limestone buttresses'),('PeripheralGalleries','Drift galleries in the far walls'),('BlockSignals','Two railway block signal circuits'),('CableGalleries','The deep power catenaries'),('LowerWard','The streets below')]:
 a=mesh(n,m,(0,0,0),folder='Foundations')
 if m in ('EnclosingKarst','HangingCathedrals','VaultFringe','StoneButtresses','RevealFissure'):
  a.static_mesh_component.set_editor_property('lighting_channels',u.LightingChannels(channel0=True,channel1=True,channel2=False))
mesh('The Bellows | district heat exchange','Exchange',(-3550,10830,0),folder='The Bellows')
def instances(n,meshname,placements):
 name='FT_'+n;p=B+'/District/'+name
 ft=E.load_asset(p) if E.does_asset_exist(p) else tools.create_asset(name,B+'/District',u.FoliageType_InstancedStaticMesh,u.FoliageType_InstancedStaticMeshFactory())
 ft.set_editor_property('mesh',asset(B+'/District/SM_'+meshname));E.save_loaded_asset(ft,False)
 u.InstancedFoliageActor.remove_all_instances(world,ft)
 if placements:u.InstancedFoliageActor.add_instances(world,ft,[u.Transform(V(*p),R(yaw=y),V(*s)) for p,y,s in placements])
places=[[] for i in range(12)]
for j in range(-4,15):
 for i in range(-11,12):
  x=i*24+rng.uniform(-5.8,5.8);y=j*24+rng.uniform(-3.6,3.6)
  if abs(y-55)<12 or abs(x-65)<10 or (x+35.5)**2+(y-108.3)**2<20**2 or rng.random()<.09:continue
  kind=rng.randrange(9);h=rng.uniform(28,106)
  if y>88 and rng.random()<.19:h=rng.uniform(109,147)
  if y<41 and abs(x)<54:h=min(74,h)
  if y<0:h=min(70,h)
  if y>160 and rng.random()<.30:h*=.63
  if (i*19+j*11)%13 in (0,2,3,7,9):kind=9+(i+j*3)%3
  places[kind].append(((100*x,100*y,-15070),rng.choice([-3,0,0,2,90,90,92]),(rng.uniform(.78,1.25),rng.uniform(.76,1.3),h/(60 if kind%3==1 else 53))))
# Quays extend behind the first camera. Their irregular outer boundary meets the rock.
back=random.Random(5914)
for j in range(11):
 for i in range(-11,12):
  x=i*23+back.uniform(-6,6);y=-115-j*22+back.uniform(-6,6)
  if ((x/319)**2+((y-42)/385)**2)>.93 or back.random()<.18:continue
  kind=back.randrange(12);height=back.uniform(50,119)
  if y<-140 and back.random()<.25:height=back.uniform(118,149)
  places[kind].append(((100*x,100*y,-15100),back.choice([0,4,91,94]),(back.uniform(.81,1.28),back.uniform(.86,1.34),height/(60 if kind%3==1 else 53))))
# Cut a corridor at the interchange, leave the wider street grid in its original position.
homes=[];markets=[]
for k,rows in enumerate(places):
 kept=[]
 for j,(p,yaw,size) in enumerate(rows):
  x,y=p[0]/100,p[1]/100
  if 139<y<169 and -94<x<50 or 108<y<128 and 49<x<84:continue
  if 168<y<330 and -94<x<44:size=(size[0],size[1],min(size[2],1.80))
  if any(abs(x-xx)<wx and abs(y-yy)<wy for xx,yy,wx,wy in [(35,48,14,10),(47,55,11,9),(17,169,11,9)]):continue
  if (k==11 and j%4!=0) or (k in (0,3,6) and j%4==1):
   homes.append((p,yaw,(size[0],size[1],min(2.5,size[2]*1.13))))
  else:
   kept.append((p,yaw,size))
   if k in (0,3,6,11) and j%3==0 and abs(y-55)>18 and abs(x-65)>15:
    markets.append(((p[0]+720,p[1]-590,p[2]),yaw,(.74,.77,1.)))
 places[k]=kept
instances('TerracedHomes','KG_TerracedHomes',homes)
instances('MarketFrontages','KG_MarketArcade',markets)
mesh('Kiln Gate | four flights and transfer galleries','KG_Interchange',(0,0,0),folder='Kiln Gate')
car=mesh('Kiln Gate | service lift','Fleet_ServiceCabin',(3580,4840,-5906),folder='Kiln Gate')
mesh('The Bellows | riveted copper crown','KG_BellowsCrown',(-3550,10830,0),folder='The Bellows')
mesh('Twin lift towers | suspended headhouse','KG_LanternGate',(1700,16900,-7100),folder='Civic lifts')
mesh('Headworks foundations','KG_Underbuild',(1700,16900,-15100),(1.32,1.55,80),folder='Civic lifts')
mesh('West pump gallery | manifold into bedrock','KG_RockPumps',(-11100,12180,-3400),folder='West pumps')
for i,(x,y,z) in enumerate([(46.,55.,-59.1),(29.5,70.,-67.8),(-13.,83.,-79.5)]):
 mesh('Night arcade | gallery %d'%i,'KG_MarketArcade',(100*x,100*y,100*z),folder='Market galleries')
 mesh('Night arcade | transfer structure %d'%i,'KG_Underbuild',(100*x,100*y,-15100),(1.09,1.14,z+151.),folder='Market galleries')
for i,p in enumerate(places):instances('District%02d'%i,('DistrictBlock%02d'%i if i<9 else ['Retorts','SawtoothKilns','LiftTower'][i-9]),p)
way=[]
for i in range(-11,12):way.append(((2000*i,5650,-4520),0,(1,1,1)))
for i in range(-5,20):way.append(((6500,2000*i,-7200),90,(1,1,1)))
instances('Viaducts','ElevatedWay',way)
# The bridge crossing below the Bellows connects two occupied building terraces.
bridge_origin=(-1550,10400,-5730);heading=math.radians(-5.)
mesh('Bellows shift crossing','Skywalk',bridge_origin,(1.3,1,1),-5,'Footbridges')
for sign in (-1,1):
 x=bridge_origin[0]+sign*math.cos(heading)*2000
 y=bridge_origin[1]+sign*math.sin(heading)*2000
 mesh('Bellows crossing | service lobby','KG_MarketArcade',(x,y+320,-5740),(.52,.70,.75),folder='Footbridges')
 mesh('Bellows crossing | lower floors','KG_Underbuild',(x,y+320,-15100),(.58,.71,93.6),folder='Footbridges')
for x in range(-19500,20500,2500):
 mesh('Riveted viaduct pier','/Engine/BasicShapes/Cylinder',(x,5650,-9870),(2.9,3.7,105),folder='Viaducts',override=TUN+'Concrete')
for y in range(-6500,35500,3000):mesh('Outer line | foundation','/Engine/BasicShapes/Cylinder',(6500,y,-11100),(2.75,2.95,77),folder='Viaducts',override=TUN+'Concrete')
mesh('Kiln Gate | platform 04','Platform',(0,5230,-4470),folder='Kiln Gate')
for label,sign,p,scale in [('Transfer gallery | way to the outer line','OuterRing',(3580,4569,-5524),.99),('Station name over passengers','KilnGate',(-1400,5186,-4139),1.36),('Eastward platform','OuterRing',(1400,5186,-4139),1.36),('Furnace makers mark','Bellows',(-3550,9930,-3560),3.2),('Reflux line portal','OuterRing',(7490,9010,-5035),3.2)]:
 a=mesh(label,'EnamelSign',p,(scale,scale,scale),folder='District lettering');component=a.static_mesh_component
 for i,n in enumerate(component.get_material_slot_names()):
  if str(n)=='KilnGate':component.set_material(i,asset(M+sign))

mesh('Kiln Gate | jointed boarding deck','Fleet_BoardingDeck',(0,0,0),folder='Kiln Gate')
mesh('Kiln Gate | east rock arch','Fleet_RockArch',(-355,0,0),folder='Kiln Gate')
displays=display_stage.place(mesh,lambda n:asset(M+n),u)
def textsign(n,p,s,size,yaw,color):
 a=spawn(u.TextRenderActor,n,p,R(yaw=yaw),'District lettering');c=a.text_render;c.set_text(s);c.set_world_size(size);c.set_horizontal_alignment(u.HorizTextAligment.EHTA_CENTER);c.set_text_render_color(u.Color(*color,255));return a
#textsign('Platform enamel | Kiln Gate',(-1400,5264,-4145),'K I L N   G A T E     /     0 4',34,-90,(255,196,105))
#textsign('Platform enamel | Reflux local',(1400,5264,-4145),'R E F L U X    L O C A L',33,-90,(142,220,241))
# Practical display lettering faces the waiting platform from across the line.
#textsign('West sign | foundry district',(-3400,9960,-3740),'B E L L O W S',88,-90,(244,153,71))
local_mist('Suspended vapor | rising and falling crosscurrents',(0,-20,-31),(373,460,134),'DreamCurrent','Cloud')
face_cloud=local_mist('Cloud crest | below Jay’s cheek',(-16,56,20),(66,44,36),'EyeCloud','Cloud')
face_cloud.static_mesh_component.set_editor_property('translucency_sort_priority',2)
local_mist('Contact mist | through the fingers',(-12,73,12.25),(36,21,9),'FingerWisp','Cloud')
local_mist('Contact mist | on the near hip',(13,-12,6.3),(31,55,13),'ClothEdgeMist','Cloud')
for i,(x,y,z,r,h) in enumerate([(-11100,11980,-2180,240,470),(-3800,10910,-540,188,485),(-4050,10920,-1060,145,380),(4700,14900,-4280,335,850),(-12350,15700,-3390,420,840),(2040,8080,-7650,170,420),(14800,26200,-6100,375,950)]):
 local_mist('District exhaust %02d'%i,(x,y,z),(r,r*.87,h),'Steam','Ventilation')
# Cavern weather hangs at several different pressure levels. Leave gaps along the two rail lines.
weather=[]
banks=[
 ('Drift to port',(4.6,6.8,-1.7),(3.7,1.6,.55)),('Near shoulder of fog',(-5.6,7.8,-2.1),(4.1,2.6,.72)),
 ('Crosswind behind Jay',(2.4,-10.8,-1.3),(6.4,2.3,.80)),('Edge of the cloud shelf',(-11.9,-6.4,-3.6),(7.4,3.8,1.14)),
 ('Upper current',(15.4,19,-5.7),(11.2,5.8,1.9)),('Drift off the lower ward',(-15,27,-6.3),(12.1,7.2,2.2)),
 ('Roof inversion',(59,101,-42),(31,19,12)),('Condensation on the far folds',(-79,153,-44),(47,24,19)),
 ('Western valley',(-32,65,-22),(17,9,4)),('Viaduct basin',(33,67,-69),(37,18,9.4)),
 ('Return current',(54,-76,-21),(32,20,5.2)),('Reverse valley',(-38,-62,-24),(35,17,5.6)),
 ('The Bellows exhaust belt',(-48,142,-35),(36,10,4.8)),('North fault mist',(79,192,-52),(59,24,14)),
 ('Far ridge west',(-117,238,-59),(67,21,16)),('Far ridge east',(34,261,-57),(59,19,14)),
 ('The lower sea',(-86,40,-87),(63,21,6)),('Before the old piers',(104,62,-58),(38,13,5.7))]
for name,p,half in banks:
 actor=local_mist(name,tuple(v*100 for v in p),(half[0]*100,half[1]*100,half[2]*132),'CavernMist','Cavern weather')
 weather.append((actor,p,max(half)))
for label,model in [('Dust caught in the updraft','CloudMotes'),('Mineral dust over the districts','CavernMotes')]:
 actor=mesh(label,model,(0,0,0),folder='Suspended dust');actor.static_mesh_component.set_cast_shadow(False)
fog=spawn(u.ExponentialHeightFog,'Air between districts',(0,0,-12100),folder='Lighting').component
for k,v in dict(fog_density=.028,fog_height_falloff=.069,start_distance=325.,fog_max_opacity=.76,fog_inscattering_luminance=u.LinearColor(.009,.017,.031,1)).items():fog.set_editor_property(k,v)
fog.set_second_fog_density(.007);fog.set_second_fog_height_falloff(.12);fog.set_second_fog_height_offset(7700.)
fog.set_volumetric_fog(True);fog.set_volumetric_fog_distance(23500.);fog.set_volumetric_fog_extinction_scale(.63);fog.set_volumetric_fog_scattering_distribution(.39)
post=spawn(u.PostProcessVolume,'Cavern exposure and optical title',folder='Lighting');post.set_editor_property('unbound',True);pp=post.get_editor_property('settings')
for k,v in dict(dynamic_global_illumination_method=u.DynamicGlobalIlluminationMethod.NONE,reflection_method=u.ReflectionMethod.NONE,auto_exposure_min_brightness=0.,auto_exposure_max_brightness=0.,auto_exposure_bias=-.34,bloom_intensity=.32,vignette_intensity=.18,motion_blur_amount=.06,ambient_occlusion_intensity=.88).items():pp.set_editor_property('override_'+k,True);pp.set_editor_property(k,v)
post.set_editor_property('settings',pp);post.add_or_update_blendable(asset(M+'OpeningTitle'),1.)
def lamp(n,cls,p,target,val,color,width=100):
 a=spawn(cls,n,p,u.MathLibrary.find_look_at_rotation(V(*p),V(*target)),'Lighting');l=a.light_component;l.set_mobility(u.ComponentMobility.MOVABLE);l.set_intensity(val);l.set_light_color(u.LinearColor(*color,1))
 if cls==u.RectLight:
  l.set_editor_property('source_width',width);l.set_editor_property('source_height',width*.62);l.set_editor_property('attenuation_radius',1350);l.set_cast_shadows(False)
 else:l.set_cast_shadows(False)
 l.set_volumetric_scattering_intensity(.035 if cls==u.DirectionalLight else .13)
 return a
lamp('Cold light between the rock shoulders',u.DirectionalLight,(-420,540,310),(0,0,0),.103,(.32,.48,.72))
lamp('Furnace light from the eastern district',u.DirectionalLight,(450,310,-210),(0,0,0),.054,(1,.46,.21))
# Platform luminaires cast warm downward pools onto the waiting figures and cool side light onto passing carriages.
for i,x in enumerate([-1850,-1050,-250,560,1440,2130]):
 a=lamp('Platform practical %d'%i,u.RectLight,(x,5160,-4078),(x,5140,-4470),160,(.55,.74,1.),168)
 a.light_component.set_editor_property('attenuation_radius',960)
for i,x in enumerate([-1130,880]):
 lamp('Rail-side wash %d'%i,u.RectLight,(x,4790,-4240),(x,5660,-4350),130,(.39,.69,.86),280)
station_air.station(mesh,lamp,spawn,local_mist)
veil=gate_stage.place(mesh,lamp,local_mist,u)
keylight=lamp('Moving cyan on his cheek',u.RectLight,(-48,132,33),(0,54,26),5.7,(.33,.71,1.),100)
amber=lamp('Kiln reflection on the fringe',u.RectLight,(70,70,-14),(0,53,25),3.3,(1,.50,.23),98)
rim=lamp('Violet back edge',u.RectLight,(-17,-120,95),(0,30,26),4.2,(.58,.43,.79),122)
# Light reflected from boiler houses and cold pump galleries grazes the formations above them.
grazers=[]
for name,pos,target,cd,col,width in [
 ('Warm return steam',(-46,103,-47),(-54,105,8),11800,(1.,.43,.20),8),
 ('Kiln Gate east lamps',(35,78,-42),(35,85,9),17200,(.30,.68,.91),9),
 ('The far spillway',(74,147,-34),(65,168,19),18500,(.38,.60,.98),10),
 ('Outer ring substation',(-90,175,-31),(-110,203,13),13500,(.95,.48,.26),11),
 ('Night shift galleries',(-67,-82,-36),(-76,-114,10),18500,(.28,.53,.86),12),
 ('Western foundry',(51,-119,-35),(26,-140,10),11800,(.97,.53,.31),10),
 ('Service shaft',(106,-77,-46),(96,-91,6),13000,(.36,.57,.90),8)]:
 a=lamp(name,u.RectLight,tuple(v*100 for v in pos),tuple(v*100 for v in target),cd,col,width*100)
 a.light_component.set_editor_property('attenuation_radius',11300.)
 a.light_component.set_editor_property('lighting_channels',u.LightingChannels(channel0=False,channel1=True,channel2=False));grazers.append((a,cd*(.045 if len(grazers)<4 else .027)))
# Emitters sit on the exchanger ring, transit canopy and district roofs; shadowed
# louvers and structural steel shape the light before it reaches the facades.
practicals=[]
def flood(name,p,aim,power,col,cone,hot=False):
 pos=tuple(v*100 for v in p);target=tuple(v*100 for v in aim)
 r=u.MathLibrary.find_look_at_rotation(V(*pos),V(*target))
 housing=mesh(name+' | housing','ShiftFlood',pos,folder='City practicals')
 housing.set_actor_rotation(r,False)
 comp=housing.static_mesh_component
 if col[2]>col[0]:
  for i,slot in enumerate(comp.get_material_slot_names()):
   if str(slot)=='Amber':comp.set_material(i,asset(M+'Ice'))
 delta=V(*target)-V(*pos);direction=delta/max(delta.length(),.001)
 origin=V(*pos)+direction*13
 light=spawn(u.SpotLight,name,origin.to_tuple(),r,'City practicals')
 l=light.light_component;l.set_mobility(u.ComponentMobility.MOVABLE);l.set_intensity_units(u.LightUnits.CANDELAS)
 l.set_intensity(power);l.set_light_color(u.LinearColor(*col,1));l.set_outer_cone_angle(cone);l.set_inner_cone_angle(cone*.59)
 l.set_editor_property('source_radius',16. if hot else 10.);l.set_editor_property('attenuation_radius',max(1400.,(V(*target)-V(*pos)).length()*1.85))
 l.set_cast_shadows(True);l.set_shadow_bias(.40);l.set_cast_volumetric_shadow(hot);l.set_volumetric_scattering_intensity(.70 if hot else .32)
 practicals.append((light,power,hot));return housing,light
flood('The Bellows | copper rake',(-46.1,103.0,-39.8),(-37.4,101.4,-28.8),2350,(1.,.43,.20),40,True)
flood('The Bellows | white arc',(-25.8,101.8,-39.72),(-34.2,102.8,-24.7),3100,(.50,.77,1.),32,True)
flood('Signal gantry | long throw',(-17.0,53.9,-40.8),(-35.6,100.3,-35.4),5500,(1.,.58,.31),19,True)
flood('Down line canopy',(18.8,53.9,-40.8),(6,55.4,-45.6),140,(.42,.74,1.),28)
sweep=flood('Lift headhouse | inspecting the western vault',(35.8,48.4,-28.),(5.,109.,11.),3600,(.46,.64,.79),20.)
flood('Market arcade | closing shift',(46.,50.6,-56.05),(43.,49.6,-60.),95,(.92,.50,.24),38.)
flood('West pump | service grille',(-111.,117.4,-33.3),(-108.,135.,-23.),680,(1.,.48,.24),32.)
# Broad bounce comes from the market windows and lower station concourse.
for label,pos,look,power,col,width,radius in [
 ('Transfer stairs | wash from the upper landing',(28.5,48.,-40.85),(27.,48.4,-55.),860,(.77,.57,.39),5.,2200.),
 ('Retail glazing | light on the steel galleries',(45.4,50.1,-55.6),(30.,47.,-50.),1430,(.54,.40,.49),6.,3070.),
 ('Transit light on the lower floors',(17.,54.,-49.),(23.,71.,-62.),2150,(.37,.56,.68),8.,3900.),
 ('Reflected heat on Bellows crown',(-38.,100.8,-32.),(-36.,108.3,-17.),1890,(.95,.48,.27),6.,2070.),
 ('Pump inspection deck',(-111.,116.,-32.),(-111.,126.,-24.),680,(.50,.64,.74),5.,1560.)]:
 a=lamp(label,u.RectLight,tuple(v*100 for v in pos),tuple(v*100 for v in look),power,col,width*100)
 a.light_component.set_editor_property('attenuation_radius',radius)
# The tube and phosphor colors spill onto their mounting brackets and walkways.
for label,p,aim,power,color,width,radius in [
 ('Kiln Gate neon on canopy',(645,4805,-3674),(645,5165,-4010),150,(.06,.25,.96),920,830),
 ('Night market neon on awnings',(4590,4925,-5530),(4590,5180,-5585),115,(.80,.22,.47),610,670),
 ('Departures board on tower',(2215,9020,-3815),(2215,9380,-3930),175,(.21,.69,.63),950,800),
 ('Relay glass on west wall',(-5290,8840,-3980),(-5290,9190,-4130),28,(.10,.79,.52),215,690),
 ('Canary lens on parapet',(2210,9800,-2770),(2210,9840,-3030),69,(.19,.62,.93),195,660)]:
 a=lamp(label,u.RectLight,p,aim,power,color,width);a.set_folder_path('City displays / Practical lights');a.light_component.set_editor_property('specular_scale',.06)
 a.light_component.set_editor_property('attenuation_radius',float(radius))
for j,(x,y) in enumerate([(22,113),(69,162),(-74,81),(-112,182),(103,-133),(-97,-134)]):
 near=sorted(((math.hypot(p[0]/100-x,p[1]/100-y),k,p,scale) for k,rows in enumerate(places) for p,angle,scale in rows),key=lambda v:v[0])
 _,k,p,scale=near[0];_,k2,target,sc2=next(r for r in near[1:] if r[0]>26)
 heights=[53,60,53,53,60,53,53,60,53,42,25,40]
 base=(p[0]/100,p[1]/100,p[2]/100+heights[k]*scale[2]+.7)
 target=(target[0]/100,target[1]/100,target[2]/100+heights[k2]*sc2[2]*.83)
 flood('Ward roof arc %02d'%j,base,target,980 if j<4 else 510,(.31,.61,.85) if j%2 else (.98,.51,.24),28)
jay=spawn(u.SkeletalMeshActor,'Jay | before Reflux',(0,0,0),folder='Performance');c=jay.skeletal_mesh_component;c.set_skeletal_mesh_asset(asset(B+'/Performance/JayCinema_v4/SK_Jay_OpeningCinema_v4'));c.set_forced_lod(0);c.set_editor_property('visibility_based_anim_tick_option',u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
from cloud_performance import assign_iris
assign_iris(c,B)
anim=asset(B+'/Performance/A_Jay_Above_Reflux_FirstLight');c.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE);c.set_animation(anim)
c.set_editor_property('enable_update_rate_optimizations',False);c.set_editor_property('force_mip_streaming',True)
seqname='LS_OpeningDream';sp=B+'/Edit/'+seqname
seq=E.load_asset(sp) if E.does_asset_exist(sp) else tools.create_asset(seqname,B+'/Edit',u.LevelSequence,u.LevelSequenceFactoryNew())
for tr in list(seq.get_tracks()):seq.remove_track(tr)
for b in list(seq.get_bindings()):b.remove()
seq.set_display_rate(u.FrameRate(24,1));seq.set_playback_start(0);seq.set_playback_end(N);seq.set_work_range_start(0);seq.set_work_range_end(83);seq.set_view_range_start(0);seq.set_view_range_end(83)
jaybind=seq.add_possessable(jay)
compbind=seq.add_possessable(c);compbind.set_parent(jaybind)
lt=compbind.add_track(u.MovieSceneIntegerTrack);lt.set_property_name_and_path('ForcedLodModel','ForcedLodModel');ls=lt.add_section();ls.set_range(0,N);lc=ls.get_all_channels()[0];lc.set_default(1)
for frame,level in [(0,1),(1080,2),(1284,1),(1440,2),(1776,1)]:lc.add_key(u.FrameNumber(frame),level)
sec=jaybind.add_track(u.MovieSceneSkeletalAnimationTrack).add_section();sec.set_range(0,N);params=sec.params;params.animation=anim;sec.params=params
def key(ch,f,v):ch.add_key(u.FrameNumber(round(f)),float(v),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
def xf(a,lo=0,hi=N):
 b=seq.add_possessable(a);s=b.add_track(u.MovieScene3DTransformTrack).add_section();s.set_range(lo,hi);ch=s.get_all_channels();rot=a.get_actor_rotation()
 for c,v in zip(ch,[*a.get_actor_location().to_tuple(),rot.roll,rot.pitch,rot.yaw,*a.get_actor_scale3d().to_tuple()]):c.set_default(v)
 return b,ch
def floated(bind,comp,n,path,lo=0,hi=N):
 cb=seq.add_possessable(comp);cb.set_parent(bind);tr=cb.add_track(u.MovieSceneFloatTrack);tr.set_property_name_and_path(n,path);s=tr.add_section();s.set_range(lo,hi);return s.get_all_channels()[0]
def xyz(ch,frame,p):
 for i,v in enumerate(p):key(ch[i],frame,v)
# The lower shuttle crosses the shaft well beneath Jay, on its own rail deck.
shuttle=mesh('Shaft line | lower passenger shuttle','Fleet_Branch',(lower_shuttle_x(0),2250,-6230),folder='Transit')
_,sh=xf(shuttle)
for f in range(0,N+1,6):xyz(sh,f,(lower_shuttle_x(f/24.),2250.,-6230.))
instances('ShuttleRail','ElevatedWay',[((i*2000.,2250.,-6240.),0,(1.,1.,1.)) for i in range(-3,4)])
for i,x in enumerate([-6140.,-3190.,-820.,2040.,4890.,6480.]):
 pier=mesh('Shaft line | trestle '+str(i),'/Engine/BasicShapes/Cylinder',(x,2250.,-10645.),(1.9,2.5,88.),folder='Transit',override=TUN+'Iron')
 if i in (1,2,3):
  sl=lamp('Shaft line | low rail wash '+str(i),u.RectLight,(x,1950.,-5910.),(x+290.,2250.,-6130.),355,(.39,.61,.75),214)
  sl.light_component.set_editor_property('attenuation_radius',1750.)
gate_stage.stage_traffic(mesh,xf,xyz,key,N)
display_stage.animate(displays,xf,key,xyz,u,N)
for n,actor,points in [('Cyan',keylight,[(0,.1),(3,1.2),(7,5.9),(8.65,2.6),(10.4,2.9),(12.25,4.4),(14,6.1),(20,7.7),(33,6.6),(54,5.8),(58,7.8),(75,6.6)]),('Amber',amber,[(0,.15),(5,.55),(10,1.4),(14,3.1),(18,1.7),(34,3.6),(53,3.2),(58,4.4),(75,3.3)])]:
 b,ch=xf(actor);channel=floated(b,actor.light_component,'Intensity','Intensity')
 for t,v in points:key(channel,t*24,v*.75)
 if actor==keylight:
  for t in range(0,76,2):xyz(ch,t*24,(-48+23*math.sin(.23*t),132+11*math.cos(.2*t),32+6*math.sin(.19*t)))
glance=lamp('Transit reflection in the eyes',u.RectLight,(-20,136,15),(0,58,25),.52,(.58,.79,1.),58)
glance.light_component.set_editor_property('attenuation_radius',244.);b,xy=xf(glance)
power=floated(b,glance.light_component,'Intensity','Intensity')
for t,v in [(0,.12),(5,.23),(9,.48),(13.1,.84),(16,.61),(21,.37),(50,.28),(52.44,.29),(53.3,.60),(54.18,1.10),(55.65,.77),(58.5,.47),(68,.31),(75,.31)]:
 key(power,t*24,v)
for t,x in [(0,-20),(50,-20),(52.4,-26),(54.6,-9),(57,4),(61,5),(75,5)]:
 xyz(xy,t*24,(x,136,15))
# A narrow moving reflection crosses the knuckles before the gaze changes.
slit=lamp('Blue train window | across his hand',u.SpotLight,(-28,91,31),(-31,71,13),.01,(.055,.35,1.))
sc=slit.light_component;sc.set_inner_cone_angle(5.);sc.set_outer_cone_angle(14.);sc.set_editor_property('attenuation_radius',77.);sc.set_editor_property('source_radius',1.8);sc.set_volumetric_scattering_intensity(0.)
bind,tc=xf(slit);intensity=floated(bind,sc,'Intensity','Intensity')
for f in range(0,337,2):
 t=f/24.;travel=ease((t-7.48)/3.70);xyz(tc,f,(-27.+32.*travel,91.,31.))
 key(intensity,f,2.38*ease((t-7.35)/.95)*(1.-ease((t-10.8)/1.15)))
# This furnace bounce grazes only the nearby rock as the camera passes its lip.
lip=lamp('The Bellows | borrowed amber on the near rock',u.RectLight,(520,1518,-365),(-80,1400,-360),1.,(1.,.33,.095),123)
ll=lip.light_component;ll.set_editor_property('attenuation_radius',1080.);ll.set_volumetric_scattering_intensity(.018)
lb=seq.add_possessable(lip);lc=floated(lb,ll,'Intensity','Intensity')
for t,v in [(0,0),(35.7,0),(38.0,12),(39.8,87),(40.8,136),(42.2,74),(44.8,24),(46.7,0)]:key(lc,t*24,v)
for i,(actor,p,span) in enumerate(weather):
 _,channels=xf(actor)
 for t in range(0,76,3):
  phase=i*1.71;amplitude=max(32.,span*15.)
  xyz(channels,t*24,(p[0]*100+amplitude*(math.sin(.041*t+phase)-math.sin(phase)),p[1]*100+.32*amplitude*(math.cos(.048*t+phase)-math.cos(phase)),p[2]*100+.085*amplitude*math.sin(.068*t+phase)))
# The exchange face sits outside the cylindrical boiler jacket and carries real hinged shutters.
mouth=(-3550,9985,-3330)
mesh('The Bellows | furnace throat','FurnaceMouth',mouth,folder='The Bellows')
for j in range(6):
 p=(mouth[0],mouth[1]-40,mouth[2]-101+j*40)
 a=mesh('Hot-blast louvre %d'%j,'FurnaceLouvre',p,folder='The Bellows');_,ch=xf(a)
 for t,degrees in [(0,3.),(38.9,3.),(39.5,7.),(40.08,22.),(40.6,56.),(40.99,70.),(41.4,72.),(45,62.),(54,65.),(75,60.)]:
  key(ch[3],t*24,degrees)
for x,y in [(-4610,10300),(-2580,10180)]:
 direction=V(-3550-x,10830-y,-120)
 support=mesh('Arc lamp | cantilever','/Engine/BasicShapes/Cube',(x+direction.x*.08,y+direction.y*.08,-4025),(direction.length()*.0016,.27,.23),folder='The Bellows',override=TUN+'Iron')
 support.set_actor_rotation(u.MathLibrary.find_look_at_rotation(V(0,0,0),direction),False)
for i,(actor,cd,hot) in enumerate(practicals):
 channel=floated(seq.add_possessable(actor),actor.light_component,'Intensity','Intensity')
 if hot:
  # The shutters open into the sightline as the camera crosses the fin on the 40.99 s accent.
  for t,g in [(0,.20),(34,.20),(37.6,.23),(39.15,.32),(40.0,.49),(40.65,.73),(40.99,1.05),(41.5,1.0),(44,.86),(55,.79),(65,.88),(75,.78)]:
   key(channel,t*24,cd*g)
 else:
  for t in range(76):key(channel,t*24,cd*(.86+.14*math.cos(t*.24+i*1.7)))
for actor in sweep:
 _,ch=xf(actor);origin=actor.get_actor_location()
 for f in range(0,N+1,12):
  t=f/24.;look=u.MathLibrary.find_look_at_rotation(origin,V(500.+1800*math.sin(t*.066),10900.,1100.+290*math.cos(t*.066)))
  key(ch[4],f,look.pitch);key(ch[5],f,look.yaw)
_,ch=xf(car)
for f in range(0,N+1,6):
 # Hold the elevator at each transfer level, then travel on a smooth velocity curve.
 t=f/24.;stops=[(-4,-72.02),(5,-72.02),(22,-44.75),(32,-44.75),(46,-59.06),(52,-59.06),(66,-72.02),(72,-72.02),(89,-44.75)]
 for (lo,z0),(hi,z1) in zip(stops,stops[1:]):
  if lo<=t<=hi:
   key(ch[2],f,100*(z0+(z1-z0)*ease((t-lo)/(hi-lo))));break
for i,(actor,cd) in enumerate(grazers):
 b=seq.add_possessable(actor);power=floated(b,actor.light_component,'Intensity','Intensity')
 for t in range(76):
  cycle=.86+.14*math.cos(t*.205+i*2.18)+.11*math.sin(t*.30+i)
  key(power,t*24,cd*cycle)
for n,route,yaw in [('Kiln Gate local',0,0),('Outer ring express',1,90)]:
 def pos(t):return ((kiln_local_x(t),5650,-4510) if route==0 else (6500,-3700+308*t,-7190))
 a=mesh(n,'Fleet_Local' if route==0 else 'Fleet_Express',pos(0),yaw=yaw,folder='Transit')
 _,ch=xf(a)
 for f in range(0,N+1,6 if route==0 else N):xyz(ch,f,pos(f/24.))
# Dim the station practicals for the eye-level angles. The panorama picks up
# their original output as Jay looks up from the passing cab.
for local_light in A.get_all_level_actors():
 label=local_light.get_actor_label()
 if label.startswith(('Platform practical ','Cobalt side wash ','Vault bounce ','Boarding pool ','Rail-side wash ')):
  lampcomp=local_light.light_component
  base=lampcomp.intensity
  if label.startswith(('Platform practical ','Boarding pool ')):lampcomp.set_cast_shadows(True)
  lb=seq.add_possessable(local_light);lc=floated(lb,lampcomp,'Intensity','Intensity')
  for t,k in [(0,1.),(41.,1.),(44.7,.31),(53.55,.31),(59.7,1.),(83.,1.)]:key(lc,t*24,base*k)
# A low-angle station practical travels across the cab metal and picks out the nose.
for label,origin,target,cd,col,w in [
 ('Platform lamp | leading cab rim',(1560,5335,-4155),(740,5650,-4290),175,(.52,.74,.88),175),
 ('Arch lamp | old sodium',(1375,5370,-4160),(1630,5650,-4320),129,(1.,.52,.20),90)]:
 light=lamp(label,u.RectLight,origin,target,cd,col,w)
 light.light_component.set_attenuation_radius(1320.);light.light_component.set_volumetric_scattering_intensity(.055)
for side in (-1,1):
 doors=mesh('Kiln Gate local | vestibule leaves','Fleet_Doors',(0,5509,-4510),folder='Transit')
 _,ch=xf(doors)
 for f in range(0,N+1,6):
  t=f/24.;opening=ease((t-44.)/.85)*(1.-ease((t-46.85)/.90))
  xyz(ch,f,(kiln_local_x(t)+side*(41.8+85.*opening),5508,-4510))
for y in [5566,5734]:
 mesh('Kiln Gate | expansion splice','/Engine/BasicShapes/Cube',(kiln_local_x(52.48)+335.,y,-4510),(.22,.34,.07),folder='Viaducts',override=TUN+'Iron')
for i in range(31):
 moving=i%3!=0
 if i<16:continue
 if i<21:
  moving=False
  p=(rng.uniform(-2230,2190),rng.uniform(4990,5330),-4457);delta=(rng.choice([-1,1])*rng.uniform(320,1130) if moving else 0,0,0)
  delta=(max(-2310,min(2310,p[0]+delta[0]))-p[0],0,0)
 else:
  j=i-21;x=rng.uniform(-1290,1000);p=(-1550+x,10400+x*math.tan(heading)+(-1)**i*28,-5720);delta=(450*(-1)**i,450*(-1)**i*math.tan(heading),0)
 if i<21:continue
 a=mesh('Traveler %02d'%i,'Commuter%d'%(i%4),p,yaw=(-90 if delta[0]>0 else 90) if moving else rng.uniform(-28,28),folder='Platform and bridge travelers')
 if moving:
  _,ch=xf(a);xyz(ch,0,p);xyz(ch,N,tuple(a+b for a,b in zip(p,delta)))
# Native off-duty Ruby cast, with enough clearance between the bench and platform edge.
def performer(label,model,take,p,yaw,start=0):
 a=spawn(u.SkeletalMeshActor,label,p,R(yaw=yaw),'Kiln Gate | shift change');c=a.skeletal_mesh_component
 c.set_skeletal_mesh_asset(asset(model));c.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE);clip=asset(take);c.set_animation(clip)
 tr=seq.add_possessable(a).add_track(u.MovieSceneSkeletalAnimationTrack);s=tr.add_section();s.set_range(start,N);params=s.params;params.animation=clip;s.params=params
 return a
from cab_crew import crew
crew(A,performer,mesh,lamp,asset,B)
station_air.train_optics(A,mesh,lamp,B)
gate_stage.stage_glimpse(performer,asset,u,veil,xf,xyz,key)
miners='/Game/AetherMecha/Characters/TheRuby/AnimeCast/Miners/'
for x,name,take in [(-1700,'Harlan','Listening'),(-500,'Ivo','Talking'),(700,'Tomas','Listening')]:
 take=B+'/Performance/A_PlatformWait_'+name;clip=asset(take);pose=u.AnimPoseExtensions.get_anim_pose_at_time(clip,1.,u.AnimPoseEvaluationOptions())
 def joint(n):return u.AnimPoseExtensions.get_bone_pose(pose,n,u.AnimPoseSpaces.WORLD).translation
 axis=joint('Bip01-L-Calf')-joint('Bip01-L-Thigh')
 yaw=-90-math.degrees(math.atan2(axis.y,axis.x))
 actor=performer('Off shift | '+name,miners+'SK_Ruby_Miner_'+name,take,(x,5358,-4488),yaw)
 actor.skeletal_mesh_component.set_editor_property('lighting_channels',u.LightingChannels(channel0=False,channel1=False,channel2=True))
 # Place a narrow slatted bench under this fitted seated pose.
 pelvis=joint('Bip01-Pelvis')
 off=actor.get_actor_transform().transform_location(pelvis)
 placez=off.z-13.
 for delta in [-13.,0.,13.]:
  mesh('Kiln Gate | timber seat slat','/Engine/BasicShapes/Cube',(off.x,off.y+delta,placez),(1.02,.118,.068),folder='Kiln Gate',override=TUN+'Oxide')
 for side in [-1,1]:
  leg=(placez+4458.)*.5
  mesh('Kiln Gate | anchored bench foot','/Engine/BasicShapes/Cube',(off.x+side*37,off.y,placez-leg),(.073,.249,max(.01,leg*.020)),folder='Kiln Gate',override=TUN+'Iron')
cast='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/Cast/'
for x,y,yaw in [(-2070,5075,-13),(816,5020,128)]:
 actor=performer('Waiting for the outer local','/Game/AetherMecha/Characters/TheRuby/AnimeCast/VRoid/Sample4/SK_Sample4',B+'/Performance/A_PlatformWait_Commuter',(x,y,-4459),yaw)
 actor.skeletal_mesh_component.set_editor_property('lighting_channels',u.LightingChannels(channel0=False,channel1=False,channel2=True))
for x in [-1730,-515,760]:
 side=lamp('Kiln Gate | reflected edge on passengers '+str(x),u.RectLight,(x-155,5500,-4230),(x,5250,-4330),8.,(.30,.52,.71),120)
 side.light_component.set_editor_property('attenuation_radius',660.);side.light_component.set_editor_property('lighting_channels',u.LightingChannels(channel0=False,channel1=False,channel2=True))
 # A warm canopy reflection gives the cheek, sleeve and resting hand a readable plane.
 key_fill=lamp('Platform | bounce from canopy strip '+str(x),u.RectLight,(x+76,5160,-4236),(x,5358,-4340),17.,(.80,.69,.61),104)
 key_fill.light_component.set_editor_property('attenuation_radius',545.);key_fill.light_component.set_editor_property('lighting_channels',u.LightingChannels(channel0=False,channel1=False,channel2=True))
 key_fill.light_component.set_cast_shadows(True)
# One shift worker boards the east vestibule as soon as its doors are clear.
worker=spawn(u.SkeletalMeshActor,'Crossing to the local',(-590,5220,-4461),R(yaw=-90),'Kiln Gate | shift change')
wc=worker.skeletal_mesh_component;wc.set_skeletal_mesh_asset(asset('/Game/AetherMecha/Characters/Chuck/SK_Chuck'))
wait_clip=asset(cast+'A_BarChuck');walk_clip=asset(cast+'A_ChuckWalk');wc.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE);wc.set_animation(wait_clip)
binding,wch=xf(worker);track=binding.add_track(u.MovieSceneSkeletalAnimationTrack)
for start,end,clip in [(0,37.2,wait_clip),(37.,46.8,walk_clip),(46.58,75.,wait_clip)]:
 section=track.add_section();section.set_range(round(start*24),round(end*24));params=section.params;params.animation=clip;section.params=params
for t,x,y,z,yaw in [(0,-590,5220,-4461,-90),(37,-590,5220,-4461,-90),(37.35,-564,5222,-4461,-89),(43.45,238,5329,-4461,-78),(44,290,5361,-4461,-49),(44.5,300,5391,-4461,-12),(44.86,300,5433,-4461,0),(45.30,300,5490,-4456,0),(45.68,300,5535,-4422,0),(46.56,300,5631,-4415,0),(46.80,300,5641,-4415,0)]:
 xyz(wch,t*24,(x,y,z));key(wch[5],t*24,yaw)
for f in range(47*24,N+1,6):xyz(wch,f,(kiln_local_x(f/24.)+1100,5641,-4415))
for i,(x,y,z) in enumerate([(-3550,10830,-2630),(6800,12500,-5430),(-10500,17800,-5230),(-1060,5520,-4470)]):
 mesh('Projector foot %02d'%i,'/Engine/BasicShapes/Cylinder',(x,y,z),(1.6,1.6,.8),folder='Beacon motors',override=TUN+'Iron')
 a=mesh('Sweeping light %02d'%i,'ProjectorHaze',(x,y,z+34),(1.1,1.1,1.38),folder='Beacon motors');a.static_mesh_component.set_cast_shadow(False);_,ch=xf(a)
 for t in range(0,76,1):
  key(ch[4],t*24,27+14*math.sin(.14*t+i));key(ch[5],t*24,37+42*math.sin(.085*t+i*2))
for n,label,lo,hi in [('SW_ReturningGaze_Score','strangeWorld | release into the forest',0,81),('SW_BG_City','City Below Stone | settles at the vision',0,77),('SW_BG_Breath','Jay | solitary breath',74,81),('SW_BG_Alarm','Sixth alarm | waking cut',81,83)]:
 tr=seq.add_track(u.MovieSceneAudioTrack);tr.set_display_name(label);s=tr.add_section();s.set_sound(asset(B+'/Audio/'+n));s.set_range(lo*24,hi*24)
mp=seq.add_track(u.MovieSceneMaterialParameterCollectionTrack);mp.set_editor_property('mpc',asset(B+'/Materials/MPC_Opening'));mp.set_display_name('Cloud movement, steam and typography');ms=mp.add_section();ms.set_range(0,N)
ticks=seq.get_tick_resolution();per=ticks.numerator/ticks.denominator/24
def param(s,n,f,v):s.add_scalar_parameter_key(n,u.FrameNumber(round(f*per)),v,u.MovieSceneKeyInterpolation.LINEAR)
param(ms,'Seconds',0,0);param(ms,'Seconds',N,83)
for f in range(0,N+1,6):param(ms,'LocalTrainX',f,kiln_local_x(f/24.))
for f in [0,*range(1440,1561,3),*range(1740,1777,2),N]:param(ms,'TitleOpacity',f,ease((f-1440)/120)*(1.-ease((f-1740)/36)))
cuttrack=seq.add_track(u.MovieSceneCameraCutTrack)
for i,(lo,hi,n) in sorted(enumerate(shots),key=lambda item:item[1][0]):
 lo,hi=round(lo*24),round(hi*24);p,(pitch,yaw),mm,focus,fstop=lens(i,lo/24)
 a=spawn(u.CineCameraActor,n,p,R(pitch=pitch,yaw=yaw),'Cameras');c=a.get_cine_camera_component();film=c.filmback;film.sensor_width=36;film.sensor_height=15.075;c.filmback=film;c.current_focal_length=mm;c.current_aperture=fstop
 if i in (4,10,12,13):
  pp=c.post_process_settings
  for prop,val in [('motion_blur_amount',.34),('motion_blur_max',2.),('motion_blur_target_fps',24),('bloom_intensity',.23)]:
   pp.set_editor_property('override_'+prop,True);pp.set_editor_property(prop,val)
  c.post_process_settings=pp
 fs=c.focus_settings;fs.focus_method=u.CameraFocusMethod.MANUAL;fs.manual_focus_distance=focus;c.focus_settings=fs
 b,ch=xf(a,lo,hi);s=cuttrack.add_section();s.set_range(lo,hi);s.set_camera_binding_id(seq.get_binding_id(b))
 fc=floated(b,c,'CurrentFocalLength','CurrentFocalLength',lo,hi);fd=floated(b,c,'ManualFocusDistance','FocusSettings.ManualFocusDistance',lo,hi)
 previous_yaw=yaw
 for f in sorted({*range(lo,hi,4),hi}):
  p,(pitch,yaw),mm,dist,fstop=lens(i,f/24);yaw=previous_yaw+(yaw-previous_yaw+180.)%360.-180.;previous_yaw=yaw;xyz(ch,f,p);key(ch[4],f,pitch);key(ch[5],f,yaw);key(fc,f,mm);key(fd,f,dist)
fade=seq.add_track(u.MovieSceneFadeTrack);fade.set_display_name('Opening from black');s=fade.add_section();s.set_range(-24,N);ch=s.get_all_channels()[0]
for f in [-24,0,8,*range(11,85,3),84,N]:key(ch,f,1-ease((f-8)/76))
seq.delete_marked_frames()
for t,label in [(0,'Dark / city air'),(3.4,'First cyan light'),(4.,'strangeWorld | original head'),(7.22,'First bass swell'),(18.98,'First full bass statement'),(7.25,'A train reflection crosses his knuckles'),(12.25,'His eyes follow it before his head lifts'),(21,'Along the shoulder and down the shuttle shaft'),(33,'First district'),(40.99,'Clear the fissure | furnace arc'),(45,'Platform four, looking along the local'),(49.,'Traction comes on'),(50.25,'The cab passes beneath the rock arch'),(51.75,'Inside the pressure canopy'),(53.5,'Recognition'),(60,'Full cavern | supplied wordmark begins'),(65,'Title settles | bass phrase continues'),(72.5,'Clear the title'),(74,'Something beyond the tracks'),(77,'Lhaeira among the firs'),(79.75,'She meets his eyes'),(81,'Sixth alarm'),(83,'End')]:
 m=u.MovieSceneMarkedFrame();m.frame_number=u.FrameNumber(round(t*24));m.label=label;seq.add_marked_frame(m)
assert E.save_loaded_asset(seq,False)
# Clean edit uses the same master shot bindings; only the optical wordmark curve differs.
cleanname=B+'/Edit/LS_OpeningDream_Clean'
if E.does_asset_exist(cleanname):E.delete_asset(cleanname)
clean=E.duplicate_asset(sp,cleanname)
for tr in clean.get_tracks():
 if isinstance(tr,u.MovieSceneMaterialParameterCollectionTrack):
  s=tr.get_sections()[0];s.remove_scalar_parameter('TitleOpacity');param(s,'TitleOpacity',0,0);param(s,'TitleOpacity',N,0)
E.save_loaded_asset(clean,False)
sa=spawn(u.LevelSequenceActor,'Opening Dream | master sequence',folder='Edit');sa.set_sequence(seq)
p,(pitch,yaw),*_=lens(0,0);U.set_level_viewport_camera_info(V(*p),R(pitch=pitch,yaw=yaw));assert levels.save_current_level()
for n,width,height,step,samples in [('Proof',960,402,72,1),('Review',3840,1608,1,2),('CleanTail',3840,1608,1,2),('Final',3840,1608,1,8)]:
 name='MRQ_Opening_'+n;p=B+'/Edit/'+name;cfg=E.load_asset(p) if E.does_asset_exist(p) else tools.create_asset(name,B+'/Edit',u.MoviePipelinePrimaryConfig,u.MoviePipelinePrimaryConfigFactory())
 out=cfg.find_or_add_setting_by_class(u.MoviePipelineOutputSetting);out.output_directory=u.DirectoryPath(str(render/('Frames'+n)));out.output_resolution=u.IntPoint(width,height);out.file_name_format='{frame_number}';out.zero_pad_frame_numbers=6;out.output_frame_step=step;out.output_frame_rate=u.FrameRate(24,1);out.use_custom_frame_rate=True;out.flush_disk_writes_per_shot=True
 # Start inside the previous cut so MRQ evaluates the wide on the first clean edit frame.
 if n=='CleanTail':out.use_custom_playback_range=True;out.custom_start_frame=1392;out.custom_end_frame=1776
 cfg.find_or_add_setting_by_class(u.MoviePipelineDeferredPassBase);cfg.find_or_add_setting_by_class(u.MoviePipelineImageSequenceOutput_PNG if n=='Final' else u.MoviePipelineImageSequenceOutput_JPG)
 aa=cfg.find_or_add_setting_by_class(u.MoviePipelineAntiAliasingSetting);aa.spatial_sample_count=samples;aa.temporal_sample_count=1;aa.engine_warm_up_count=12;aa.render_warm_up_count=6
 game=cfg.find_or_add_setting_by_class(u.MoviePipelineGameOverrideSetting);game.cinematic_quality_settings=False;game.use_lod_zero=False;game.texture_streaming=getattr(u.MoviePipelineTextureStreamingMethod,"NONE")
 cv=cfg.find_or_add_setting_by_class(u.MoviePipelineConsoleVariableSetting)
 for k,v in {'r.AntiAliasingMethod':2,'r.DynamicGlobalIlluminationMethod':0,'r.ReflectionMethod':0,'r.Shadow.Virtual.Enable':0,'r.ShadowQuality':4,'r.Shadow.MaxResolution':1024,'r.Streaming.PoolSize':480,'r.LocalFogVolume.GlobalStartDistance':10,'r.LocalFogVolume.RenderIntoVolumetricFog':1,'r.VolumetricFog':1,'r.VolumetricFog.GridPixelSize':8,'r.VolumetricFog.GridSizeZ':88,'r.ScreenPercentage':100,'r.Lumen.DiffuseIndirect.Allow':0,'r.Lumen.Reflections.Allow':0,'r.DepthOfFieldQuality':3,'r.TemporalAASamples':16,'r.Tonemapper.Sharpen':.2}.items():cv.add_or_update_console_variable(k,float(v))
 E.save_loaded_asset(cfg,False)
print('DREAM_STAGE_READY',sum(map(len,places)),len(seq.get_bindings()))


# Restore the local's departure insert, optical match and inhabited formations on rebuild.
from departure_stage import apply as stage_departure
stage_departure()

from walker_stage import apply as stage_loader
stage_loader()
