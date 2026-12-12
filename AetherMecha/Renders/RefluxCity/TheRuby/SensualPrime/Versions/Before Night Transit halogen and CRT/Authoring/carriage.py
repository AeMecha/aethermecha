"""Meter-scale passenger compartment, aligned with the Azure Gate X-axis rail."""
from pathlib import Path
project=Path(__file__).resolve().parents[1]
library=(project.parent/'DreamsTunnel/Authoring/tunnel.py').read_text()
exec(library[:library.index('def arch(')])
out=project/'Source'
g=Batch()
# Formed steel pan, orange sill tracer, insulated acoustic liner, window gaskets.
box((0,0,-.19),(9.2,2.91,.37),'RailSkirt')
box((0,0,0),(9.05,2.75,.055),'TreadSteel')
box((0,0,2.58),(9.16,2.9,.23),'RailRoof')
for x in (-3.95,-2.95,-1.95,-.95,.05,1.05,2.05,3.05,4.05):
    box((x,0,2.446),(.038,2.74,.035),'CabLining')
for side in (-1,1):
    y=side*1.41
    box((0,y,.355),(9.16,.11,.70),'RailEnamel')
    box((0,y,2.355),(9.16,.11,.27),'RailEnamel')
    box((0,side*1.476,.53),(9.10,.015,.018),'Amber')
    for z in (.705,2.195):
        box((0,y,z),(9.16,.15,.075),'RailRoof')
        box((0,y-side*.07,z),(9.14,.022,.022),'TrainNickel')
    for x in (-4.5,-3.0,-1.28,1.28,3.0,4.5):
        box((x,y,1.46),(.10,.115,1.53),'TrainNickel')
        box((x,side*1.48,1.46),(.055,.02,1.53),'RailRoof')
        tube((x,y-side*.09,.67),(x,y-side*.09,.86),.028,'Brass',12)
    for x1,x2 in zip((-4.46,-2.95,-1.23,1.33,3.05),(-3.05,-1.33,1.23,2.95,4.46)):
        x0,x3=x1,x2
        g.face([(x0,y,.74),(x3,y,.74),(x3,y,2.16),(x0,y,2.16)],'Window',[(0,0),(1,0),(1,1),(0,1)])
    # Narrow overhead practicals with a dark interruption between each tube.
    for x in (-3.45,-1.15,1.15,3.45):
        box((x,side*1.09,2.421),(1.86,.14,.056),'Iron')
        box((x,side*1.09,2.386),(1.58,.049,.016),'IceLamp')
    tube((-4.35,side*.85,2.20),(4.35,side*.85,2.20),.019,'TrainNickel',14)
    for x in (-3.7,-1.6,.95,3.55):
        tube((x,side*.85,2.20),(x,side*.85,2.46),.014,'Brass',12)
        cable([(x,side*.86,2.18),(x-.055,side*.86,2.03),(x+.055,side*.86,2.03),(x,side*.86,2.18)],.013,'CabLining',8)
for x in (-4.49,4.49):
    box((x,0,1.23),(.13,2.74,2.42),'RailRoof')
    box((x-math.copysign(.09,x),0,1.2),(.065,.92,2.26),'RailEnamel')
    box((x-math.copysign(.13,x),0,1.54),(.023,.64,.68),'CarGlass')
    for y in (-.49,.49): box((x-math.copysign(.12,x),y,1.12),(.065,.039,2.24),'TrainNickel')
for x in (-2.9,-.48,2.15):
    for side in (-1,1):
        y=side*.86
        # Welded cantilever, curved upholstered seat and back, stitched channels.
        box((x,y,.26),(.31,.47,.42),'RailSkirt')
        box((x+.085,y,.476),(.50,.62,.095),'CabLining')
        for j in range(7):
            yy=y+(j-3)*.082
            tube((x-.125,yy,.525),(x+.292,yy,.525),.054,'Coat',12)
            tube((x-.155,yy,.57),(x-.215,yy,1.01),.053,'Coat',12)
        for yy in (y-.32,y+.32):
            tube((x-.20,yy,.35),(x-.28,yy,1.04),.023,'TrainNickel',14)
        tube((x-.28,y-.32,1.04),(x-.28,y+.32,1.04),.023,'TrainNickel',14)
for x in (-3.14,3.14):
    for y in (-.86,.86):
        tube((x,y-.105,-.615),(x,y+.105,-.615),.325,'Iron',28)
        tube((x,y-math.copysign(.11,y),-.615),(x,y+math.copysign(.13,y),-.615),.232,'RailSkirt',28)
    box((x,0,-.49),(1.45,1.5,.28),'RailOxide')
g.save('SM_NightCar')

