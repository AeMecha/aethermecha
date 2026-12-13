"""Author the single exterior in a shot-local copy of the established train level."""
import math
from pathlib import Path
import unreal as u
import sys

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parent/'Authoring'))
from assets import B, dream, E, M, tools, load, save
P=B+'/Panorama'
D=dream+'/District/SM_'
materials=dream+'/Materials/'
Q='/Game/AetherMecha/Environments/RefluxCity/JaysQuarters/Materials/MI_Q_'
N=504
A=u.get_editor_subsystem(u.EditorActorSubsystem)
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
U=u.get_editor_subsystem(u.UnrealEditorSubsystem)
V=u.Vector
R=u.Rotator
assert L.load_level(B+'/L_NightTransit')
original=load(B+'/LS_Jay_NightTransit')
world=U.get_editor_world()
moving=set()
for b in original.get_bindings():
    for tr in b.find_tracks_by_type(u.MovieScene3DTransformTrack):
        keys=tr.get_sections()[0].get_all_channels()[0].get_keys()
        if keys and 10170<keys[-1].get_value()-keys[0].get_value()<10180:
            moving.update(a.get_actor_label() for a in original.locate_bound_objects(b,world))
assert len(moving)>39
if not E.does_asset_exist(P+'/L_UpperLine'):
    assert u.EditorLoadingAndSavingUtils.save_map(world,P+'/L_UpperLine')
assert L.load_level(P+'/L_UpperLine')
assert U.get_editor_world().get_path_name().split('.')[0]==P+'/L_UpperLine'
for existing in A.get_all_level_actors():
    if str(existing.get_folder_path())=='Upper line / exterior':A.destroy_actor(existing)
def asset(name,kind,factory):
    return load(P+'/'+name) if E.does_asset_exist(P+'/'+name) else tools.create_asset(name,P,kind,factory)

def import_file(path,name,options=None):
    task=u.AssetImportTask();task.filename=str(path);task.destination_path=P;task.destination_name=name
    task.automated=task.replace_existing=task.save=True
    if options:task.options=options
    tools.import_asset_tasks([task]);return load(P+'/'+name)
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
opt=u.FbxImportUI()
for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False).items():opt.set_editor_property(k,v)
opt.static_mesh_import_data.combine_meshes=True;opt.static_mesh_import_data.auto_generate_collision=False
finishes={'Roof':B+'/M_NightWetSteel','Stone':B+'/M_NightWetBedrock','Concrete':Q+'Concrete','Brick':B+'/M_NightWetBrick','Edge':materials+'M_TrainNickel','Paint':Q+'GreyEnamel','Shell':Q+'ServicePlates','Oxide':Q+'Oxide','Dark':materials+'M_RailRoof','Room':materials+'MI_RoomGlass','Warm':materials+'MI_ShopGlass','Smoke':materials+'MI_SleepGlass'}
sys.path.insert(0,str(root/'Authoring'))
from ward_materials import build as ward_materials
air=ward_materials(root,P,B,asset,import_file,load,save,u,M)
finishes.update(GalleryGlass=P+'/MI_OfficeGlass',Lamp=materials+'M_Amber',Ceramic=Q+'GreyEnamel',Dial=P+'/M_KilnPressure',Panel=Q+'MachineLacquer',Arc=materials+'M_Ice',Warning=materials+'M_Signal',GlassA=P+'/MI_OfficeGlass',GlassB=P+'/MI_LeaseGlass',Vesper=P+'/M_VesperAirDisplay')
for name in ('UpperCondenser','CondenserImpeller','PenstockArcade','VesperExchange','CisternLeases','TwinReturn','ReturnViaduct','LeaseSteps','PressureBoard','DraftSeparator','PressureCrossing','ReturnSaddle'):
    meshname='SM_'+name
    model=import_file(root/'Source'/(meshname+'.fbx'),meshname,opt)
    slots=list(model.static_materials)
    for s in slots:s.material_interface=load(finishes[str(s.get_editor_property('imported_material_slot_name'))])
    model.static_materials=slots;save(model)
