"""Thin surviving dermis and pendant wiring, sewn to the rib cage and articulated appendages."""
import numpy as np
from math import pi

def drapes(emit,tube,wire,lens):
    # Coordinates follow the skeleton in cm. Each sheet has an uneven free hem,
    # folds that deepen below the sewn edge, and a few holes breaking its silhouette.
    def sheet(name,joint,rails,wear,edge,holes,seed):
        rng=np.random.default_rng(seed);rows,cols=24,17
        t=np.linspace(0,1,rows);u=np.linspace(0,1,cols)
        v=[];tri=[]
        rail=np.array(rails,float)
        for r in t:
            for w in u:
                hanging=(.85+.12*np.cos(pi*3*w+seed)+.075*np.sin(8*pi*w+.41*seed))
                h=np.clip(r*(1+(hanging-1)*r*r),0,1)
                mix=h*(len(rail)-1);j=min(len(rail)-2,int(mix));q=mix-j
                left,right=rail[j]*(1-q)+rail[j+1]*q
                # Turn a corner slightly around the bone, curl the free edge towards the cavity.
                p=(1-w)*left+w*right
                p[1]+=(.23+wear*h**1.4)*np.sin(4.8*pi*w+2.35*h+seed*.2)*(.43+.57*np.sin(pi*w))
                p[0]+=.37*np.sin(h*6+w*5+seed)*h*h
                p[1]-=edge*abs(w-.5)**1.65*h
                v.append(p)
        for j in range(rows-1):
            for k in range(cols-1):
                a=j*cols+k;h=(j+.5)/(rows-1);x=(k+.5)/(cols-1)
                if any(((h-y)/ry)**2+((x-c)/rx)**2<1. for y,c,ry,rx in holes):continue
                tri.extend(((a,a+cols,a+1),(a+1,a+cols,a+cols+1)))
        v=np.array(v);emit('Tissue',v,tri,name)
        # Wet doubled edge on the long surviving folds; the back is a two-sided PBR surface.
        for col in (0,cols-1):
            p=v[col::cols]
            tube(p,np.linspace(.092,.033,rows),'Seam',name,6)
        # Small anchor studs provide a fixed reference as the free ends swing.
        for k in (1,cols//2,cols-2):
            p=v[k]+[0,.10,.01];lens(p,[.24,.21,.30],'Copper',joint,8,5)
    sheet('skin:chest','trunk',[
        [[-12.4,3.,133.0],[-6.2,6.9,134.2]],
        [[-13.28,5.85,127.7],[-4.5,10.25,128.5]],
        [[-13.7,5.75,120.25],[-5.9,11.,122.5]],
        [[-12.25,4.75,116.4],[-7.,10.9,117.8]],
        [[-12.1,4.6,106.9],[-8.95,9.8,111.9]]],.64,1.13,
        [(.54,.64,.070,.105),(.80,.09,.115,.13),(.87,.80,.078,.12),(.68,.32,.034,.06)],6)
    sheet('skin:flank','trunk',[
        [[-12.,3.1,117.7],[-10.0,8.2,117.3]],
        [[-11.8,3.4,111.1],[-9.6,8.1,112.8]],
        [[-11.25,3.3,101.8],[-9.55,7.25,105.2]]],.48,1.6,[(.61,.38,.074,.17),(.86,.89,.18,.25)],15)
    sheet('skin:hip','pelvis',[
        [[-11.,2.2,93.2],[-4.2,5.85,93.3]],
        [[-12.85,2.30,87.4],[-4.6,6.7,88.7]],
        [[-12.7,2.8,80.9],[-6.6,7.2,81.3]],
        [[-12.0,2.9,73.3],[-9.2,6.1,78.2]]],.41,1.18,[(.66,.79,.07,.12),(.91,.66,.085,.2)],32)
    sheet('skin:thigh','thigh-1',[
        [[-11.2,2.2,78.6],[-7.7,5.0,78.3]],
        [[-11.2,2.4,72.3],[-7.4,4.5,72.9]],
        [[-11.9,2.7,66.5],[-7.7,4.3,68.2]],
        [[-12.05,2.5,57.5],[-9.8,3.6,61.6]]],.30,1.0,[(.48,.77,.096,.22),(.84,.19,.107,.18)],91)
    sheet('skin:shoulder','arm-1',[
        [[-16.8,1.9,133.5],[-14.7,2.9,133.8]],
        [[-17.8,2.2,130.5],[-15.5,3.1,130.9]],
        [[-20.,1.95,120.4],[-18.5,2.7,124.4]]],.32,1.0,[(.65,.70,.077,.13)],13)
    # Every cable has two sockets; the moving span is blended between their transforms.
    def suspend(a,j1,b,j2,sag,bow,radius,seed):
        a=np.array(a,float);b=np.array(b,float);t=np.linspace(0,1,33)
        arc=np.sin(pi*t);p=a+(b-a)*t[:,None]
        p[:,2]-=sag*arc**.91;p[:,0]+=bow[0]*arc+.27*arc*np.sin(2*pi*t+seed)
        p[:,1]+=bow[1]*arc
        p[:,0]+=.55*bow[0]*arc**1.5
        name='flex|'+j1+'|'+j2+'|'+str(seed)
        tube(p,np.full(len(t),radius), 'Wire' if seed%4 else 'Steel',name,8)
        for c,other,joint in ((a,p[1],j1),(b,p[-2],j2)):
            d=other-c;d=d/np.linalg.norm(d)
            tube([c-d*.17,c,c+d*.74,c+d*.94],[radius*1.2,radius*1.8,radius*1.72,radius*1.07],'Copper' if seed%3==0 else 'Steel',joint,10)
    # Outer chains descend in distinct arcs from the rail of the rib cage to the hip.
    for spec in [
        ((9.7,4.9,121.),'trunk',(12.,2.6,93.4),'pelvis',19.,(5.7,-1.8),.43,2),
        ((8.8,3.6,121.7),'trunk',(10.7,4.1,91.5),'pelvis',21.,(5.3,1.8),.26,3),
        ((12.,-.7,114.8),'trunk',(11.3,-2.4,94.6),'pelvis',16.,(5.65,-2.8),.29,4),
        ((-12.,-1.6,122.3),'trunk',(-11.,2.,94.),'pelvis',22.,(-5.9,1.8),.32,5),
        ((-11.8,-2.8,121.),'trunk',(-10.1,.8,94.5),'pelvis',20.,(-6.2,1.7),.19,6),
        ((-3.65,-1.8,140.6),'trunk',(-15.1,-1.4,132.9),'arm-1',8.8,(-3.,-3.8),.32,8),
        ((4.25,-1.2,141.3),'trunk',(16.2,-1.,132.6),'arm1',9.7,(2.7,-3.2),.35,9),
        ((4.55,-2.8,138.6),'trunk',(16.5,-2.,132.1),'arm1',11.4,(3.,-3.3),.20,10),
        ((20.6,.4,112.5),'arm1',(24.3,1.8,89.2),'fore1',10.6,(4.75,-2.5),.31,11),
        ((-20.,.3,109.),'arm-1',(-23.45,.4,90.8),'fore-1',11.5,(-4.2,-1.7),.27,12),
        ((12.,.2,89.4),'pelvis',(10.2,1.1,62.4),'thigh1',15.1,(4.5,2.),.34,13),
        ((11.7,-.3,88.),'pelvis',(11.,.1,64.4),'thigh1',16.,(4.85,.6),.19,14),
        ((10.35,-.4,44.4),'thigh1',(10.1,-.6,22.5),'shin1',10.9,(3.95,-3.65),.28,17)
    ]:suspend(*spec)

