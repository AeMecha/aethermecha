"""Larger silhouettes for the pump gallery and fractured crown of the old headrace."""
from pathlib import Path
src=Path(__file__).with_name('tunnel.py').read_text()
# Use the same stock, plating, UV scale and Reflux world axes as the modular bore.
exec(src[:src.index('\nrotor()')])
def wheel(x,y,z,rad,wall_axis=True):
 def p(a,r):
  return (x,y+r*cos(a),z+r*sin(a)) if wall_axis else (x+r*cos(a),y,z+r*sin(a))
 cable([p(i*2*pi/40,rad) for i in range(41)],.036,'Oxide',8)
 for i in range(6):tube(p(i*pi/3,.07),p(i*pi/3+.05,rad),.025,'Brass')
 tube((x-.14,y,z),(x+.14,y,z),.065,'Brass',10) if wall_axis else tube((x,y-.14,z),(x,y+.14,z),.065,'Brass',10)
g=Batch()
for i,y in enumerate([32.1,44.5,52.5,66.8,76.4,86.1]):
 side=1 if i in (1,2,5) else -1
 # Riveted header tank, return bends, inspection ladders and drainage cocks.
 x=side*4.37
 tube((x,y-1.50,2.0),(x,y+1.50,2.0),.59,'Enamel',32)
 for off in [-1.54,-.77,.76,1.54]:
  tube((x,y+off-.055,2.0),(x,y+off+.055,2.0),.64,'Oxide',32)
  for j in range(9):
   a=j*2*pi/9;xx=x+.61*cos(a);zz=2+.61*sin(a)
   tube((xx,y+off-.078,zz),(xx,y+off+.078,zz),.037,'Brass',6)
 for off in [-.83,.83]:
  box((x,y+off,.89),(.81,.19,1.7),'Iron')
  tube((x,y+off,2.38),(x,y+off,4.02),.19,'Iron',16)
  tube((x,y+off,3.12),(x,y+off,3.20),.25,'Oxide',16)
  pts=[(x-side*.45*(1-cos(j*pi/16)),y+off,4.02+.45*sin(j*pi/16)) for j in range(9)]
  cable(pts,.19,'Iron',18)
  tube(pts[-1],(side*2.85,y+off,4.47),.19,'Iron',16)
 tube((side*4.43,y-.20,2.0),(side*3.30,y-.20,2.0),.14,'Oxide',16)
 wheel(side*3.29,y-.2,2.0,.34)
 for j in [-1,1]:
  xx=side*4.78; yy=y+1.88+j*.25
  tube((xx,yy,.2),(xx,yy,4.7),.034,'Iron',9)
 for j in range(15):
  z=.34+j*.29;tube((side*4.78,y+1.62,z),(side*4.78,y+2.14,z),.028,'Brass',8)
g.save('SM_DT_Pipeworks')
g=Batch()
for i,(y,side,size) in enumerate([(59.3,1,.68),(71.65,-1,1.0),(81.75,1,1.25),(88.55,-1,.83)]):
 # Overlapping piles have broad fractured faces and taper continuously to small chips.
 for j in range(180):
  off=rng.gauss(0,1.08)*size;x=min(4.85,max(2.10,3.96+rng.gauss(0,.46)*size))*side
  fall=max(.02,1.-abs(off)/(2.8*size))
  r=(.12+.59*fall*rng.random())*size
  if j<18:r*=1.45
  rubble(x,y+off,r)
 for j in range(9):
  a=(side*rng.uniform(3.67,4.96),y+rng.uniform(-.72,.81),rng.uniform(3.3,4.96))
  b=(side*rng.uniform(2.58,4.79),a[1]+rng.uniform(-.82,.83),rng.uniform(1.80,3.11))
  c=(b[0]-side*.26,b[1]+.17,b[2]-.38)
  cable([a,b,c],.025,'Oxide',7)
 # Broken I-section; battered web and parallel flanges descend off the promenade.
 a=V((side*4.63,y-.73,4.27));b=V((side*2.54,y+.36,.50))
 for dy in [-.13,.13]:
  tube(a+V((0,dy,0)),b+V((0,dy,0)),.071,'Iron',6)
 g.face([a+V((0,-.15,0)),a+V((0,.15,0)),b+V((0,.15,0)),b+V((0,-.15,0))],'Oxide')
 for j in range(3):
  xx=side*(3.1+j*.25);cable([(xx,y-1.35,.08),(xx-side*.10,y+.2,.47+j*.11),(xx+side*.14,y+.89,.13)],.024,'Oxide')
g.save('SM_DT_CaveIn')
g=Batch();y=92.57
for side in [-1,1]:
 for dz in [-.35,.35]:
  a=(side*3.75,y+.18,2.97+dz);b=(side*2.30,y-.16,2.97+dz)
  tube(a,b,.136,'Iron',18);tube(b,(side*1.44,y-.16,2.97+dz),.071,'Brass',16)
  box((side*3.78,y+.21,2.97+dz),(.37,.55,.47),'Oxide')
 box((side*1.34,y-.17,2.97),(.19,.25,1.04),'Oxide')
 for j in range(7):
  d=side*(.13+j*.17);tube((d,y-.13,2.97),(d+side*.10,y-.13,2.97),.106,'Iron',12)
wheel(0,y-.31,2.97,.48,False)
plate((0,y-.15,5.82),(1,0,0),2.14,.72,13)
for side in [-1,1]:
 for j in range(5):
  yy=y+side*.18;z=.18+.24*j
  box((side*2.55,yy,z),(.19,.14,.14),'Brass',.35)
g.save('SM_DT_GateLock')
