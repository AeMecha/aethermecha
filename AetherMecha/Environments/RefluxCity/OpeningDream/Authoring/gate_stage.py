"""Stage the district traffic and the small patch of Nightwood seen in the dream."""
from math import sin,cos,radians,degrees,atan2,pi
import random,json
from pathlib import Path
from gate_paths import branch_car,gallery
FOREST=-90000
def cm(p):return tuple(100*v for v in p)
def place(mesh,light,mist,u):
    for n,asset,folder in [('Kiln Gate | cobalt transfer hall','BlueHall','Kiln Gate'),('Exchange span | three inhabited galleries','ExchangeSpan','Public works'),('East header | Bellows district utility portal','UtilitySpine','Public works'),('Far wall | five stepped neighborhoods','CliffWard','North wall'),('The north wall | rail throat and terrace stairs','TerraceStation','North wall'),('Northern branch | curling rail beyond the mast','WallBranch','North wall')]:
        mesh(n,'BG_'+asset,(0,0,760 if asset=='ExchangeSpan' else 0),folder=folder)
    for i,x in enumerate((-25,-12,1,14,26)):
        for name,p,a,power,col,width,reach in [
            ('Cobalt side wash',(x,49,-40),(x+2,55,-42),1150,(.026,.15,1.),460,1580),
            ('Vault bounce',(x,54,-40),(x,57,-35.9),850,(.025,.12,1.),370,1230),
            ('Boarding pool',(x,52,-41),(x,52.6,-44.5),108,(.56,.74,1.),168,730)]:
            l=light(name+' '+str(i),u.RectLight,cm(p),cm(a),power,col,width)
            l.light_component.set_editor_property('attenuation_radius',reach)
    mist('Kiln Gate | blue air below the hall',(60,5510,-4330),(3650,1030,480),'CavernMist','Kiln Gate')
    for i,(x,y) in enumerate([(-67,165),(94,207),(-86,286),(65,291)]):
        l=light('Raking the root of the vault '+str(i),u.RectLight,cm((x,y,-2)),cm((x+22,y+39,26)),2050,(.23,.32,.53),670)
        l.light_component.set_editor_property('attenuation_radius',10800.)
    for i in range(19):
        x=-83+6.52*i
        mesh('Concourse passenger '+str(i+1),'Commuter'+str(i%4),cm((x,149.1+i%3*.55,-23.74 if i%3 else -31.93)),yaw=i*97%360,folder='Exchange span')
    # Only the glimpse camera can see this real Nightwood set.
    rng=random.Random(4071); wood='/Game/AetherMecha/Environments/Nightwood/Meshes/SM_'
    mesh('Nightwood | forest floor',wood+'ForestFloor',(0,FOREST,-5),folder='Surface vision')
    trunks=[(-535,160,1.00),(531,75,1.11),(-390,-218,.88),(580,-412,.94),(-122,-509,.93),(306,-487,1.),(-522,-477,.91)]
    trunks.extend([(-131,-280,.75),(515,-252,.67),(24,-749,.63)])
    for i in range(37):
        trunks.append((rng.uniform(-730,740),rng.uniform(-1960,-730),rng.uniform(.66,1.23)))
    for i,(x,y,k) in enumerate(trunks):
        name=['GladeCrown1','GladeCrown2','GladeFir1','GladeCrown3'][i%4]
        mesh('Nightwood | trunk '+str(i+1),wood+name,(x,FOREST+y,-5),(k,k,k),yaw=rng.uniform(-180,180),folder='Surface vision')
    mist('Nightwood | moonlit air behind her', (95,FOREST-185,154),(196,77,163),'ForestAir','Surface vision')
    for i in range(33):
        x=rng.uniform(-560,560);y=rng.uniform(-480,176)
        if abs(x)<185 and y>-130:continue
        k=rng.uniform(.42,.91);mesh('Nightwood | bracken '+str(i),wood+'Fern'+str(i%3+1),(x,FOREST+y,-5),(k,k,k),yaw=i*57,folder='Surface vision')
    for n,p,a,power,col,width,reach in [
        ('Moon through birches',(-60,124,186),(0,4,146),4.5,(.84,.81,.98),53,230),
        ('Burgundy edge',(92,-86,209),(6,0,141),17,(.49,.28,.54),76,367),
        ('Ridge on the left bole',(-40,-170,171),(-97,-260,151),10,(.27,.38,.48),63,325),
        ('Right bough skylight',(143,-75,211),(220,-178,158),7,(.29,.37,.44),72,308),
        ('Far bark',(-305,-445,280),(61,-800,171),29,(.23,.37,.58),271,1430),
        ('Silver on the firs',(365,10,310),(91,-388,187),23,(.31,.39,.61),150,1260)]:
        l=light(n,u.RectLight,(p[0],FOREST+p[1],p[2]),(a[0],FOREST+a[1],a[2]),power,col,width)
        l.light_component.set_editor_property('attenuation_radius',reach)
        if n in ('Moon through birches','Burgundy edge'):
            l.light_component.set_editor_property('lighting_channels',u.LightingChannels(channel0=False,channel1=False,channel2=True))
    cheek=light('Canopy slit | eye and cheek',u.SpotLight,(77,FOREST+77,178),(10,FOREST-1,149),5.1,(.77,.83,1.),30)
    cc=cheek.light_component;cc.set_editor_property('lighting_channels',u.LightingChannels(channel0=False,channel1=False,channel2=True));cc.set_inner_cone_angle(6.);cc.set_outer_cone_angle(23.);cc.set_editor_property('attenuation_radius',247.);cc.set_volumetric_scattering_intensity(.01)
    for j,(x,y,z) in enumerate([(-72,145,-24),(-37,144,-22),(-4,144,-23),(29,144,-25),(60,109,-45),(-68,332,-44),(18,349,-22),(83,371,-12)]):
        col=(.72,.51,.31) if j%3==0 else (.31,.47,.64)
        l=light('Concourse or cliff landing '+str(j),u.RectLight,cm((x,y,z)),cm((x+3,y+12,z+5)),970,col,570)
        l.light_component.set_editor_property('attenuation_radius',3200.)
    for j,(x,y,z) in enumerate([(-35,365,-34),(-46,379,-26),(-61,367,-43),(-91,357,-58),(-8,354,-57),(29,369,-40),(59,385,-24),(-67,391,-19),(16,408,-8)]):
        l=light('Wall district | light from landing '+str(j),u.RectLight,cm((x,y,z)),cm((x+7,y+11,z-2)),1420,(.43,.55,.58) if j%3 else (.79,.48,.25),740)
        l.light_component.set_editor_property('attenuation_radius',3100.)
    l=light('Branch signal | light on the passing train',u.RectLight,cm((-5,273,-43)),cm((10,281,-51)),1500,(.40,.52,.77),670)
    l.light_component.set_editor_property('attenuation_radius',3000.)
    return mist('Vision | passing veil',(0,FOREST+115,144),(180,34,47),'CavernMist','Surface vision')
