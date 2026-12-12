"""Fabricate Reflux street signs, display cases and the two projection installations."""
from pathlib import Path
root=Path(__file__).resolve().parents[1]
source=(root.parent/'DreamsTunnel/Authoring/tunnel.py').read_text()
exec(source[:source.index('def arch(')])
out=root/'Source'
# Continuous-bend letter paths. Multiple strokes reset on a second tube electrode.
letters={
 'A':['00 24 40','12 32'],'E':['40 00 04 44','02 32'],
 'G':['43 34 14 03 01 10 30 41 42 22'],'I':['04 44','24 20','00 40'],
 'K':['04 00','44 02 40'],'L':['04 00 40'],'N':['00 04 40 44'],
 'T':['04 44','24 20'],'R':['00 04 34 43 42 32 02','22 40'],
 'Y':['04 22 44','22 20'],'M':['00 04 22 44 40'],'H':['00 04','40 44','02 42'],
 'C':['43 34 14 03 01 10 30 41'],'F':['00 04 44','02 32'],'X':['04 40','44 00'],
 'S':['43 34 14 03 12 32 41 30 10 01'],'O':['10 01 03 14 34 43 41 30 10'],
 'B':['00 04 34 43 32 02','32 41 30 00'],'W':['04 10 22 30 44']}
def rounded(points,material,r):
 pts=[V(p) for p in points];outp=[pts[0]]
 for a,b,c in zip(pts,pts[1:],pts[2:]):
  step=min((b-a).length*.23,(c-b).length*.23,r*2.)
  p=b+(a-b).normalized()*step;q=b+(c-b).normalized()*step
  for j in range(5):
   t=j/4.;outp.append((1.-t)**2*p+2*t*(1-t)*b+t*t*q)
 outp.append(pts[-1])
 for a,b in zip(outp,outp[1:]):
  if (a-b).length>.001:tube(a,b,r,material,8)
def word(txt,height,z,mat):
 pitch=height*.93
 for i,ch in enumerate(txt):
  if ch==' ':continue
  center=((len(txt)-1)*.5-i)*pitch
  for stroke in letters[ch]:
   pts=[(center-(int(a)-2)*height*.172,-.28,z+int(b)*height/4.) for a,b in stroke.split()]
   rounded(pts,mat,height*.031)
def truss(w,h):
 # Thin open cabinet on a rear channel with leg brackets welded to the host.
 for z in (-h*.53,h*.53):
  box((0,.22,z),(w,.28,.13),'Iron')
 for i in [-.45,0,.45]:
  tube((w*i,.22,-h*.58),(w*i,.22,h*.58),.083,'Oxide',8)
  tube((w*i,.22,-h*.49),(w*i,1.42,-h*.49),.11,'Iron',8)
  tube((w*i,.22,h*.49),(w*i,1.38,h*.49),.09,'Iron',8)
g=Batch();truss(16.2,2.25);word('KILN GATE',1.91,-.91,'NeonRose')
for x in [-6.8,6.8]:tube((x,.15,-1.17),(x,.15,-2.09),.14,'Iron',8)
g.save('SM_Neon_KilnGate')
g=Batch();truss(3.0,12.7)
for i,ch in enumerate('RELAY'):word(ch,1.86,4.24-i*2.35,'NeonJade')
rounded([(-1.35,-.30,5.91),(-1.35,-.30,-5.58),(-.99,-.30,-5.96)],'NeonLilac',.078)
g.save('SM_Neon_Relay')
g=Batch();truss(10.4,3.9);word('NIGHT',1.62,.08,'NeonLilac');word('MARKET',1.47,-1.63,'NeonRose')
g.save('SM_Neon_NightMarket')
# The screen's UVs follow the existing Kiln Gate enamel artwork convention.
g=Batch();w,h=11.6,5.6
box((0,.14,0),(w+.36,.54,h+.38),'Iron')
for edge in [-1,1]:
 box((0,-.135,edge*(h*.5+.09)),(w+.26,.15,.11),'Brass')
 for dz in (-1.9,1.9):
  tube((edge*w*.36,.17,dz),(edge*w*.36,2.4,dz),.14,'Iron',8)
g.face([(-w/2,-.146,-h/2),(w/2,-.146,-h/2),(w/2,-.146,h/2),(-w/2,-.146,h/2)],'LineDisplay',[(0,0),(1,0),(1,1),(0,1)])
g.save('SM_Neon_DisplayCase')
def ring(center,r,normal,material,width,ell=1.,steps=40):
 n=V(normal).normalized();a=n.cross(V((0,0,1)) if abs(n.z)<.90 else V((0,1,0))).normalized();b=n.cross(a).normalized()
 pts=[V(center)+a*r*cos(2*pi*i/steps)+b*r*ell*sin(2*pi*i/steps) for i in range(steps+1)]
 cable(pts,width,material,7)
