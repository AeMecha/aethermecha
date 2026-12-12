"""Riveted signal boxes, glazed block indicators and inhabited galleries on the far cavern walls."""
from pathlib import Path
root=Path(__file__).resolve().parents[1]
code=(root.parent/'DreamsTunnel/Authoring/tunnel.py').read_text()
exec(code[:code.index('def arch(')])
out=root/'Source';rng=random.Random(94125)
g=Batch()
for route in (0,1):
 def p(along,across,z):return (along,56.5+across,-45.2+z) if route==0 else (65+across,along,-72+z)
 for j in range(-40 if route==0 else -19,41 if route==0 else 73):
  d=j*5.15
  box(p(d,-2.41,-.58),(1.4,.17,.38) if not route else (.17,1.4,.38),'Iron')
  box(p(d,-2.53,-.58),(1.19,.1,.17) if not route else (.1,1.19,.17),'BlockGlass')
  if j%5:continue
  a=p(d,2.42,-.45);b=p(d,2.42,2.6);tube(a,b,.115,'Iron',8)
  box(b,(.52,.38,1.15),'Iron')
  for z in (2.3,2.78):
   pos=p(d,2.19,z);tube(p(d,2.29,z),pos,.15,'BlockGlass',12)
g.save('SM_BlockSignals')
g=Batch()
# Drift galleries follow a broken line of ledges beyond the last full-sized blocks.
for x,y,w,a,z in [(-143,-148,68,-.16,-69),(-88,-185,47,-.68,-64),(15,-191,74,.14,-61),(124,-151,81,.51,-72),(-210,135,74,1.33,-74),(211,113,84,1.48,-92),(129,255,58,-.39,-57),(-109,283,82,.44,-49),(-28,299,78,-.23,-58)]:
 c=cos(a);s=sin(a)
 def point(dx,dy,dz):return (x+c*dx-s*dy,y+s*dx+c*dy,z+dz)
 box(point(0,0,-4.4),(w,7,8.8),'Mills',a)
 box(point(0,0,.14),(w+1,8,.45),'Iron',a)
 for j in range(max(1,int(w/4))):
  dx=-w/2+2+j*4
  box(point(dx,2.4,1.35),(3.35,2.1,2.36),'Oxide',a)
  for yy in [1.27,3.52]:box(point(dx,yy,1.75),(2.52,.11,.57),'Amber',a)
  if j%3==0:tube(point(dx,-2.32,-4.8),point(dx+.8,-1.5,-19),.39,'Iron',7)
g.save('SM_PeripheralGalleries')

