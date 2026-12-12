"""Long mercury probes on four carriers. Positions are local centimetres in the moving, scaled pack."""
import math
import numpy as np
from pursuit_stage import pack
from pursuit_route import N,FPS,path,axes,SCRAPE_FRAME
def smooth(x):
    x=np.clip(x,0,1);return x*x*(3-2*x)
def build(export,tube,faces):
    u=np.linspace(0,1,42)[:,None];sides=12
    for i,branches in [(0,[(-1,1.),(1,.68)]),(1,[(1,1.)]),(2,[(-1,1.)]),(6,[(1,.80),(-1,.92)])]:
        poses=[]
        for f in range(0,N+1,2):
            t=f/FPS;(x,y,h),s,lane,scale=pack(i,t)
            phase=math.tau*(f+(i*9)%16)*(1.04+(i%5)*.063)/16
            trunk=np.array([2.4*math.sin(phase),4*math.cos(2*phase-.4),5.2*math.sin(2*phase-.55)])
            sweep=.5+.5*math.sin(1.19*t+.79*i)
            attack=math.exp(-((t-22.18)/.97)**2)+.72*math.exp(-((t-36.41)/1.20)**2)
            tubes=[]
            for j,(sg,size) in enumerate(branches):
                root=np.array([(-26 if sg<0 else 22),10 if sg<0 else 8,102 if sg<0 else 107])+trunk
                # A heavy shoulder root, recurved shaft and fine swept cutting tip.
                p1=root+np.array([sg*(16+7*size),-39*size,78*size])
                p2=root+np.array([sg*(82+12*sweep)*size,(43+12*math.cos(.95*t+i))*size,129*size])
                tip=root+np.array([sg*(66+19*sweep)*size,(98+36*sweep+(62*attack if i==0 else 6*attack))*size,(8+24*sweep)*size])
                p=(1-u)**3*root+3*(1-u)**2*u*p1+3*(1-u)*u*u*p2+u**3*tip
                # The travelling bend lags the shoulder; both position and slope are pinned at the root.
                p[:,0]+=(u[:,0]**1.6)*(12*math.sin(.81*t+i)+8*np.sin(2.25*t-5*u[:,0]+i+.8*j))
                p[:,1]-=(u[:,0]**1.35)*trunk[1]*.81
                p[:,2]+=(u[:,0]**1.6)*(11*np.sin(2.0*t-5*u[:,0]+i)-.77*trunk[2])
                if i==2:
                    # The inside of the left 7.1 cm service pipe lies at -287.9.
                    # Hold a real sliding contact as the root travels along the straight bore.
                    touch=smooth((f-(SCRAPE_FRAME-19))/19)*(1-smooth((f-(SCRAPE_FRAME+9))/15))
                    twx,twy,_=path(s+62,-287.6)
                    fw,rt=axes(h-math.radians(2.8*math.sin(1.2*t+i)))
                    dv=np.array([twx-x,twy-y]);target=np.array([dv@rt/scale,dv@fw/scale,108/scale])
                    p+=touch*(u**2.35)*(target-p[-1])
                r=size*(.24+3.65*(1-u)**.82+.46*np.exp(-((u-.085)/.065)**2))
                r*=1+.075*np.sin(u*55)*np.exp(-6*u)
                tubes.append(tube(p,r,sides))
            poses.append(np.concatenate(tubes))
        export('GC_Pack_Reach%02d'%(i+1),poses,faces(len(u),sides,len(branches)),step=2)

