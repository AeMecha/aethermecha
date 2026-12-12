"""Reusable metre-scale sets. Axes follow the lower-line district (+X along the street)."""
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'Source'
lib=(D.parents[2]/'DreamsTunnel/Authoring/tunnel.py').read_text();exec(lib[:lib.index('def arch(')]);out=D
def start():
 global g
 g=Batch()
def finish(n):g.save('SM_'+n)
def upright(x,y,z,h=.9):tube((x,y,z),(x,y,z+h),.045,'TrainNickel',12)
def wallpanel(x,y,z,w,h,mat):
 box((x,y,z),(w,.13,h),'RailRoof');box((x,y-.085,z),(w-.11,.065,h-.11),mat)
def tray(x,y,z,w,d):
 box((x,y,z),(w,d,.07),'TreadSteel')
 for s in (-1,1):
  box((x+s*w*.49,y,z+.05),(.035,d,.10),'TrainNickel');box((x,y+s*d*.49,z+.05),(w,.04,.10),'TrainNickel')
start()
for i in range(8):
 for j in range(5):
  box(((i-3.5),j*1.1-2.5,-.075),(.986,1.089,.15),'Concrete' if (i+j)%5 else 'TreadSteel')
for s1 in (-1,1):
 for i in range(28):box(((i-13.5)*.28,s1*2.61,-.015),(.19,.16,.055),'RailRoof')
for i in range(7):wallpanel((i-3)*1.15,2.94,2.5,1.14,5,'TenementBrick' if i%3 else 'Concrete')
for x in (-3.78,3.78):
 box((x,2.6,2.9),(.32,.45,5.8),'Iron')
 for z in (.18,2.75,5.35):box((x,2.60,z),(.44,.52,.14),'RailBand')
for i in range(3):
 z=3.8+i*.27;tube((-4,2.32,z),(4,2.32,z),.075+i*.027,'RailOxide' if i==1 else 'Iron',18)
 for x in (-3.8,-1.5,1.5,3.8):tube((x,2.32,z),(x+.04,2.32,z),.11+i*.026,'Brass',16)
for x in (-2.62,0,2.62):
 wallpanel(x,2.83,3.15,1.9,.82,'BlockGlass')
 cable([(x-1.56,2,5.2),(x-.58,1.71,4.88),(x+.4,1.66,4.83),(x+1.48,2.2,5.10)],.028,'CabLining')
finish('WardArcade')
start()
for x in (-1.48,1.48):
 for y in (-.43,.43):tube((x,y,0),(x,y,2.58),.041,'RailOxide',12)
box((0,0,.68),(3.0,.92,1.28),'RailEnamel');tray(0,0,1.34,3.25,1.15)
for i in range(13):
 x=(i-6)*.25
 g.face([(x-.125,-.80,2.37),(x+.125,-.80,2.37),(x+.125,.65,2.68),(x-.125,.65,2.68)],'Ochre' if i%3 else 'Coat')
 box((x,-.8,2.29),(.247,.027,.17),'Ochre' if i%3 else 'CabLining')
for x in (-.85,0,.85):
 tube((x,0,1.38),(x,0,1.63),.235,'TrainNickel',24,.27)
 tube((x,0,1.625),(x,0,1.65),.25,'Oxide',24)
 for i in range(10):
  a=i*2.4;tube((x+.14*sin(a),.14*cos(a),1.64),(x+.14*sin(a)+.05,.14*cos(a),1.68),.04,'Ochre',8)
 tube((x,.27,1.62),(x+.13,.43,1.91),.018,'Brass')
for i in range(9):tube((1.3,-.23,1.38+.019*i),(1.3,-.23,1.40+.019*i),.09,'Enamel',18,.12)
finish('Cookshop')
start()
for x in (-1.25,1.25):
 for y in (-.4,.4):box((x,y,.49),(.10,.10,.98),'Iron')
tray(0,0,.99,2.8,1.06)
for i in range(6):
 x=-1+i*.27;box((x,-.26,1.055),(.23,.26,.026),'BlueSteel',.13*i)
 for j in range(6):box((x-.065+j%3*.061,-.28+j//3*.067,1.08),(.045,.054,.028),'CabLining')
for i in range(3):
 x=.64+i*.24;tube((x,-.12,1.11),(x,.35,1.11),.091,'RailOxide',18);tube((x,-.41,1.11),(x,-.12,1.11),.047,'TrainNickel',18)
for x in (-1.3,1.3):upright(x,.46,1,1.10)
box((0,.45,2.07),(2.76,.13,.11),'RailRoof');box((0,.43,2.0),(2.4,.085,.022),'IceLamp')
finish('SalvageCounter')
start()
for x in (-1.0,1.0):
 box((x,0,.18),(.11,.8,.36),'Iron');box((x,0,.60),(.20,.85,.25),'RailSkirt')
for i in range(3):
 x=(i-1)*.64;box((x,0,.43),(.62,.77,.18),'Coat');box((x,.35,.73),(.62,.18,.55),'CabLining')
 for j in range(5):
  tube((x-.24+j*.12,-.34,.526),(x-.24+j*.12,.28,.526),.009,'RailRoof')
finish('ReupholsteredBench')
start()
for x in (-.19,.19):
 for y in (-.14,.14):
  tube((x-.03,y,.094),(x+.03,y,.094),.094,'CabLining',20)
box((0,0,.20),(.36,.34,.18),'Ochre')
for s1 in (-1,1):
 tube((s1*.14,.06,.28),(s1*.18,.07,.47),.032,'TrainNickel')
 tube((s1*.18,.07,.47),(s1*.11,.12,.57),.027,'Iron')
box((0,-.055,.34),(.25,.22,.14),'Enamel')
for x in (-.064,.064):tube((x,-.169,.35),(x,-.182,.35),.032,'NeonJade',14)
finish('TinRunner')
start()
for k in range(6):
 y=(k-2.5)*1.3;box((0,y,-.12),(2.5,1.30,.24),'TreadSteel')
 for side in (-1,1):
  x=side*1.27;upright(x,y,.02,1.0)
  tube((x,y-.65,1.04),(x,y+.65,1.04),.045,'TrainNickel',14)
  tube((x,y-.65,.48),(x,y+.65,.48),.027,'Iron',10)
  tube((x,y-.65,-.84),(x,y+.65,-.20),.049,'RailBand',12)
  box((x,y,-.82),(.14,1.30,.17),'RailOxide')
finish('Footbridge')
start()
for x in (-4.2,4.2):
 box((x,0,3.45),(.29,.39,6.9),'Iron')
 for z in (.24,2.4,5.75):box((x,0,z),(.4,.48,.17),'RailBand')
tube((-4.29,0,6.8),(4.28,0,6.8),.13,'RailOxide',16);box((0,.12,6.48),(8.7,.43,.19),'Iron')
for x in (-2.72,2.72):
 box((x,0,6.28),(.60,.48,.29),'Ochre');cable([(x-.12,0,6.16),(x-.12,0,5.39),(x,0,5.30),(x+.12,0,5.39),(x+.12,0,6.16)],.020,'TrainNickel',10)
finish('DoubleHoist')
start()
for x in (-.18,.18):
 tube((x,-.1,.49),(x,-.01,.64),.026,'RailBand')
box((0,0,.61),(.50,.15,.32),'RailRoof');wallpanel(0,-.06,.62,.43,.24,'Telemetry')
tube((0,0,0),(0,0,.52),.055,'Iron',16);box((0,0,.019),(.45,.4,.038),'TreadSteel')
finish('CalibrationStand')
