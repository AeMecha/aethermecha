"""Separate the close-up rotary array's moving front from its recoil cradle."""
from pathlib import Path
from math import sin,cos,pi
here=Path(__file__).resolve().parent;base=here.parents[1]/'SpyderTunnel/Authoring/bore.py';env={'__file__':str(base)};exec(base.read_text().split('b=Mesh()')[0],env);env['src']=here.parent/'Source/Relief';Mesh=env['Mesh']
m=Mesh();m.box((0,.40,0),(.359,.70,.31),'Graphite');m.box((0,.31,.045),(.365,.49,.22),'Iron')
for dx in [-.178,.178]:
 for j in range(3):m.box((dx,.22+j*.15,.027),(.021,.077,.119),'Steel')
m.tube([(0,.51,0),(0,.70,0)],.15,'Iron',32);m.save('SM_Line_Cradle')
m=Mesh()
for j in range(6):
 x=.091*cos(j*pi/3);z=.091*sin(j*pi/3)
 m.tube([(x,.53,z),(x,1.7,z)],.037,'Steel',18)
 m.tube([(x,1.69,z),(x,1.708,z)],.028,'Graphite',18)
for y in [.73,1.27,1.49]:
 m.tube([(0,y,0),(0,y+.06,0)],.145,'Iron',28)
m.box((.144,1.485,.012),(.014,.060,.029),'UnitStripe');m.save('SM_Line_Rotor')

