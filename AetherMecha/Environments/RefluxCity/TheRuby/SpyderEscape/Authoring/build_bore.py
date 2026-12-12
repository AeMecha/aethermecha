"""Extend the flooded approach into an open pump gallery using the existing masonry kit."""
from pathlib import Path
base=Path(__file__).resolve().parents[2]/'SpyderTunnel/Authoring/bore.py'
source=base.read_text().split('water=Mesh()')[0]
source='\n'.join(line for line in source.splitlines() if not line.startswith(('b.box((0,24.6','for x in [i*.18')))
exec(compile(source.replace("b.save('SM_RubySump')","b.save('SM_Runner_Bore')"),str(base),'exec'))
g=Mesh()
g.box((0,39,-.25),(12,17,.49),'Paving')
for x in (-6,6):
    g.box((x,39,3),(.45,17,6.4),'Concrete')
    for y in (31.5,34,37.2,40.4,43.6,47):
        g.box((x*.92,y,3),(.43,.33,6),'Iron')
    g.tube([(x*.87,31,2.25),(x*.87,47.4,2.25)],.25,'Oxide',28)
    for z in (.47,.92):g.tube([(x*.76,32,z),(x*.76,47,z)],.04,'Iron',10)
for y in (33.4,37.2,40.4,43.6,47):g.box((0,y,5.71),(12,.29,.42),'Iron')
g.box((0,47,2.91),(12,.4,6.4),'Coal');g.box((0,39,6.25),(12,17,.45),'Coal')
for x in (-4.19,4.19):g.box((x,32.05,2.4),(3.55,.55,4.8),'Concrete')
g.box((0,32.55,4.69),(12,.7,2.36),'Concrete')
# Grated cable trench, drip rails and service risers give the final room a scale.
for x in (-3.4,3.4):
    g.box((x,39,.022),(.43,15,.044),'Iron')
    for j in range(112):g.box((x,31.58+j*.133,.049),(.41,.046,.015),'Coal')
    for y in (34,38,42,46):
        g.tube([(x*1.55,y,2.2),(x*1.55,y,4.8),(x*1.55,y+.8,5.15)],.08,'Oxide',14)
        g.box((x*1.53,y,1.3),(.36,.53,.72),'Iron')
g.save('SM_Runner_Gallery')
