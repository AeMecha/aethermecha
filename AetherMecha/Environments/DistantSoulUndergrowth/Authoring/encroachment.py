"""Dress the path by depth. Units follow the Unreal sets in centimetres."""
import math,random
def forest_set(g,found):
 u,mesh,lamp,folder,env,seq,end,trail,transform,key,V,spawn=[g[n] for n in ('u','mesh','lamp','folder','env','seq','end','trail','add_transform','key','V','spawn')]
 def grade(x,y):
  X,Y=x/100,-y/100
  return 100*min(1,max(0,(math.hypot(X,Y)-2.2)/5))*(.26*math.sin(.53*X+.27*Y)+.21*math.cos(.48*Y-.17*X)+.09*math.sin(1.13*X-.32*Y))-.5
 for a in g['A'].get_all_level_actors():
  p=a.get_actor_location();f=str(a.get_folder_path())
  clearance=1060 if 2000<p.y<3240 else 855 if p.y>850 else 545
  if f in ('Forest/Old growth','Forest/Tree line','Forest/Understory trees','Forest/Nanobot vines') and 175<p.y<4340 and abs(p.x)<clearance and ('conduits' in a.get_actor_label() or 'vines' not in f):
   side=1 if p.x>=0 else -1
   a.set_actor_location(V(side*(clearance+55+.26*abs(p.x)),p.y,p.z),False,True)
  if a.get_actor_label().startswith('Leaf litter contact'):a.set_actor_hidden_in_game(True)
 # Camera, stage marks and the forest-side cast all use the same centimetre path.
 anchor=spawn(u.TargetPoint,'Singing lights and passing mist | trail')
 _,ch=transform(seq,anchor,0,end)
 for i in [*range(0,end,4),end-1]:
  for channel,val in zip(ch,trail[i][:3]):key(channel,i,val)
 for name in ('Lhaeira | moonlit face','Lhaeira | eye catchlight','Amethyst edge','Break in the branches','Violet veil | face and shoulders','Violet veil | trailing bank'):
  a=found[name];a.root_component.set_mobility(u.ComponentMobility.MOVABLE)
  assert a.attach_to_actor(anchor,'None',u.AttachmentRule.KEEP_WORLD,u.AttachmentRule.KEEP_WORLD,u.AttachmentRule.KEEP_WORLD,False)
 stone=folder+'/SM_DS_RetainingWall';arc=folder+'/SM_DS_PumpArcade';root=folder+'/SM_DS_RootCrown';fern=env+'Nightwood/Meshes/SM_Fern'
 for i,(x,y,w,angle,level) in enumerate([(360,345,.62,-31,-64),(-348,710,.77,52,-39),(318,893,.81,78,-29),(-350,1183,.99,63,-17),(370,1437,1.05,82,-17),(-461,1640,1.24,85,-11),(391,1780,1.1,119,-6),(-381,1983,1.23,73,-8),(427,2249,1.16,74,0),(367,2393,1.19,91,-10),(-436,2780,1.34,94,0),(435,2934,1.39,83,0),(-396,3120,1.32,111,0),(395,3400,1.44,83,0),(-442,3670,1.42,105,-11)]):
  z=grade(x,y);mesh('Buried pump gallery | broken wall '+str(i+1),(x,y,z+level),stone,w,angle)
  mesh('Mountain fern on coping '+str(i+1),(x-40,y,z+128*w+level),fern+str(i%3+1),.68,41*i)
 for i,(x,y,w,angle,zoff) in enumerate([(450,1020,.75,-32,-73),(-390,1510,1.02,38,-23),(12,1920,1.07,4,-6),(-57,2280,1.15,1,-7),(7,3030,1.23,-5,-10),(32,3382,1.28,8,-4),(40,3750,1.31,9,-17)]):
  z=grade(x,y)+zoff;mesh('Municipal pump gallery | bay '+str(i+1),(x,y,z),arc,w,angle)
  for side in (-1,1):
   bx=x+side*261*w;mesh('Root collar at arcade '+str((i,side)),(bx,y+26,grade(bx,y)-6),root,.51+.08*(i%3),i*52+side*30)
  lamp('Buried amber pilot '+str(i+1),(x+175*w,y+125,z+102),(x+190*w,y,z+312*w),1350,(1,.41,.14),690,66)
  lamp('Moon through pump gallery '+str(i+1),(x-159*w,y+160,z+174),(x-180*w,y,z+330*w),2150,(.42,.29,1.),810,100)
 # Keep a legible moonlit silhouette from either side of the surviving arcade.
 for i,y in enumerate([780,1490,2040,2480,2775,3250,3640]):
  lamp('Light between trunks '+str(i),(50,y+250,300),(-20,y-115,154),1190,(.50,.29,.78),950,192)

def tunnel_set(g):
 mesh,lamp,folder,env=[g[k] for k in ('mesh','lamp','folder','env')]
 wood=env+'Nightwood/Meshes/SM_';rng=random.Random(5517)
 for i,(y,side,size) in enumerate([(1600,1,.45),(2450,-1,.64),(3190,1,.76),(3730,-1,.85),(4140,1,1.0),(4520,-1,1.09),(4920,1,1.12),(5270,-1,1.19),(5590,1,1.22),(5910,-1,1.23),(6180,1,1.27),(6520,-1,1.32),(6830,1,1.38),(7120,-1,1.43),(7460,1,1.47),(7650,-1,1.49)]):
  x=side*(418 if i<6 else 385)
  mesh('Root intrusion | wall and ballast '+str(i),(x,y,-12),folder+'/SM_DS_RootCrown',size,i*43)
  if i>1:
   mesh('Sapling in split tunnel lining '+str(i),(x+side*8,y+37,-14),wood+'GladeBroadleaf',.31+.12*size,i*71)
  if i>5:
   mesh('Canopy in service vault '+str(i),(x+side*55,y-38,-22),wood+'GladeCrown'+str(i%3+1),.31+.12*size,i*51+17)
  for j in range(min(7,2+i//2)):
   dy=rng.uniform(-104,104);sx=side*(abs(x)-rng.uniform(25,178))
   mesh('Fern from ballast '+str((i,j)),(sx,y+dy,-1),wood+'Fern'+str(j%3+1),rng.uniform(.48,1.2)*size,rng.uniform(-180,180))
  lamp('Violet sap grazing the masonry '+str(i),(x-side*114,y+117,137),(x,y+2,81),700+55*i,(.54,.29,.93),640,81)
  if i>=5:lamp('Green bounce on living branches '+str(i),(x-side*128,y-57,176),(x+side*20,y+10,247),945,(.35,.65,.39),560,74)
