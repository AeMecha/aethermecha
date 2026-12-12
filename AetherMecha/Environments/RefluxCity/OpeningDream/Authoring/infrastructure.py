from pathlib import Path
root=Path(__file__).resolve().parents[1]
common=(root.parent/'DreamsTunnel/Authoring/tunnel.py').read_text()
exec(common[:common.index('def arch(')])
out=root/'Source';rng=random.Random(89134)
# A ringed boiler exchange gives the skyline an architectural landmark at every scale.
g=Batch()
for z,r,top,mat in [(-108,10,-61,'Mills'),(-61,9,-39,'Ward'),(-39,6.3,-29,'Oxide'),(-29,4.6,-23,'Iron')]:
 tube((0,0,z),(0,0,top),r,mat,24,r*.92)
 for zz in [z+.25,top-.65]:tube((0,0,zz),(0,0,zz+.48),r*1.04,'Iron',24)
for i in range(16):
 a=i*pi/8;x=cos(a);y=sin(a)
 tube((10.4*x,10.4*y,-100),(9.52*x,9.52*y,-38.5),.19,'Brass',7)
 tube((9.40*x,9.40*y,-39),(6.15*x,6.15*y,-28.8),.13,'Oxide',6)
 if i%2==0:tube((7.2*x,7.2*y,-39),(7.2*x,7.2*y,-34),.48,'Iron',9)
for z,r in [(-65,11),(-41,10),(-29.45,6.8)]:
 tube((0,0,z),(0,0,z+.38),r,'Ice' if z==-41 else 'Amber',48)
for x,y in [(-2.4,0),(2.4,0),(0,3.1)]:
 tube((x,y,-23),(x,y,-12.6+x*.7),1.22,'Oxide',14,.89)
 for zz in [-21,-18,-15]:tube((x,y,zz),(x,y,zz+.22),1.27,'Iron',12)
tube((0,0,-26),(0,0,-5.1),.13,'Brass',9);tube((0,0,-5.1),(0,0,-4.8),.17,'Signal',10)
g.save('SM_Exchange')
g=Batch()
for x,y in [(-111,139),(133,192),(-62,255),(55,319),(-177,57),(188,57)]:
 for z in [-76,-29,12]:
  tube((x,y,z),(x,y,z+1.3),12.1,'Iron',14)
  if z<0:tube((x,y,z+.33),(x,y,z+.5),12.18,'Amber',14)
# Suspended power spans and their catenaries cross between the rock pile foundations.
for a,b in [((-111,139,12),(133,192,19)),((-62,255,28),(55,319,24)),((-177,57,-12),(-111,139,-20)),((133,192,8),(188,57,-5))]:
 va=V(a);vb=V(b)
 for no in range(5):
  last=va+V((0,no*.43,0))
  for j in range(1,19):
   q=j/18;v=va.lerp(vb,q)+V((0,no*.43,-(9+no*.58)*sin(pi*q)))
   tube(last,v,.16 if no<2 else .08,'Cable',5);last=v
 for j in range(0,14):
  v=va.lerp(vb,j/14);tube(v,v+V((0,0,-1.8)),.13,'Iron',6)
 box(((va.x+vb.x)/2,(va.y+vb.y)/2,0),(1,1,1),'Iron')
g.save('SM_CableGalleries')
g=Batch();box((0,0,-153),(670,690,3),'Concrete')
for x in range(-246,247,27):
 box((x,116,-151.1),(3.6,510,.4),'Iron')
 for y in range(-110,363,10):
  box((x+2,y,-150.75),(.16,3,.06),'Amber' if x%2 else 'Ice')
for y in range(-106,366,26):
 box((0,y,-150.97),(640,3.7,.28),'Iron')
 for x in range(-250,250,11):box((x,y+1.55,-150.73),(4,.10,.08),'Amber')
g.save('SM_LowerWard')
g=Batch()
for i in range(32):
 a=i*2*pi/32;b=(i+1)*2*pi/32
 g.face([(.17*cos(a),.17*sin(a),0),(2.81*cos(a),2.81*sin(a),16),(2.81*cos(b),2.81*sin(b),16),(.17*cos(b),.17*sin(b),0)],'Beam',[(i/32,0),(i/32,1),((i+1)/32,1),((i+1)/32,0)])
g.save('SM_ProjectorHaze')