seq=asset('LS_UpperLine',u.LevelSequence,u.LevelSequenceFactoryNew())
for b in list(seq.get_bindings()):b.remove()
for t in list(seq.get_tracks()):seq.remove_track(t)
seq.set_display_rate(u.FrameRate(24,1));seq.set_playback_start(0);seq.set_playback_end(N)
def spawn(cls,name,p,rot=None):
    a=A.spawn_actor_from_class(cls,V(*p),rot or R());a.set_actor_label(name);a.set_folder_path('Upper line / exterior');return a
def mesh(name,model,p,scale=(1,1,1),yaw=0):
    a=spawn(u.StaticMeshActor,name,p,R(yaw=yaw));c=a.static_mesh_component;c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_static_mesh(load(model if model.startswith('/') else D+model));a.set_actor_scale3d(V(*scale));a.set_actor_enable_collision(False);return a
def track(a):
    b=seq.add_possessable(a);s=b.add_track(u.MovieScene3DTransformTrack).add_section();s.set_range(-48,N+2)
    c=s.get_all_channels();r=a.get_actor_rotation()
    for ch,v in zip(c,(*a.get_actor_location().to_tuple(),r.roll,r.pitch,r.yaw,*a.get_actor_scale3d().to_tuple())):ch.set_default(v)
    return b,c
