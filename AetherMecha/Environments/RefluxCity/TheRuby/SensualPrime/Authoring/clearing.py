"""A small Nightwood clearing in the master level. All forest lenses shoot across the same fire."""
wood='/Game/AetherMecha/Environments/Nightwood'
def woodland(x,y,z):return (40000+x,40000+y,z)
def prop(n,label,x,y,z,sc=1,yaw=0,mt=None):
 if isinstance(sc,(float,int)):sc=(sc,sc,sc)
 a=mesh(label,wood+'/Meshes/'+n,woodland(x,y,z),yaw,sc,wood+'/Materials/'+mt if mt else None)
 a.set_folder_path('Sensual Prime/Nightwood');return a
prop('SM_NW_PondFloor','Clearing | wet leaf litter',0,0,-.5,mt='MI_NW_DampLoam')

sky=mesh('Clearing | midnight horizon','/Engine/BasicShapes/Sphere',woodland(0,0,0),0,(90,90,90),B+'/Light/M_ClearingNight')
sky.static_mesh_component.set_cast_shadow(False);sky.set_actor_enable_collision(False)
gr=random.Random(52531)
for j,(x,y,size) in enumerate([(-205,-175,.90),(255,-245,.89),(-400,30,1.15),(480,90,1.35),(-145,-610,.84),(110,-860,1.20)]+[(gr.uniform(-1750,1750),gr.uniform(-1800,-630),gr.uniform(.8,1.6)) for _ in range(23)]):
 fir=j%3!=0;t=('GladeFir'+str(j%2+1)) if fir else ('GladeCrown'+str(j%3+1));rot=gr.randrange(360)
 prop('SM_'+t,'Clearing | '+t,x,y,-10,size,rot)
for j in range(41):
 x=gr.uniform(160,780)*(-1 if j%2 else 1);y=gr.uniform(-650,160)
 prop('SM_Fern'+str(j%3+1),'Clearing | fern',x,y,-2,gr.uniform(.55,1.3),gr.randrange(360))
for j in range(15):
 ang=2*math.pi*j/15
 prop('SM_MossStone'+str(j%3+1),'Clearing | hearth stones',85*math.cos(ang),172+36*math.sin(ang),-4,(.18,.15,.11),j*65)
mesh('Clearing | coals and charred wood',B+'/Booth/SM_ClearingEmbers',woodland(0,172,1),0,(1.22,.94,1.02))
volume=mesh('Clearing | living bonfire','/Engine/BasicShapes/Cube',woodland(0,172,143),0,(2.10,1.36,2.86),B+'/Light/M_ClearingFire')
volume.static_mesh_component.set_cast_shadow(False);volume.set_actor_enable_collision(False)
heat=mesh('Clearing | rising heat','/Engine/BasicShapes/Plane',woodland(0,231,122.5),0,(2.04,2.45,1),B+'/Light/M_FireHeatShimmer')
heat.set_actor_rotation(R(roll=90),False);heat.static_mesh_component.set_cast_shadow(False);heat.set_actor_enable_collision(False)
heat.static_mesh_component.set_editor_property('translucency_sort_priority',3)
# Separate rising sparks give the heat a scale reference at each camera distance.
for j in range(12):
 x=gr.uniform(-57,57);y=gr.uniform(140,204);start=gr.uniform(18,70);size=gr.uniform(.51,.92)
 spark=prop('SM_NW_Ember','Clearing | drifting cinder',x,y,start,.034*size,j*29)
 spark.static_mesh_component.set_material(0,load(B+'/Booth/MI_Deck_Amber'));spark.static_mesh_component.set_cast_shadow(False)
 curve=sec(bind(spark).add_track(u.MovieScene3DTransformTrack),song,off).get_all_channels();span=gr.randrange(39,63)
 for channel in curve[3:6]:channel.set_default(0.)
 for f in range(song,off,2):
  phase=((f-song+j*17)%span)/span;life=math.sin(math.pi*phase)**.85
  vals=[40000+x+22*phase+10*math.sin(phase*6+j),40000+y-14*phase,start+142*phase,0,0,0,.033*size*life,.033*size*life,.054*size*life]
  for k in (0,1,2,6,7,8):key(curve[k],f,vals[k])
flame=lamp('Firelight | moving amber',woodland(-38,143,81),woodland(0,0,105),245,(1,.037,.014),385,66)
float_track(flame.light_component,'Intensity','Intensity',{f:240+34*math.sin(f*.17)+17*math.sin(f*.59) for f in range(0,end,4)},flame)
lamp('Nightwood | red rim',woodland(142,-117,251),woodland(0,0,112),48,(1,.023,.014),330,57)
lamp('Nightwood | red bounce',woodland(10,236,268),woodland(-5,-32,124),13,(1,.024,.015),390,57)
lamp('Nightwood | tree light',woodland(-80,125,310),woodland(-105,-570,180),52,(1,.019,.014),1150,67)
forest_lha=skel('Lhaeira | beyond the fire','/Game/AetherMecha/Characters/Lhaeira/SK_Lhaeira',woodland(0,0,0),0)
for i,slot in enumerate(forest_lha.skeletal_mesh_component.skeletal_mesh_asset.materials):
 surface=str(slot.material_slot_name).removeprefix('LH_')
 if surface in ('Face','Body','Iris','DentalSilver'):forest_lha.skeletal_mesh_component.set_material(i,load(wood+'/Materials/MI_NW_Lhaeira'+surface))
fire_dance=load(B+'/Cast/A_FireDance');tr=animation(forest_lha)
phrases=beats[::16]+[off]
for b,e in zip(phrases,phrases[1:]):ansec(tr,fire_dance,b,e,0,round(fire_dance.get_play_length()*24)/(e-b) if e-b>=145 else 1.)
