"""An out-of-service tram closes the concourse sightline; leaking mains seed isolated drips."""
from pathlib import Path
src=Path(__file__).with_name('tunnel.py').read_text()
exec(src[:src.index('\nrotor()')])
g=Batch()
# Offset the tram in a separate loading throat beyond the concourse.
cy=-26.15;cx=-.52
box((0,cy-1.9,3.35),(11.15,.55,6.8),'Concrete')
box((cx,cy-.78,2.05),(3.63,2.82,2.84),'Enamel')
box((cx,cy+.19,.75),(3.72,1.19,.48),'Oxide')
box((cx,cy-.39,3.74),(3.70,2.39,.29),'Iron')
for side in [-1,1]:
 x=cx+side*.91
 box((x,cy+.66,2.69),(1.68,.16,1.17),'Brass')
 box((x,cy+.76,2.69),(1.56,.07,1.06),'Cable')
 for z in [2.19,3.12]:tube((x-.78,cy+.82,z),(x+.78,cy+.82,z),.026,'Iron',8)
 tube((x-.11,cy+.83,2.22),(x+.44,cy+.83,2.68),.019,'Iron',6)
 tube((x+.08,cy+.84,2.53),(x+.55,cy+.84,2.80),.027,'Cable',6)
 for i in range(3):
  xx=cx+side*(1.48-i*.083)
  tube((xx,cy+.65,1.60),(xx,cy+.79,1.60),.095,'Brass',12)
  tube((xx,cy+.80,1.60),(xx,cy+.82,1.60),.061,'Honey',12)
 for j in range(6):box((cx+side*.92,cy+.69,1.15+j*.073),(1.48,.11,.031),'Iron')
 for z in [.98,1.95,3.38]:tube((cx+side*1.80,cy+.6,z),(cx+side*1.80,cy+.75,z),.053,'Brass',6)
 for dy in [-1,0]:
  tube((cx+side*1.35,cy+dy,.47),(cx+side*1.65,cy+dy,.47),.47,'Iron',24)
 for xrail in [cx+side*1.42]:box((xrail,cy+.8,.018),(.085,4.12,.055),'Iron')
plate((cx,cy+.67,3.51),(-1,0,0),2.13,.36,2)
box((cx,cy+.86,.64),(1.15,.68,.32),'Iron')
for n in range(6):
 x=cx-1.6+n*.62
 tube((x,cy+.75,.8),(x+.19,cy+.75,.99),.056,'Brass',6)
for xx in [-4.15,3.84]:
 box((xx,cy+1.46,.35),(1.9,3.6,.70),'Concrete')
 for j in range(6):box((xx,cy+2.68-j*.40,.71),(1.7,.12,.026),'Brass')
g.save('SM_DT_Tram')
g=Batch();rng.seed(621)
for p,y,z in [(-3.55,14.4,3.61),(3.33,27.6,3.68),(-3.51,42.2,3.98),(-2.82,54.4,3.29),(2.14,61.3,4.55),(-2.90,71.9,4.2),(3.09,81.9,3.95),(-2.71,87.7,4.42)]:
 for i in range(12):
  x=p+rng.uniform(-.085,.085);yy=y+rng.uniform(-.09,.09); phase=rng.random();width=rng.uniform(.007,.015);height=rng.uniform(.06,.13)
  for axis in range(2):
   a=(width if axis==0 else 0,width if axis==1 else 0)
   uv=[(phase,z)]*3
   g.face([(x-a[0],yy-a[1],z),(x+a[0],yy+a[1],z),(x,yy,z-height)],'Drip',uv)
g.save('SM_DT_Seepage')
