# Lanes are positioned along the actual rail and the north gallery.
# Shot coordinates in the edit are relative to each local street.
sites={'market':(3800,3250,645),'club':(5810,3180,1380),'salvage':(8320,3020,570),'alley':(7910,-3100,410),'forgotten':(10100,-2990,-70),'industry':(12200,2900,390),'family':(15100,2400,520),'gate':(13100,-3280,615),'notices':(15100,-3340,620),'dark':(35000,-6200,10),'platform':(17090,442,102),'bridge':(16450,-2350,106),'loft':(16650,-4230,105),'bay':(16900,-5480,105)}
def pt(site,p):
 o=sites[site];return tuple(o[i]+p[i] for i in range(3))
def local_prop(site,n,model,p,scale=1,yaw=0):return art(n,model,pt(site,p),scale,yaw,site)
def local_piece(site,n,model,p,scale=1,yaw=0):return piece(n,pt(site,p),model,scale,yaw)
def placard(site,design,p,w,h):return sign(site+' / '+design,design,pt(site,p),w,h)
def lamp(site,n,p,aim,col,power,r=850,w=78,h=42):return glow(site+' / '+n,pt(site,p),pt(site,aim),col,power,r,w,h)
def slab(site,n,p,d,m):return box(n,pt(site,p),d,m)
def person(site,kind,clip,p,yaw,scale=1,offset=0):
 return ske(site+' / '+kind,'SK_'+kind,clip,pt(site,p),yaw,scale,offset=offset)
def miner(site,p,k=0,yaw=170,clip='A_Miner_Bar_Talking'):
 # The counter animations are authored for floor-height origins; offset phase per merchant.
 if site in ('alley','gate','industry','salvage','platform'):
  idx=(k+1)%4+1
  return person(site,'Sample'+str(idx),P+'/A_Sample'+str(idx)+'AtBench',p,yaw,1,1.+k*.47)
 a=person(site,'Ruby_Miner_'+['Ivo','Harlan','Tomas'][k%3],clip,p,yaw,1,.41+(k%4)*.67)
 local_prop(site,'Repurposed station stool','SM_Q_WorkshopStool',(p[0],p[1],0),.82)
 return a
def resident(site,p,k,yaw=100,scale=1):
 return person(site,'Sample'+str(k),'A_Partner_FigureEight_Sample'+str(k)+'_Echo' if site=='club' else P+'/A_Sample'+str(k)+'AtBench',p,yaw,scale,k*.7)
def mist(site,n,p,size):
 a=mesh(n,cube,pt(site,p),size,mat=B+'/M_LowerLineFog');a.static_mesh_component.set_cast_shadow(False)
colors={'market':warm,'club':pink,'salvage':mint,'alley':(.17,.55,.35),'forgotten':warm,'industry':(.95,.41,.13),'family':(1,.64,.34),'gate':(.40,.68,.77),'notices':(.83,.66,.44),'platform':blue}
for site,col in colors.items():
 for i in (-1,0,1):
  local_piece(site,site+' / gallery '+str(i),'WardArcade',(i*800,0,0))
  local_prop(site,'Upper facade','SM_KG_LanternTenements',(i*1040,1060,-750),.45)
  local_prop(site,'Across the alley','SM_KG_MarketArcade',(i*1250,-1700,-600),.64)
  lamp(site,'workshop cornice',(i*650+60,154,345),(i*650,12,100),col,360,920,133,32)
  lamp(site,'ceiling bounce',(i*760,-300,310),(i*760,90,101),(.52,.64,.76),220,960,140,95)
  slab(site,'Old lintel',(i*800,250,430),(810,40,24),'RailRoof')
for i in (-1,0,1):
 local_piece('market','Broth / counter '+str(i),'Cookshop',(i*450,105,0))
 miner('market',(i*450+17,167,0),i+2,167)
 resident('market',(i*450-64,15,0),1+(i+1)%3,3)
 mist('market','Boiler vapor',(i*450,102,188),(.79,.54,1.04))