def stage_traffic(mesh,xf,xyz,key,N):
    def movement(n,model,folder,path):
        pos,angle,*_=path(0.);a=mesh(n,'Fleet_'+model,cm(pos),yaw=angle,folder=folder);_,ch=xf(a)
        for f in range(0,N+1,12):
            p,ang,*bank=path(f/24.);xyz(ch,f,cm(p));key(ch[5],f,ang)
            if bank:key(ch[4],f,bank[0])
    for j in range(4):
        def train(t,j=j):
            return branch_car(44.+t*2.52-j*8.08)
        movement('North wall passenger consist | car '+str(j+1),('Branch','BranchCoach','BranchCoach','BranchTail')[j],'North wall',train)
    movement('Pipe inspection | powered trolley','Trolley','Exchange span',lambda t:(gallery(-77+t*1.34),0))
    for j,x in enumerate([-87,5,80]):
        movement('Cliff freight cage '+str(j+1),'Lift','North wall',lambda t,j=j,x=x:((x,333,-41+34*sin(.067*t+j*2.36)),0))
def stage_glimpse(performer,asset,u,veil,xf,xyz,key):
    char=performer('Surface vision | Lhaeira','/Game/AetherMecha/Characters/Lhaeira/SK_Lhaeira','/Game/AetherMecha/Environments/RefluxCity/OpeningDream/Performance/A_Lhaeira_SurfaceGlimpse',(-17,FOREST-16,0),-23,76*24)
    route=json.loads((Path(__file__).resolve().parents[1]/'Source/Lhaeira_surface_route.json').read_text())
    _,motion=xf(char,1824,1944)
    for i,(x,y,z,yaw) in enumerate(route[:97]):
        xyz(motion,1848+i,(x,FOREST+y,z));key(motion[5],1848+i,yaw)
    char.set_folder_path('Surface vision');comp=char.skeletal_mesh_component;comp.set_forced_lod(1);comp.set_editor_property('visibility_based_anim_tick_option',u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES);comp.set_editor_property('enable_update_rate_optimizations',False);comp.set_editor_property('lighting_channels',u.LightingChannels(channel0=True,channel1=False,channel2=True))
    for i,slot in enumerate(comp.get_skeletal_mesh_asset().materials):
        n=str(slot.material_slot_name).removeprefix('LH_')
        if n in ('Face','Body','Iris','DentalSilver'):
            path=('/Game/AetherMecha/Environments/Nightwood/Materials/MI_NW_Lhaeira'+n if n=='DentalSilver' else '/Game/AetherMecha/Environments/RefluxCity/OpeningDream/Materials/MI_DreamLhaeira'+n)
            comp.set_material(i,asset(path))
    _,ch=xf(veil)
    for t,x,z in [(0,-52,146),(77,-52,146),(77.55,22,143),(78.4,171,137),(79.75,356,125)]:
        xyz(ch,t*24,(x,FOREST+115,z))
