"""Position the displays on Kiln Gate and animate the two optical projectors."""
import math
def place(mesh,material,ue):
 signs='City displays / Neon';panels='City displays / Phosphor';projections='City displays / Projections'
 mesh('Kiln Gate | enamel sign backpan','/Engine/BasicShapes/Cube',(645,4856,-3665),(20.6,.19,3.22),folder=signs,override=material('Iron').get_path_name().split('.')[0])
 for x in [-219,1495]:
  mesh('Kiln Gate | cabinet foot','/Engine/BasicShapes/Cube',(x,4934,-3831),(.27,2.22,.28),folder=signs,override=material('Iron').get_path_name().split('.')[0])
 gate=mesh('Kiln Gate | blue neon over canopy','Neon_KilnGate',(645,4818,-3665),(1.22,1.05,1.28),folder=signs)
 for i,slot in enumerate(gate.static_mesh_component.get_material_slot_names()):
  if str(slot)=='NeonRose':gate.static_mesh_component.set_material(i,material('GateLetter'))
 mesh('Relay | jade blade on the west tower','Neon_Relay',(-5350,8940,-3380),(.96,1.,1.),folder=signs)
 mesh('Night market | two-color marquee','Neon_NightMarket',(4590,4995,-5530),(1.32,1.,1.20),folder=signs)
 def screen(n,p,scale,which):
  a=mesh(n,'Neon_DisplayCase',p,scale,folder=panels);comp=a.static_mesh_component
  for i,s in enumerate(comp.get_material_slot_names()):
   if str(s)=='LineDisplay':comp.set_material(i,material(which))
 screen('Lower Transit | departures and transfer board',(2215,9160,-3770),(1.35,1.2,1.25),'GateDispatch')
 screen('The Bellows | live pressure board',(-3550,9870,-4605),(1.09,1.,1.04),'HeatDisplay')
 screen('Outer ring | lift landing indicator',(3580,4545,-4036),(.57,.65,.59),'LineDisplay')
 screen('Canary Exchange | night shift market',(2180,9550,-2880),(.57,.62,.55),'CanaryExchange')
 # Dedicated lamp bases on the canopy and on the roof's maintenance curb.
 for label,p,height in [('Canopy',(-1330,5245,-4057),4.6),('Roof',(2210,9825,-3137),9.1)]:
  if label=='Roof':
   mesh('Canary | projection tower','/Engine/BasicShapes/Cylinder',(p[0],p[1],p[2]+140),(2.7,2.7,2.83),folder=projections,override=material('Iron').get_path_name().split('.')[0])
   p=(p[0],p[1],p[2]+281)
  mesh(label+' | projector lens housing','Neon_Projector',p,folder=projections)
  cone=mesh(label+' | scattered light over lens','Neon_Cone',(p[0],p[1],p[2]+90),(.85,.85,height),folder=projections)
  cone.static_mesh_component.set_cast_shadow(False)
 orb=mesh('Kiln Gate | projected line orrery','Neon_LineOrrery',(-1330,5245,-3427),(1.05,1.05,1.05),folder=projections)
 bird=[mesh('Canary | '+n,'Neon_Canary'+n,(2210,9825,-1980),(1.36,1.36,1.36),folder=projections) for n in ('Body','Near','Far')]
 for actor in [orb,*bird]:actor.static_mesh_component.set_cast_shadow(False)
 return orb,bird
def animate(displays,xf,key,xyz,ue,frames):
 orb,bird=displays;_,orbit=xf(orb)
 for f in range(0,frames+1,12):
  t=f/24;key(orbit[5],f,27.+t*5.4);key(orbit[4],f,10.+4.2*math.sin(.14*t))
 tracks=[xf(a)[1] for a in bird]
 for f in range(0,frames+1,4):
  t=f/24.;phase=t*2.37+.13*math.sin(t*.50)
  yaw=28.+8.0*math.sin(t*.18);roll=5.2*math.sin(t*.53);pitch=3.2*math.cos(t*.56)
  pos=ue.Vector(2210+84.*math.sin(t*.26),9825+59.*math.cos(t*.26),-1980+32.*math.sin(t*.54)-11.*math.cos(phase))
  cy,sy=math.cos(math.radians(yaw)),math.sin(math.radians(yaw))
  cp,sp=math.cos(math.radians(pitch)),math.sin(math.radians(pitch))
  cr,sr=math.cos(math.radians(roll)),math.sin(math.radians(roll))
  forward=ue.Vector(cp*cy,cp*sy,sp);right=ue.Vector(sr*sp*cy-cr*sy,sr*sp*sy+cr*cy,-sr*cp)
  up=ue.Vector(-cr*sp*cy-sr*sy,cy*sr-cr*sp*sy,cr*cp)
  for side,ch in zip((0,-1,1),tracks):
   pivot=pos+forward*18.+right*(side*56.)+up*30. if side else pos
   xyz(ch,f,pivot.to_tuple());key(ch[5],f,yaw);key(ch[4],f,pitch)
   stroke=22.+24.*math.sin(phase)+3.5*math.sin(2*phase-.38)
   key(ch[3],f,roll-side*stroke)