placard('market','Cook',(0,259,360),370,108)
for i in range(6):resident('club',(-255+(i%3)*205,40+(i//3)*108,0),i%4+1,174 if i>2 else -10)
placard('club','Club',(0,230,337),440,135);local_prop('club','Afterhours / hologram projector','SM_Neon_Projector',(-370,90,0),.40)
a=local_prop('club','Vesper / revolving light sculpture','SM_Neon_LineOrrery',(-370,90,148),.24);rot(a,5,[(0,0),(230,1570)])
for i in (-1,0,1):local_piece('salvage','Salvage / load testing','SalvageCounter',(i*350,77,0))
miner('salvage',(12,129,0),1,135);local_prop('salvage','Parts / field computer','SM_Q_ServicePC',(-267,75,167),.6)
placard('salvage','Parts',(0,239,321),400,113);local_prop('salvage','Fossilized drive unit','SM_EX47E_GauntletPort',(235,72,130),.43)
a=local_prop('salvage','Noncontact diagnostics','SM_Neon_LineOrrery',(-58,71,155),.12);rot(a,5,[(0,0),(230,710)])
spark=lamp('salvage','Cold solder arc',(22,64,116),(20,80,104),(.47,.81,1),42,176,3,3)
intensity(spark,[(t,12+103*abs(math.sin(t*19)*math.sin(t*5))**5) for t in [i/8 for i in range(680,864)]])
placard('alley','Alley',(-186,253,219),195,60)
miner('alley',(-23,49,0),0,-50);miner('alley',(45,66,0),2,114,'A_Miner_Bar_Listening')
a=local_prop('alley','Wrapped memory relay','SM_Al_LiddedCup',(0,0,0),.7);bound=a.static_mesh_component.static_mesh.get_bounds().origin
pathkeys(a,[(102,*pt('alley',(-10-bound.x*.7,49-bound.y*.7,91-bound.z*.7))),(105,*pt('alley',(22-bound.x*.7,59-bound.y*.7,94-bound.z*.7)))])
for i in range(5):slab('alley','Foreground security grille',(-225+i*86,-180,177),(4,6,355),'RailRoof')
placard('forgotten','Prosper',(40,246,317),487,131);local_prop('forgotten','Warm air return','SM_Q_AirReturn',(-80,168,48),.62)
# An exhausted worker lies horizontally on the warmed bench below the housing placard.
local_piece('forgotten','Refit bench','ReupholsteredBench',(-21,92,0))
sleep=person('forgotten','Sample1',P+'/A_Sample1AtBench',(-88,98,67),0,.87,1.3)
sleep.set_actor_rotation(R(roll=0,pitch=-89,yaw=0),False)
mist('forgotten','Condensation at the outlet',(-105,128,76),(1.6,.61,.55))
local_prop('industry','Foundry press','SM_KG_RockPumps',(130,1300,-730),.47)
for i in (-1,0,1):
 local_piece('industry','Load transfer gantry','DoubleHoist',(i*852,120,0))
 part=local_prop('industry','Freight / tagged assembly','SM_EX47E_GauntletStarboard',(i*610,100,312),.85)
 pathkeys(part,[(0,*pt('industry',(i*610,100,298))),(115,*pt('industry',(i*610,100,225))),(123,*pt('industry',(i*610+242,100,316))),(230,*pt('industry',(i*610+242,100,316)))])
miner('industry',(-146,29,0),2)
placard('family','Family',(-5,248,306),365,105)
local_piece('family','Community supper','Cookshop',(-311,140,0),.72)
for i in range(2):resident('family',((-84,51,1),(84,48,1))[i],(1,4)[i],(-38,45)[i],(.63,.68)[i])
miner('family',(-190,148,0),2);miner('family',(230,161,0),0,130)
robot=local_piece('family','Tin runner / homemade wind-up toy','TinRunner',(-105,-8,2))
pathkeys(robot,[(0,*pt('family',(-105,-8,2))),(123,*pt('family',(-105,-8,2))),(128,*pt('family',(88,1,2))),(132,*pt('family',(34,9,2))),(147,*pt('family',(-88,5,2))),(153,*pt('family',(55,-4,2)))])
for i in range(10):slab('gate','Bulkhead blade',((i-4.5)*45,138,210),(42,31,420),'BlueSteel')
for j in range(3):slab('gate','Reinforcement',(0,118,76+j*115),(470,24,27),'RailOxide')
placard('gate','Gate',(283,92,190),161,72);miner('gate',(209,4,0),1);miner('gate',(-275,38,0),0,38)
placard('notices','Notices',(0,226,165),475,255)
for i in range(7):local_prop('dark','Service passage '+str(i),'SM_DT_Bay_'+str(14+i).zfill(2),(0,-(14-5)*520,0))
for i in range(6):
 y=110+i*465
 a=lamp('dark','Fluorescent '+str(i),(260,y,330),(10,y+142,40),(.40,.55,.69),150,810,90,12)
 if i>=3:intensity(a,[(0,175),(141,175),(142.28,60),(142.42,165),(142.71,4),(142.86,90),(143.12,0),(230,0)])
for j in range(6):
 drop=mesh('Leak / condensation', '/Engine/BasicShapes/Sphere',pt('dark',(65,500,273)),(.012,.012,.042),mat='TrainNickel')
 ch=transform(drop)[1][2]
 for i in range(12):
  t=136+i*.91+j*.12
  key(ch,round(t*24),pt('dark',(0,0,285))[2]);key(ch,round((t+.64)*24),pt('dark',(0,0,4))[2])
placard('platform','Station',(0,230,334),430,119)
for j in range(3):miner('platform',(280+j*116,100,0),j)
for i in range(7):local_piece('bridge','Cinder Row footbridge','Footbridge',(0,(i-3)*780,0))
for i in range(4):
 for x in (-190,190):slab('bridge','Suspension rod',(x,(i-1.5)*1080,870),(6,6,1820),'TrainNickel')
lamp('bridge','Window light',(340,290,240),(0,100,100),warm,580,1400)
for who,x,y,rate in [('Jay',-44,0,1.),('Ryder',34,27,.99)]:
 mover('Platform exit / '+who,who,pt('platform',(x-120,-220+y,1)),149,11,-93,rate)
 mover('Suspended bridge / '+who,who,pt('bridge',(x,870+y,1)),160,13,180,rate)
# Pedestrians cross at the recorded stride speed on different lanes and on different phases.
def passer(site,k,x,y,sec,dur,reverse=False,speed=1):
 sg=-1 if reverse else 1;kind='Sample'+str(k);z=1
 return ske(site+' / passer '+kind,'SK_'+kind,P+'/A_'+kind+'Homeward',pt(site,(x,y,z)),90 if reverse else -90,1,sec,sec+dur,[(sec,*pt(site,(x,y,z))),(sec+dur,*pt(site,(x+sg*96*dur*speed,y,z)))],offset=k*.19,rate=speed)
for site,start,dur in [('market',78,12),('salvage',91,11),('forgotten',104,10),('gate',126,11),('notices',131,9),('family',144,7),('platform',149,11)]:
 for k,y,back,speed in [(2,-87,False,.83),(3,-153,True,.94)]:
  passer(site,k,-582 if not back else 688,y,start+.86*(k-2),dur,back,speed)
# Posed on the bench, breathing quietly with the hands at rest.
sleep.set_actor_rotation(R(roll=0,pitch=-88,yaw=0),False)
# Shop talk carries into the upper gallery; a safety hood is just visible through the side gate.
protected=miner('gate',(-283,219,0),2,-48,'A_Miner_Bar_Listening')
# Visible droplets and bright filings at the soldering tip, staggered ballistic arcs.
for i in range(12):
 x=16+(i%3)*1.8;y=61+(i%4)*2;z=111
 a=mesh('Coil merchant / hot filing', '/Engine/BasicShapes/Sphere',pt('salvage',(x,y,z)),(.010,.011,.028),mat='Amber')
 ch=transform(a)[1]
 for k in range(8):
  at=93.2+k*.86+i*.035
  for dt in (0,.14,.37,.48):
   fade=1 if dt and dt<.38 else .001
   for c,val in zip(ch[:3],pt('salvage',(x+dt*(27+(i%4)*13),y-dt*(19+i*3),z+dt*(38+i*2)-dt**2*290))):key(c,round((at+dt)*24),val)
   for c,sz in zip(ch[6:9],(.010,.011,.028)):key(c,round((at+dt)*24),sz*fade)
