from pathlib import Path
import sys,math,bisect
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'BeachNight/Authoring'))
from coast import shore,height
ys=sorted(set([-200000,-52000,-21000,-9000,26500,36000,52000,81000,140000,200000]+list(range(-7600,7001,44))+list(range(-1400,2200,20))+list(range(-48,106,3))+list(range(7200,20001,200))))
ds=sorted(set([-240000,-130000,-80000,-52000,-36500,-25000,-18000,-12000,-8700,-5900,-4200,-3200,2600,3000,3700,4900,6000,8500,13000,31000,70000]+list(range(-2400,2201,35))+list(range(-1100,455,13))+list(range(298,477,3))))

def terrain_surface(x,y):
    y=-y;j=max(0,min(len(ys)-2,bisect.bisect_right(ys,y)-1));fy=(y-ys[j])/(ys[j+1]-ys[j])
    s0,s1=shore(ys[j]),shore(ys[j+1]);d=x-s0*(1-fy)-s1*fy
    i=max(0,min(len(ds)-2,bisect.bisect_right(ds,d)-1));fx=(d-ds[i])/(ds[i+1]-ds[i])
    h00=height(s0+ds[i],ys[j]);h10=height(s0+ds[i+1],ys[j])
    h01=height(s1+ds[i],ys[j+1]);h11=height(s1+ds[i+1],ys[j+1])
    return (1-max(fx,fy))*h00+max(0,fx-fy)*h10+max(0,fy-fx)*h01+min(fx,fy)*h11
