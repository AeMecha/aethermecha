"""The point keeper wears the municipal helmet with the visor parked above the brow."""
from pathlib import Path
from math import pi,cos,sin
a=Path(__file__).resolve().parent;base=a.parents[1]/'SpyderTunnel/Authoring/bore.py';env={'__file__':str(base)};exec(base.read_text().split('b=Mesh()')[0],env);env['src']=a.parent/'Source/Relief';m=env['Mesh']()
def ring(i,j):
 angle=i*2*pi/64;limit=1.98-.92*max(0,cos(angle))**1.2;v=.03+(limit-.03)*j/16
 return (.125*sin(v)*sin(angle),.143*sin(v)*cos(angle),.143*cos(v))
for i in range(64):
 for j in range(16):m.poly([ring(i,j),ring(i,j+1),ring(i+1,j+1),ring(i+1,j)],'Gunmetal' if j<14 else 'Iron',smooth=True)
m.tube([ring(i,16) for i in range(65)],.006,'Steel',12)
for side in (-1,1):
 m.tube([(side*.108,-.014,-.003),(side*.136,-.014,-.003)],.047,'Graphite',32)
 m.box((side*.129,-.013,.046),(.015,.062,.023),'Iron');m.box((side*.137,-.014,.048),(.004,.028,.006),'WatchRed')
 m.tube([(side*.119,.015,-.013),(side*.10,.04,-.064),(side*.094,.051,-.086)],.004,'Rubber',10)
m.save('SM_Line_OpenHelmet')

