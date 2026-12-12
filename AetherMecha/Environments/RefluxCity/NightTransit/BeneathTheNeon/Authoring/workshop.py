# Home and gantry occupy the same block. The friends enter through the bridge landing.
for site,width,depth,height in [('loft',1240,880,410),('bay',1960,1500,810)]:
 for i in range(5):
  slab(site,'Steel floor seam',((i-2)*width/5,0,-9),(width/5-1.4,depth,18),'TreadSteel')
  slab(site,'Brick infill',((i-2)*width/5,depth/2,height/2),(width/5-3,22,height),'TenementBrick')
  slab(site,'Roof purlin',((i-2)*width/5,0,height-6),(19,depth+8,29),'Iron')
  if i%2==0:
   for side in (-1,1):slab(site,'Column',(side*width*.49,(i-2)*depth/4,height/2),(30,42,height),'RailOxide')
 for side in (-1,1):slab(site,'Side wall',(side*width*.50,-12,height/2),(20,depth-20,height),'Concrete')
 slab(site,'Workshop roof',(0,0,height+6),(width,depth,12),'RailRoof')
for model,p in [('SM_Q_Galley',(-446,331,0)),('SM_Q_KitLocker',(440,347,0)),('SM_Q_ComputeBay',(234,363,0)),('SM_Q_ShiftStores',(-465,-219,0)),('SM_Q_RepairBench',(-153,350,0))]:
 local_prop('loft','Home / '+model,model,p)
local_piece('loft','Reupholstered tram couch','ReupholsteredBench',(-228,28,0),1.15,12)
local_piece('loft','Upholstered armchair','ReupholsteredBench',(129,31,0),(.61,.90,1),-24)
for model in ('SM_Al_Workdesk','SM_Al_BenchClutter','SM_Al_Monitors','SM_Al_Tofu','SM_Al_LiddedCup'):local_prop('loft','Jay / '+model,model,(246,80,0))
local_piece('loft','Ryder / unfinished drive train','SalvageCounter',(-381,101,0),.78)
local_prop('loft','Late-night entertainment','SM_Q_ServicePC',(-123,203,106),.68)
placard('loft','Loft',(-117,416,251),221,71)
for i in range(4):
 x=-441+i*290;slab('loft','Hand-wired practical',(x,169,302),(92,14,9),'Amber')
 lamp('loft','Copper shade',(x,131,296),(x,54,91),warm,365,715,84,32)
lamp('loft','Terminal wash',(223,101,145),(180,19,142),mint,19,205)
local_piece('bay','Double hoist A','DoubleHoist',(-420,170,0));local_piece('bay','Double hoist B','DoubleHoist',(420,170,0))
for i in (-1,1):
 local_piece('bay','Power pedestal','CalibrationStand',(i*305,-12,0),1.4)
 local_prop('bay','Wall spares','SM_Al_Spares',(i*677,330,0),1.1)
 local_prop('bay','Tool crib','SM_Q_RepairBench',(i*675,122,0),.95)
 for j in range(3):slab('bay','Pitted charging rail',(i*394+(j-1)*78,155,2),(14,425,4),'RailOxide')