g=Batch()
for z,r,mat in [(0,1.38,'Oxide'),(.32,1.48,'Iron'),(.67,1.04,'Brass'),(.78,.82,'HoloWire')]:
 tube((0,0,z),(0,0,z+.15),r,mat,32)
for j in range(3):
 a=j*2*pi/3
 tube((cos(a)*1.03,sin(a)*1.03,.24),(cos(a)*1.32,sin(a)*1.32,.95),.105,'Iron',8)
g.save('SM_Neon_Projector')
# A transit orrery: interlocking service loops, stops and spokes suspended over a lens.
g=Batch()
for j,(r,z,normal,ell) in enumerate([(3.7,0,(.15,.89,.55),.61),(2.86,.18,(-.52,.5,.91),.73),(2.02,-.05,(.21,-.47,.86),1.)]):
 ring((0,0,z),r,normal,'HoloWire' if j!=1 else 'HoloViolet',.065,ell)
 n=V(normal).normalized();a=n.cross(V((0,0,1))).normalized();b=n.cross(a).normalized()
 for i in range(5+j):
  th=i*2*pi/(5+j)+j*.24;v=a*r*cos(th)+b*r*ell*sin(th)+V((0,0,z))
  ring(v,.21,(0,-1,.42),'HoloPearl',.053,1.,16)
tube((0,0,-1.4),(0,0,1.4),.092,'HoloWire',8);ring((0,0,0),.66,(.29,.88,.1),'HoloPearl',.086)
g.save('SM_Neon_LineOrrery')
# A miner's canary. Lofted cross sections form the breast, skull, bill and forked tail.
g=Batch()
def loft(sections):
 bands=[]
 for x,z,ry,rz in sections:
  bands.append([V((x,ry*cos(j*pi/12),z+rz*sin(j*pi/12))) for j in range(24)])
 for a,b in zip(bands,bands[1:]):
  for j in range(24):g.face([a[j],b[j],b[(j+1)%24],a[(j+1)%24]],'HoloMembrane')
 for k in [0,5,9,15,19]:cable([loop[k] for loop in bands],.031,'HoloWire',6)
loft([(-2.3,.20,.05,.08),(-1.27,.13,.60,.79),(-.25,.15,.86,1.06),(.57,.49,.68,.94),(1.1,1.02,.48,.53),(1.45,1.18,.58,.60),(1.90,1.15,.43,.46),(2.06,1.09,.22,.26)])
for sy in [-1,1]:
 edge=[(2.00,sy*.22,1.20),(2.80,0,1.08),(2.03,sy*.18,.97)]
 g.face(edge,'HoloMembrane');cable(edge,.058,'HoloPearl',8)
 ring((1.75,sy*.49,1.32),.127,(0,sy,0),'HoloPearl',.055,1.,16)
 for j in range(3):
  q=j/2;tip=V((-4.62+q*.84,sy*(.18+q*.81),.24-q*.35));a=V((-1.65,sy*.18,.18));b=V((-2.88,sy*(.40+q*.48),.21))
  g.face([a,b,tip],'HoloMembrane');cable([a,b,tip],.043,'HoloViolet' if j==0 else 'HoloWire',6)
g.save('SM_Neon_CanaryBody')
# Each wing pivots at the shoulder. Six overlapping sail-shaped flight feathers
# give the beating wings a legible edge against the dark architecture.
for side,tag in [(-1,'Near'),(1,'Far')]:
 g=Batch();rootp=V((0,0,0));wrist=V((.23,side*2.23,.64));elbow=V((-.46,side*1.25,.32))
 for j in range(7):
  q=j/6.;tip=V((-1.10-2.12*q,side*(5.30-2.86*q),1.74-1.40*q))
  knuckle=wrist.lerp(elbow,q);mid=knuckle.lerp(tip,.48)+V((-.24,0,.23))
  outer=knuckle.lerp(tip,.60)+V((.31,side*.09,.09))
  g.face([knuckle,mid,tip,outer],'HoloMembrane');cable([knuckle,mid,tip],.038,'HoloViolet' if j in (4,6) else 'HoloWire',7)
 g.face([rootp,elbow,wrist,V((.45,side*.41,.11))],'HoloMembrane')
 cable([rootp,elbow,wrist],.070,'HoloPearl',7)
 g.save('SM_Neon_Canary'+tag)

g=Batch();tube((0,0,0),(0,0,1),.20,'LensSpill',32,.51);g.save('SM_Neon_Cone')
