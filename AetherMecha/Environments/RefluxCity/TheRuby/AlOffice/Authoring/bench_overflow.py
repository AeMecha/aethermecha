"""Layered, hand-sorted stacks, IC trays, cable reels and specialist repair tools."""
# Each sheaf has four separately mapped cut edges. Small positional drifts
# accumulate into leaning, thumbed stacks. One mesh keeps the set light in game.
def paperwork(name,x,y,z,w,h,height,az,seed,top):
 rr=random.Random(seed);verts=[];faces=[];faceuv=[];slots=[];sheets=round(height/.42)
 leanx=rr.uniform(-2.2,2.2);leany=rr.uniform(-1.6,1.6)
 fork=rr.uniform(.42,.71);turn=rr.choice((-1,1))*rr.uniform(.075,.135)
 tabs=set(rr.sample(range(2,sheets-1),max(1,sheets//8)))
 for j in range(sheets):
  t=j/sheets;fan=max(0,min(1,(t-fork)*5))
  a=az+.06*sin(t*8+seed)+rr.uniform(-.042,.042)+turn*fan
  ox=x+.83*sin(t*5+seed)+rr.uniform(-.52,.52);oy=y+.61*sin(t*8-seed)+rr.uniform(-.45,.45)
  ox+=t*leanx+fan*.95;oy+=t*leany-fan*.45
  if j in tabs:
   ox+=rr.choice((-1,1))*rr.uniform(1.55,3.15);oy+=rr.uniform(-1.2,1.2);a+=rr.uniform(-.075,.075)
  left=w*.5+rr.uniform(-.23,.23);deep=h*.5+rr.uniform(-.2,.2)
  offset=len(verts)
  for lift in (0,height/sheets-.014):
   for px,py in [(-left,-deep),(left,-deep),(left,deep),(-left,deep)]:
    xx,yy=rotate(px,py,a);verts.append(pt((ox+xx,oy+yy,z+height*t+lift)))
  for k in range(4):
   n=(k+1)%4;faces.append(tuple(offset+i for i in (k,n,n+4,k+4)));slots.append(0)
   shift=rr.random()*.82;faceuv.append([(shift,.02),(shift+.29,.02),(shift+.29,.96),(shift,.96)])
  faces.append((offset+4,offset+5,offset+6,offset+7));slots.append(1 if j==sheets-1 else 2)
  faceuv.append([(0,1),(1,1),(1,0),(0,0)])
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update();uv=mesh.uv_layers.new(name='UVMap')
 ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob);mat(ob,name,'FolioEdges')
 for n in (top,'Ivory'):
  if n not in materials:materials[n]=bpy.data.materials.new(n)
  mesh.materials.append(materials[n])
 for face,ids,tex in zip(mesh.polygons,slots,faceuv):
  face.material_index=ids
  for i,p in zip(face.loop_indices,tex):uv.data[i].uv=p
 # Two loose pages curl upward at the edge of the taller bundles.
 if height>7 and seed%3!=0:
  # A duplicate form is caught under the top bundle; model the curled edge
  # and dog-ear in 3D so it breaks silhouette from the doorway.
  cx,cy=ox+rr.uniform(-1.3,1.3),oy+rr.uniform(-1.3,1.3);turn=a+rr.choice((-1,1))*.105
  def corner(px,py,lift):
   xx,yy=rotate(px*w,py*h,turn);return pt((cx+xx,cy+yy,z+height+lift))
  corners=[(-.5,-.5,.035),(.5,-.5,.035),(.5,.31,.11),(.33,.5,.07),(-.5,.5,.11),(.40,.395,1.00)]
  mesh=bpy.data.meshes.new('Curl');mesh.from_pydata([corner(*v) for v in corners],[],[(0,1,2,3,4),(2,5,3)]);mesh.update();uv=mesh.uv_layers.new(name='UVMap')
  ob=bpy.data.objects.new('Dog-eared work order',mesh);bpy.context.collection.objects.link(ob);mat(ob,'Dog-eared work order',top);mesh.materials.append(materials['Ivory'])
  for face in mesh.polygons:
   face.material_index=face.index
   for li in face.loop_indices:
    px,py,_=corners[mesh.loops[li].vertex_index];uv.data[li].uv=(px+.5,.5-py)
# Tall stacks sit behind the open tofu carton and to either side of the monitors.
# The central sightline on the cup, pig and CRT glass stays open.
stacks=[
 (8,99,80.1,23,15,13.3,-.11,'ShiftNote'), (29,87,79.1,20,15,11.7,.22,'CircuitNote'),
 (67,-46,79.9,23,16,19.6,.10,'StoresNote'),(121,53,78.3,20,15,15.3,-.19,'CircuitNote'),
 (88,87,77.4,18,13,10.1,.32,'ShiftNote'),(-33,98,77.15,15,10,9.0,.16,'StoresNote'),
 (109,-40,76.75,22,16,14.1,-.12,'ShiftNote'),
 (48,-51,75.3,15.5,22,23.4,-.04,'CircuitNote'),(128,-35,75.3,14,22,19.2,.06,'StoresNote'),
 (131,7,75.3,13,20,13.4,-.09,'ShiftNote'),(89,-9,75.3,12,16,9.7,.12,'CircuitNote'),
 (58,99,75.3,23,13,10.5,-.09,'StoresNote'),(121,105,75.3,20,10,13.2,.055,'ShiftNote'),
 (-40,84,75.3,13.5,8,6.4,-.07,'CircuitNote'),(-16,101,75.3,14,11,11.9,.06,'StoresNote'),
 (37,55,75.3,12,9,8.1,-.15,'ShiftNote'),(126,27,75.3,17,11,7.7,.19,'StoresNote')]
for i,(x,y,z,w,h,ht,az,top) in enumerate(stacks):
 paperwork('Shift '+str(106+i)+' / filed work orders',x,y,paper_tops.get((x,y),z),w,h,ht,az,341+i,top)
# A shallow pull-out on the aisle side contains the oldest ledgers.
cube('Steel records ledge',(11,104,48),(65,12,2.1),'Grey',.40)
for i,x in enumerate((-10,12,33)):paperwork('Previous shift records',x,105,49.1,18,12,10+i*3,.05*(-1)**i,401+i,'StoresNote')
# Molded pin-tray: many visibly different loose chips and sockets, plus rows of headers.
def components(x,y,z,angle,w,h,rows,cols,seed):
 rr=random.Random(seed)
 def p(xx,yy,zz):
  dx,dy=rotate(xx,yy,angle);return (x+dx,y+dy,z+zz)
 cube('ESD parts tray',p(0,0,.22),(w,h,.44),'Mat',.25,angle)
 for i in range(rows):
  for j in range(cols):
   xx=(j-(cols-1)/2)*w/cols+rr.uniform(-.28,.28);yy=(i-(rows-1)/2)*h/rows+rr.uniform(-.25,.25)
   ww,hh=rr.choice([(1.4,2.1),(1.9,2.7),(2.7,2.7),(1.1,1.6)]);z0=.76
   cube('Ceramic processor',p(xx,yy,z0),(ww,hh,.52),'IC',.10,angle)
   if (i+j)%3==0:cube('Etched part index',p(xx,yy,z0+.272),(ww*.66,.19,.035),'Grey',.02,angle)
   for sign in (-1,1):
    for k in range(4):
     cube('Tinned pin',p(xx+sign*(ww/2+.16),yy+(k-1.5)*hh*.22,.51),(.45,.14,.13),'Solder',.02,angle)
components(-15,64,75.36,.08,19,10,2,5,825)
components(104,44,75.36,-.18,16,13,3,4,917)
components(73,81,75.36,.29,15,10,2,4,918)
# Two anti-static rails full of plug-in ICs protrude from the service tray.
for j in range(2):
 x,y=29+j*3.3,101
 cube('IC transport rail',(x,y,76.1),(2.7,13,1.3),'Mat',.20)
 for k in range(5):cube('Rail mounted IC',(x,y-5.3+k*2.6,76.91),(2.00,1.75,.49),'IC',.08)
# Soldering iron in a coiled holder, a spring-loaded desoldering pump and a solder reel.
x,y=81,-57
cube('Solder station base',(x,y,76.55),(15,13,2.5),'BlackSteel',.75,.10)
wire('Iron stand coil',[(x-2.+.14*k,y+2.05*cos(.38*k),80.3+.14*k+2.05*sin(.38*k)) for k in range(60)],.32,'Steel')
rod('Iron shaft',(x-2.4,y,79.9),(x+5.9,y,88.4),.42,'Steel')
rod('Iron insulated grip',(x+5.7,y,88.15),(x+10.3,y,93.1),1.11,'RedGrip')
wire('Iron cable',[(x+10.4,y,93.1),(x+13,y-2,88),(x+6,y-5,78),(x+15,y-6,75.8)],.27,'IC')
for z in (76.1,79.9):cone('Solder reel flange',(78,37,z),3.87,3.87,.62,'Ochre')
cone('Wound solder',(78,37,78),3.05,3.05,3.21,'Steel')
for i in range(8):cone('Reel layer',(78,37,76.5+i*.39),3.13,3.13,.13,'Solder')
rod('Desoldering pump',(40,78,76.5),(55,84,76.5),.98,'Grey');rod('Pump plunger',(54.4,83.7,76.5),(58,85,76.5),.52,'Steel')
# Wrenches, calipers, a nut spinner, a headlamp and two spools of salvaged jumper cable.
for j,(x,y,az) in enumerate([(46,59,-.25),(101,95,.33),(-1,83,.29)]):
 def q(a,b,z):
  xx,yy=rotate(a,b,az);return(x+xx,y+yy,z)
 rod('Spanner handle',q(-5.,0,75.98),q(5.,0,75.98),.52,'Steel')
 for s in (-1,1):
  wire('Open wrench jaw',[q(4.4,0,75.98),q(5.5,s*1.29,75.98),q(7.3,s*1.12,75.98)],.46,'Solder')
 cone('Ring-end wrench',q(-5,0,75.93),1.05,1.05,.47,'Solder')
cube('Caliper beam',(109,63,76.0),(16.,.60,.50),'Steel',.15,.13)
for k in (0,1):cube('Caliper jaw',(101.6+k*4.2,64.5,76.3),(.80,4,.54),'Solder',.17,.13)
cube('Caliper slider',(106,62.9,76.68),(3.3,1.8,.72),'BlackSteel',.2,.13)
for j,(x,y) in enumerate([(95,52),(110,-14)]):
 for k in range(4):
  wire('Wound donor lead',[(x+(3.5+k*.21)*cos(t*.25),y+(2.7+k*.23)*sin(t*.25),75.95+k*.32+.09*sin(t*.60)) for t in range(28)],.24,'RedGrip' if j==0 else 'Wire')
cone('Bit cup',(127,-9,78.1),2.7,3.16,5.5,'Grey')
for j in range(6):rod('Stubby driver', (126+(j%3)*.81,-9+j%2,78.9),(124.9+(j%3)*2.0,-10+j%2*2.6,83.5+j%3),.34,'Solder')