local_piece('bay','Spare cylinders','SalvageCounter',(-665,-91,0),.78)
placard('bay','Cal',(371,530,379),348,107)
rig=json.loads((D/'rig.json').read_text())
anchor=(-5665,9300,-2902)
def install_mech(site,x,y,name,mode,scale=1):
 # Recreate the saved EX-47E assembly in its mount pose. A common pivot moves the
 # complete forearm and hand; the parked machines retain their original cockpit sizes.
 pivot=next(r['p'] for r in rig if r['name']=='Lantern loader | GauntletPort')
 for r in rig:
  k=r['name'].split(' | ')[-1];low=k.lower()
  if 'beam' in low or 'mist' in low or 'stairs' in low or 'operator visor' in low:continue
  v=[(j-a)*scale for j,a in zip(r['p'],anchor)]
  pos=pt(site,(x+v[0],y+v[1],v[2]))
  a=art(name+' / '+k,r['mesh'],pos,tuple(s*scale for s in r['s']),folder='Maintenance bays / '+name)
  ro,pi,ya=r['r'];a.set_actor_rotation(R(roll=ro,pitch=pi,yaw=ya),False);c=a.static_mesh_component
  for j,m in enumerate(r['mat']):
   if m:c.set_material(j,load(m))
  if mode=='mechanical' and ('Gauntlet' in k or 'UpperArm' in k):
   for j,slot in enumerate(c.get_material_slot_names()):
    if any(s in str(slot).lower() for s in ('ochre','bone','ceramic','ivory')):c.set_material(j,load(mats+'Oxide'))
  if mode in ('mechanical','industrial') and k in ('GauntletPort','HandPort'):
   ch=transform(a)[1];seg=[(193,0),(195.7,-6),(197.5,-25),(199,-27),(201,-9),(203,0)] if mode=='mechanical' else [(113,0),(116,-19),(120,-32),(123,0)]
   for t,angle in seg:
    ang=math.radians(angle);dy=(r['p'][1]-pivot[1])*scale;dz=(r['p'][2]-pivot[2])*scale
    key(ch[1],round(t*24),pos[1]+dy*(math.cos(ang)-1)-dz*math.sin(ang));key(ch[2],round(t*24),pos[2]+dy*math.sin(ang)+dz*(math.cos(ang)-1));key(ch[3],round(t*24),ro+angle)
  if mode=='computed' and ('searchlight pan' in low or k.startswith('Lamp') or 'impeller' in low):
   rot(a,5,[(0,ya),(203,ya),(205,ya-12),(207.5,ya+14),(210,ya),(230,ya)])
for x,name,mode in [(-392,'Ryder / endurance rig','mechanical'),(392,'Jay / survey rig','computed')]:install_mech('bay',x,150,name,mode)
install_mech('industry',190,206,'Foundry / lift rig','industrial',.88)
for i,(x,col) in enumerate([(-470,warm),(420,(.75,.60,.38)),(0,(.36,.50,.72))]):
 a=lamp('bay','Hoist bank '+str(i),(x,-198,526),(x,150,228),col,1040,1340,215,81)
 t=179+.95*i;intensity(a,[(0,1),(t,1),(t+.16,390),(t+.33,230),(t+.67,1020),(230,1020)])
 slab('bay','Hooded strip',(x,123,592),(158,20,11),'Amber')
lamp('bay','Cool rim',(0,508,489),(0,95,270),blue,680,1410,330,110)
a=lamp('bay','Jay / return from telemetry',(389,38,327),(391,176,291),mint,180,360,57,25)
intensity(a,[(0,4),(203,4),(205,70),(207,171),(211,115),(230,90)])
for site,sec,dur,poses in [('loft',171,12,[(-203,-57,0,-37),(24,-53,0,39)]),('bay',179,51,[(163,-59,0,125),(49,-47,0,-115)])]:
 for (x,y,z,yaw),who in zip(poses,['Jay','Ryder']):
  ske(site+' / '+who,'SK_Jay_FlightBomber' if who=='Jay' else 'SK_Ryder',P+'/A_'+who+'AtBench',pt(site,(x,y,z)),yaw,1,sec,sec+dur,offset=1.2 if who=='Ryder' else 0,rate=.83 if who=='Ryder' else 1)

for side in (-1,1):
 for j in range(4):
  local_prop('bay','Below the mezzanine / switchgear','SM_Q_ComputeBay',(side*(575+j*83),496,0),.81)
local_prop('bay','Jay / diagnostic bench','SM_Q_ServicePC',(239,-23,120),.56,-25)
for x in range(-600,601,150):
 slab('bay','Workshop transom',(x,733,585),(123,9,87),'BlockGlass')
 slab('bay','Warm transom',(x,727,584),(107,4,3),'Amber')