def key(ch,f,v):
    ch.add_key(u.FrameNumber(int(f)),float(v),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
def run(ch,points):
    for f,v in points:key(ch,f,v)
def smooth(x):
    x=max(0,min(1,x));return x*x*x*(10+x*(-15+6*x))
def dist(t):
    return 340*t+37*math.sin(.13*t)
def light(name,p,aim,color,power,width,height,radius):
    a=spawn(u.RectLight,name,p,u.MathLibrary.find_look_at_rotation(V(*p),V(*aim)));c=a.light_component
    c.set_mobility(u.ComponentMobility.MOVABLE);c.set_light_color(u.LinearColor(*color,1));c.set_intensity(power)
    c.set_editor_property('attenuation_radius',radius);c.set_editor_property('source_width',width);c.set_editor_property('source_height',height)
    c.set_cast_shadows(True);c.set_volumetric_scattering_intensity(.15);return a
def scalar(b,comp,name,path,points):
    cb=seq.add_possessable(comp);cb.set_parent(b);tr=cb.add_track(u.MovieSceneFloatTrack);tr.set_property_name_and_path(name,path)
    s=tr.add_section();s.set_range(-48,N+2);run(s.get_all_channels()[0],points)
frames=sorted({-36,0,*range(0,N+1,4),N})
for a in A.get_all_level_actors():
    n=a.get_actor_label()
    if n in moving:
        p=a.get_actor_location();_,c=track(a)
        run(c[0],[(f,p.x+dist((f+677)/24)) for f in frames])
        run(c[2],[(f,p.z+.32*math.sin((f+677)*3.57/24)+.15*math.sin((f+677)*7.14/24+.63)) for f in frames])
    if isinstance(a,u.LevelSequenceActor):a.set_sequence(seq)
    if n=='Deadhead passing below':
        _,c=track(a);run(c[0],[(-36,24400),(N,24400-(N+36)*16)])
    if n=='Night stock':
        # The original post process has a baked 30-second extinction fade. Use physical cavern air in this shot.
        pp=a.get_editor_property('settings');layers=pp.get_editor_property('weighted_blendables')
        layers.array=[];pp.set_editor_property('weighted_blendables',layers)
        for keyname,val in [('auto_exposure_bias',-1.08),('bloom_intensity',.37),('vignette_intensity',.23),('depth_of_field_depth_blur_radius',0.),('depth_of_field_depth_blur_amount',0.),('motion_blur_amount',.18)]:
            pp.set_editor_property('override_'+keyname,True);pp.set_editor_property(keyname,val)
        a.set_editor_property('settings',pp);a.add_or_update_blendable(air,1.)
    if n.startswith(('Return steam ','Mist caught by the signal ')):a.set_actor_hidden_in_game(True)
    if n=='Air between the rail decks':
        c=a.get_component_by_class(u.ExponentialHeightFogComponent)
        c.set_editor_property('fog_density',.034);c.set_editor_property('fog_height_falloff',.052)
        c.set_editor_property('fog_inscattering_luminance',u.LinearColor(.018,.043,.075,1));c.set_volumetric_fog_extinction_scale(.83);c.set_volumetric_fog_distance(55000)
    if n=='Blue return off the cavern':
        a.light_component.set_intensity(.94);a.light_component.set_light_color(u.LinearColor(.23,.40,.78,1))
    # Open the camera corridor between the line and the south plant; keep the ward behind the camera.
    if n.startswith(('Lower ward / (4,','Ward 5 / stack')) and 2600<a.get_actor_location().x<23000:a.set_actor_hidden_in_game(True)
    if n=='Kiln Motor Works / EX-47E dealer projection':
        run(track(a)[1][5],[(f,22.-((677+f)/24-11.)*(360/23.)) for f in frames])
    if n=='The overhead fault':a.set_actor_location(V(0,0,9800),False,False)
# Substitute actual stepped production wings in the dominant sightline.
    if n.startswith(('Ward 1 / stack','Ward 2 / stack','Ward 3 / stack')) and -6000<a.get_actor_location().x<40200:
        a.set_actor_hidden_in_game(True)
# The west air main climbs from below the transit deck into the geological crown.
mesh('West lung / atmospheric separator',P+'/SM_DraftSeparator',(27900,5400,-3000))
light('West lung / blue spill on pressure shell',(26280,3670,2750),(27900,5410,2550),(.23,.48,.69),6900,1480,2230,7300)
light('West lung / furnace inspection',(28440,3560,640),(27980,5270,1150),(1,.38,.10),5300,1030,650,4800)
# The roof holds an inhabited terrace above the retaining works. Printed marks and the fan grilles face the track.
cx,cy,cz=14300,2940,475
hero=mesh('Condenser 04 / old shell and roof leases',P+'/SM_UpperCondenser',(cx,cy,cz))
for i,x in enumerate((50,750)):
    fan=mesh('Extractor / '+str(i+1),P+'/SM_CondenserImpeller',(cx+x,cy-877,cz-725))
    run(track(fan)[1][4],[(-36,0),(N,(N+36)*(2.6 if i else -3.5))])
for x in (-1070,470,1290):
    light('Clerestory / spill',(cx+x,cy-818,cz+508),(cx+x-265,cy-1200,cz+50),(1,.42,.14),760,460,92,1550)
light('Maintenance / condenser silver',(cx-1800,cy-1700,cz+1600),(cx+300,cy-530,cz+340),(.28,.44,.62),2900,820,620,5000)
light('Duct rim / sodium',(cx+170,cy+1080,cz+3300),(cx-1050,cy+1160,cz+1720),(1,.49,.19),1300,340,530,3500)
def stencilled(name,string,p,size):
    a=spawn(u.TextRenderActor,name,p,R(yaw=-90));c=a.get_component_by_class(u.TextRenderComponent)
    c.set_text(string);c.set_world_size(size);c.set_text_render_color(u.Color(192,161,107,255));return a
stencilled('Works designation','04   /   CONDENSER',(cx-646,cy-703,cz-625),27)
# A bridge from the leases ends at the lift in the next rock buttress.
mesh('Infill / west terraces','KG_TerracedHomes',(11400,3800,-1890),(.86,1.02,.95),7)
mesh('Infill / lift shaft','LiftTower',(17810,3720,-3350),(.90,.88,1.02),-8)
mesh('Condenser / transfer gallery','Skywalk',(16660,3000,805),(.76,.73,.80),9)
mesh('Supply / crossing behind houses','BG_UtilitySpine',(16900,-2600,630),(.76,.76,.83))
mesh('Far wall / inhabited strata','BG_CliffWard',(20750,-2900,1500),(.84,.84,1.12))
mesh('Exchange / deep span','BG_ExchangeSpan',(15800,-3000,970),(.90,.87,.88))
mesh('Enclosing rock / rail hollow','CavernVault',(9000,-1500,5800),(1.15,1.1,.94))
mesh('Ward chimney / archive','KG_KilnArchive',(31400,1900,1050),(.92,.72,.85))
mesh('Older lift / eastern spire','KG_LiftCloister',(2400,4450,4000),(.90,.85,.93))
mesh('Eastern boilers','Retorts',(21300,6900,-2810),(1.32,1.24,1.26),-16)
mesh('Terrace spur homes','KG_TerracedHomes',(19400,6600,-2160),(.96,1.14,1.07),-16)
mesh('Control room / bridge into archive','Skywalk',(19500,6650,1010),(1.34,.82,.88),-19)
mesh('Lower collector / kiln forecourt','SawtoothKilns',(9900,2590,-4030),(1.25,1.05,.94))
# Extend the works into the cut rock underneath and to the left of frame.
mesh('Penstock / first spill arcade',P+'/SM_PenstockArcade',(14600,2240,-2200),(1.16,1.12,1.10))
mesh('Penstock / west bank arcade',P+'/SM_PenstockArcade',(18720,3050,-1710),(.80,1.02,.84),22)
mesh('Rock / exposed foundations','StoneButtresses',(5800,1000,-2700),(.85,.88,.64))
mesh('Lower line / masonry shelf','KG_StationFoundations',(15400,-4330,2400),(1.52,1.14,1))
# Step the high district up the cavern wall, with paired tenements and their connecting service decks.
for label,model,position,scale,angle in [
    ('North bank / inhabited cliff','BG_CliffWard',(24800,-11600,3000),(.73,.69,.90),-8),
    ('Pressure house / terraced addition','KG_TerracedHomes',(27700,10800,-3200),(1.65,1.38,1.5),-21),
    ('High cistern / bellows','Retorts',(25000,15200,280),(.98,1.2,1.22),-7),
    ('Upper west / terraces','KG_TerracedHomes',(19700,13400,650),(1.46,1.16,1.1),-14),
    ('Upper east / leased terraces','KG_TerracedHomes',(14500,13700,850),(1.17,1.3,.84),28),
    ('North incline / foundry lantern','KG_LanternGate',(19200,17650,-1360),(.84,.95,1.20),-19),
    ('Far works / exhaust crowns','Retorts',(10800,16700,-1250),(1.65,1.45,1.12),30),
    ('The span / eastern gallery','Skywalk',(22000,14500,1950),(1.98,.97,1.04),21)]:
    mesh(label,model,position,scale,angle)
light('Wet arch / relay spill',(15100,980,-1040),(15200,2550,-1030),(.14,.44,.48),1700,250,370,3000)
light('Western arcade / amber well',(18510,2150,-1250),(18750,3720,-1380),(.82,.42,.20),1900,200,280,2800)
# A broad, soft return from the high district picks up the silhouettes behind the warm draws.
light('Upper condenser / reflected district',(18700,11300,4500),(20300,15300,2600),(.22,.38,.56),10200,980,530,5900)
# A higher freight trestle bridges the gaps between the pump foundations.
for i in range(7):
    x=11500+i*2000;y=5680;z=1310
    mesh('High transfer / girder '+str(i),'ElevatedWay',(x,y,z))
    if i in (0,2,4,6):
        mesh('High transfer / tower '+str(i),'LiftTower',(x,y,z-2680),(.25,.28,.48))
    for side in (-1,1):
        lamp=mesh('High transfer / line marker','/Engine/BasicShapes/Cube',(x-860,y+side*201,z+22),(.66,.055,.074))
        lamp.static_mesh_component.set_material(0,load(materials+'M_Amber'))
branch=mesh('Crossing / westbound ballast hauler','Fleet_Branch',(23800,5680,1330),yaw=180)
run(track(branch)[1][0],[(-36,23800),(N,12560)])
coach=mesh('Crossing / trailing freight coach','Fleet_BranchCoach',(24622,5680,1330),yaw=180)
run(track(coach)[1][0],[(-36,24622),(N,13382)])
# Far lights climb into the occupied cliff, with vertical gaps between their tiered silhouettes.
mesh('Hillside / terraced kiln district','KG_TerracedHomes',(26600,12500,-2010),(1.25,1.15,1.50),-24)
mesh('Wall / stacked galleries','PeripheralGalleries',(4600,3300,3800),(.83,.86,.89))
mesh('North spur / stepped works','KG_LanternTenements',(29300,6300,2600),(.88,.73,.79))
mesh('Eastern gantry / transfer exchange','Exchange',(25300,9100,3600),(.83,.83,.84))
# A utility bridge below camera height gives a short diagonal at the bottom of frame during the retreat.
bridge=mesh('South gallery / service span','Skywalk',(10400,-3720,-1400),(2.32,.90,1.2),-24)
for px,py in ((7520,-2440),(13230,-4990)):
    mesh('South gallery / anchorage','LiftTower',(px,py,-6670),(.45,.48,.95))
# Soft window light changes when a lift passes the windows in the neighbouring building.
a=light('Roof leases / interior shift',(cx-1040,cy+305,cz+1690),(cx-1220,cy-70,cz+1450),(1,.56,.23),1040,230,65,1040)
scalar(track(a)[0],a.light_component,'Intensity','Intensity',[(0,1040),(156,1040),(189,420),(214,400),(243,1000),(N,1000)])
for name,p,aim,col,power in [
    ('Retort walk',(21150,4910,1400),(21400,6250,390),(.31,.51,.68),3900),
    ('Deck underlight',(16900,1450,-2000),(17300,3520,-530),(.16,.42,.58),2400),
    ('Archive vent / tungsten',(20600,13030,2600),(21500,15030,1820),(.80,.37,.16),5000),
    ('Old housing / raking light',(10100,1800,2670),(11500,3590,1090),(.26,.48,.78),6900)]:
    light(name,p,aim,col,power,450,360,4900)
for i,(x,y,z,sx,sy,sz) in enumerate([(cx-1300,cy+1140,cz+3270,620,440,450),(cx-550,cy+1260,cz+2590,430,340,350),(21070,7190,5040,780,540,620)]):
    a=mesh('Drifting exhaust / '+str(i),'/Engine/BasicShapes/Cube',(x,y,z),(sx/50,sy/50,sz/50))
    a.static_mesh_component.set_material(0,load(B+'/M_LowerLineFog'));a.static_mesh_component.set_cast_shadow(False)
    run(track(a)[1][0],[(f,x+90*math.sin(f/115+i)) for f in frames])
# City plan. Leave rail-level sight lines through to the bulletin and watch office.
# Positions describe built clusters, with open service courts between them.
for name,model,x,y,foundation,yaw,scale in [
    ('Vesper municipal air exchange','VesperExchange',22100,7920,-2080,-14,1.00),
    ('Magistrate records / twin flues','TwinReturn',24690,9380,-2040,-9,.95),
    ('Crossfeed / housing above the pumps','CisternLeases',18350,9820,-2430,4,1.00),
    ('Condenser / eastern leases','CisternLeases',12100,8310,-2450,-12,.92),
    ('Instrument exchange','TwinReturn',7350,8380,-2290,-15,1.04),
    ('Needle row / west stack','TwinReturn',27750,10950,-2120,18,1.22),
    ('West incline / bay windows','CisternLeases',30900,11740,-2150,-8,1.18),
    ('Northern lease court','CisternLeases',15900,14700,-1140,20,1.14),
    ('Oxygen return / north court','TwinReturn',13910,16400,450,-15,1.08),
    ('East return / contactor bank','CisternLeases',5100,14350,-1830,12,1.27),
    ('Section 18 / paired offices','TwinReturn',900,17000,-570,34,1.18),
    ('High gallery / stair terraces','CisternLeases',25200,16100,-970,18,1.19),
    ('Molten salt annex','TwinReturn',32100,19500,1210,25,1.12),
    ('Reservoir / intake terraces','CisternLeases',36700,14800,-3280,-14,1.21),
    ('Eastern wireworks','TwinReturn',-3150,12500,-1580,-10,1.12),
    ('Night housing over transfer','CisternLeases',9000,20200,570,-11,1.18)]:
    mesh(name,P+'/SM_'+model,(x,y,foundation),(scale,)*3,yaw)
# A higher district beyond the rail reservoir follows the geological escarpment.
for i,(x,y,tier) in enumerate([(-3500,27600,12),(340,25800,18),(4900,28500,24),(8900,29900,16),
        (12800,26900,13),(17000,29000,20),(21300,26000,22),(25500,28300,18),
        (29800,27000,24),(34200,29600,32),(39000,26400,19),(42700,29400,24)]):
    name='TwinReturn' if i in (1,3,6,8,10) else 'CisternLeases'
    mesh('Upper reservoir / ward '+str(i+1),P+'/SM_'+name,(x,y,-1900+tier*100),(1.03,1.06,1.21+(i%3)*.10),(-11,22,5,-26)[i%4])
light('Vesper / sign on adjacent compressor',(21420,6070,2450),(19450,5100,1700),(.10,.52,.73),2050,1120,1970,6100)
light('Upper leases / return from exchange',(22280,5600,2680),(23010,8600,1310),(.11,.55,.72),3250,1200,1600,5900)
# The crossing lands on the setback of the exchange, then meets the magistrate lift.
mesh('Transfer / enclosed upper crossing',P+'/SM_PressureCrossing',(23710,8880,1810),yaw=28)
light('Transfer / warmed soffit',(23800,8860,1770),(24165,9080,1270),(.93,.42,.19),860,770,190,1670)
light('VESPER / blue return at the carrier',(22260,6520,3480),(22540,7540,2920),(.08,.67,.86),4200,940,1520,2820)
# A cavern service rib frames the extreme right. The tram travels behind the middle tier.
mesh('South abutment / main return saddle',P+'/SM_ReturnSaddle',(7210,-3800,760),yaw=-6)
# Lower tier glimpsed through the main line's viaduct. The rail follows a shallow service bend.
mesh('Secondary line / curved collector',P+'/SM_ReturnViaduct',(15800,640,-2070),yaw=-6)
for i,(x,y,z,yaw) in enumerate([(22350,1030,-4410,9),(16400,1900,-4900,-4),(10900,1250,-4100,-11),
                                (5660,2120,-3780,16),(28000,3200,-4170,-12),(19600,6740,-5200,24)]):
    mesh('Lower incline / terraced street '+str(i+1),P+'/SM_LeaseSteps',(x,y,z),yaw=yaw)
# Recess the board into the near face of the east office wing.
mesh('Kiln / pressure telemetry',P+'/SM_PressureBoard',(12340,7510,3660),(1.20,1.,1.20),-12)
light('Kiln / reflected indicator',(12360,7260,3600),(11200,7600,3350),(.92,.065,.032),2100,570,320,2600)
light('Lower crossing / relay trough',(19500,-1790,-1150),(19800,1000,-2250),(.14,.42,.52),4800,970,470,5200)
light('Tenement drying decks / return',(10700,-1400,-1150),(10350,1750,-2420),(.20,.32,.46),4400,830,510,5400)
# Amber pilot lamps are wired to the two extractor drives. Keep them just above the two fan guards.
for index,x in enumerate((50,750)):
    panel=mesh('Extractor / pilot lamp '+str(index),'/Engine/BasicShapes/Cube',(cx+x,cy-938,cz-442),(.55,.13,.16))
    panel.static_mesh_component.set_material(0,load(materials+'M_Amber'))
    alarm=light('Drive relay / amber bounce '+str(index),(cx+x,cy-950,cz-452),(cx+x,cy-944,cz-531),(1,.31,.07),95,50,20,240)
    points=[(0,95),(141,95),(146,14),(152,94),(158,95),(N,95)] if index==0 else [(0,87),(N,87)]
    scalar(track(alarm)[0],alarm.light_component,'Intensity','Intensity',points)
# A single slow inspection arc on the far wall. Vapor is lit only in the swept cone.
a=spawn(u.SpotLight,'Inspection carriage / moving beam',(18100,4960,1200),R(pitch=14,yaw=78))
c=a.light_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_intensity(57000);c.set_light_color(u.LinearColor(.39,.58,.78,1))
c.set_editor_property('attenuation_radius',8900);c.set_editor_property('outer_cone_angle',10);c.set_editor_property('inner_cone_angle',4);c.set_volumetric_scattering_intensity(2.6)
run(track(a)[1][5],[(f,78+24*math.sin(f/162)) for f in frames])
mp=seq.add_track(u.MovieSceneMaterialParameterCollectionTrack);mp.set_editor_property('mpc',load(B+'/MPC_NightBroadcast'))
ms=mp.add_section();ms.set_range(-48,N+2)
for f in (-48,N+2):ms.add_scalar_parameter_key('OnAirSeconds',u.FrameNumber(f*1000),(f+677)/24,u.MovieSceneKeyInterpolation.LINEAR)
camera=spawn(u.CineCameraActor,'06 / beyond the upper line',(0,0,0))
cc=camera.get_cine_camera_component();fb=cc.filmback;fb.sensor_width=36;fb.sensor_height=20.25;cc.filmback=fb
cc.current_focal_length=32;cc.current_aperture=11
b,c=track(camera);cuts=seq.add_track(u.MovieSceneCameraCutTrack);cut=cuts.add_section();cut.set_range(0,N);cut.set_camera_binding_id(seq.get_binding_id(b))
focus=[]
for f in frames:
    sec=f/24;r=smooth((sec-.3)/15.8);ease=smooth(sec/18)
    train=dist((677+f)/24)
    # The train continues through the wide as the camera carriage eases to a standstill.
    anchor=dist((677+16*24)/24)
    train=train+(anchor-train)*smooth((sec-13.8)/4.5)
    pos=(train-1250-5380*r-370*ease,-1770-11300*r,1120+3240*r)
    aim=(train+222+1800*r,224+6340*r,230+400*r)
    rot=u.MathLibrary.find_look_at_rotation(V(*pos),V(*aim))
    for ch,v in zip(c,(*pos,0,rot.pitch,rot.yaw)):key(ch,f,v)
    focus.append((f,math.dist(pos,aim)))
    if f==0:U.set_level_viewport_camera_info(V(*pos),rot)
fs=cc.focus_settings;fs.focus_method=u.CameraFocusMethod.MANUAL;cc.focus_settings=fs
scalar(b,cc,'ManualFocusDistance','FocusSettings.ManualFocusDistance',focus)
wave=load(P+'/SW_UpperLine') if E.does_asset_exist(P+'/SW_UpperLine') else import_file(root/'Source/UpperLine.wav','SW_UpperLine')
s=seq.add_track(u.MovieSceneAudioTrack).add_section();s.set_sound(wave);s.set_range(0,N)
fade=seq.add_track(u.MovieSceneFadeTrack).add_section();fade.set_range(0,N);run(fade.get_all_channels()[0],[(0,0),(N-17,0),(N-10,.19),(N-4,.81),(N-1,1)])
save(seq);assert L.save_current_level()
for name,step,width,samples in [('Proof',48,960,2),('Final',1,1920,6)]:
    cfgpath=P+'/MRQ_UpperLine_'+name
    cfg=load(cfgpath) if E.does_asset_exist(cfgpath) else E.duplicate_asset(B+'/MRQ_NightTransit_Master',cfgpath)
    dest=cfg.find_setting_by_class(u.MoviePipelineOutputSetting);dest.output_directory=u.DirectoryPath('/tmp/tram-panorama/'+name)
    dest.output_resolution=u.IntPoint(width,width*9//16);dest.output_frame_step=step;dest.use_custom_playback_range=False
    aa=cfg.find_setting_by_class(u.MoviePipelineAntiAliasingSetting);aa.temporal_sample_count=samples
    save(cfg)
from panorama_lighting import install as light_panorama
light_panorama()
print('Panorama saved',len(moving),N)
