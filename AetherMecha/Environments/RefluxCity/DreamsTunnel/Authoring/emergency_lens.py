"""One reusable caged emergency fixture. The back plate mounts on the positive-X wall."""
from pathlib import Path
from math import sin,cos,pi
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
src=Path(__file__).with_name('tunnel.py').read_text()
exec(src[:src.index('\nrotor()')])
g=Batch()
box((.038,0,0),(.12,.50,.67),'Iron')
box((-.026,0,0),(.06,.41,.58),'Oxide')
# Stacked flutes on an oval red glass lens, protruding from the wall.
for n in range(12):
    z=-.185+n*.031
    rad=.099*(.8+.2*sin(n*pi/11))
    tube((-.082,0,z),(-.082,0,z+.031),rad,'ExitGlass',20,rad*.95)
for side in (-1,1):
    box((-.083,0,side*.205),(.22,.36,.052),'Iron')
    for y in (-.18,.18):
        tube((-.045,y,side*.267),(-.071,y,side*.267),.022,'Brass',6)
for angle in (-72,-26,26,72):
    a=angle*pi/180;x=-.087-.127*cos(a);y=.14*sin(a)
    tube((x,y,-.213),(x,y,.213),.008,'Iron',7)
for z in (-.11,.085):
    cable([(-.088-.13*cos(i*pi/20),.14*sin(i*pi/20),z) for i in range(-10,11)],.006,'Iron',6)
g.save('SM_DT_EmergencyCage')
