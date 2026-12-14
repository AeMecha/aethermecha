"""A shift kitchen fitted into a single old arch. One shade left up.
Metres, mounted on the surviving steel transom of the return wall.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from forge import *
# Base, canopy and returns between the edges of the intrados
for z,w in [(-.094,5.82),(2.361,5.72)]:
    block((0,1,z),(w,2.62,.143),'Frame')
    block((0,-.31,z),(w,.14,.064),'Steel')
for x in [-2.75,-1.64,-.53,.58,1.69,2.8]:
    block((x,.032,1.14),(.081,.214,2.31),'Frame')
    block((x,-.079,1.14),(.026,.033,2.31),'Steel')
    block((x,.97,-.199),(.099,2.48,.125),'Steel')
    beam((x,1.61,-.91),(x,-.021,-.206),.085,.095,'Frame')
for x in [-2.756,2.81]:block((x,1.193,1.125),(.098,2.26,2.32),'Frame')
for i in range(5):
    x=-2.195+1.11*i
    for z in [.649,1.959]:block((x,.02,z),(1.047,.116,.062),'Frame')
    block((x,.021,.311),(1.069,.12,.62),'Steel')
    block((x,2.2,1.132),(1.121,.088,2.342),['Gasket','Sleep','Reading','Sleep','Gasket'][i])
    for k in range([18,7,3,5,19][i]):
        block((x,.102,2.255-k*.084),(1.052,.09,.065),'Gasket' if i==4 else 'Frame')
    for u in [-.31,.32]:cylinder((x+u,.11,2.305),(x+u,.11,2.21-[17,6,2,4,18][i]*.084),.006,'Gasket')
for z in [.73,.985]:cylinder((-2.867,-.303,z),(2.855,-.303,z),.022,'Steel')
for x in [-2.726,-.535,1.699,2.8]:cylinder((x,-.303,-.085),(x,-.303,1.005),.027,'Steel')
# Counter, flask and a few cups. A pendant over the well-used end.
block((.12,1.74,.44),(3.71,.63,.86),'Frame')
block((.12,1.74,.902),(3.8,.69,.067),'Porcelain')
for x,y,h,r,m in [(-.63,1.525,.142,.062,'Lacquer'),(.093,1.601,.343,.069,'Steel'),(.41,1.53,.116,.055,'Porcelain'),(.8,1.78,.39,.091,'Gasket')]:
    cylinder((x,y,.93),(x,y,.93+h),r,m)
    cylinder((x,y,.93+h),(x,y,.952+h),r*.775,'Black')
for x in [-.193,1.212]:
    z=1.692 if x<0 else 1.782
    cylinder((x,1,z),(x,1,2.307),.014,'Black')
    cylinder((x,1,z-.058),(x,1,z+.057),.141,'Ember' if x<0 else 'Porcelain')
    cylinder((x,1,z+.051),(x,1,z+.086),.234,'Gasket')
for j in range(2):
    x=.58-1.177*j
    for k in [-1,1]:
        cylinder((x+k*.212,.67,0),(x+k*.212,.67,1.153),.025,'Frame')
    block((x,.666,1.072),(.45,.064,.143),'Frame')
    block((x,.78,.581),(.46,.364,.066),'Wool')
# A trailing plant cuts the light at the end of the sill
cylinder((-1.39,.46,.708),(-1.39,.46,.91),.104,'Black')
for i in range(12):
    t=i*2.4
    x=-1.39+.115*cos(t)
    z=.978+.025*i
    beam((-1.39,.46,.86),(x,.46,z),.013,.014,'Black')
    beam((x,.46,z),(x+.147*cos(t),.46+.17*sin(t),z+.116*cos(i)),.084,.036,'Bottle')
emit('Shift',.004)
save('Transom')
