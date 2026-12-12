"""Asymmetric dermis, a wounded knee, and the two separate optical treatments."""
import numpy as np
from relief_revenant_pose import HEAD

def skin_and_optics(emit,tube,wire,lens):
    def wrap(rows,region,seed,holes):
        rng=np.random.default_rng(seed)
        n=45;m=33
        grid=[]
        for i,h in enumerate(np.linspace(0.,1.,n)):
            section=[]
            for j,t in enumerate(np.linspace(0.,1.,m)):
                hem=.07*np.cos(10.3*t+seed)+.06*np.sin(19.1*t+seed)
                index=np.clip(h+h**3*hem,0,1)*(len(rows)-1)
                k=min(int(index),len(rows)-2);u=index-k
                X,Y,rx,ry,left,right,z=np.array(rows[k])*(1-u)+np.array(rows[k+1])*u
                theta=np.radians(left+(right-left)*t)
                fold=.28*np.sin(19*t+3*h+seed)*h+.13*np.cos(h*15+6*t)
                x=X+(rx+fold)*np.sin(theta);y=Y+(ry+fold)*np.cos(theta)
                if region=='trunk':
                    # Intact pectoral contour with an inframammary fold and a flat sternum.
                    projection=3.95*np.exp(-((x+7.15)/5.6)**2-((z-123.)/5.05)**2)
                    fold_under=.94*np.exp(-((x+7.6)/5.7)**2-((z-116.85)/1.35)**2)
                    y+=max(0.,np.cos(theta))*(projection-fold_under)
                section.append([x,y,z+.4*np.cos(10*t+seed)])
            grid.append(section)
        pts=np.array(grid);ff=[]
        for i in range(n-1):
            for j in range(m-1):
                y=(i+.5)/(n-1);x=(j+.5)/(m-1)
                if any(((y-a)/b)**2+((x-c)/d)**2<1 for a,b,c,d in holes):continue
                k=i*m+j;ff.extend(((k,k+m,k+1),(k+1,k+m,k+m+1)))
        emit('Dermis',pts.reshape(-1,3),ff,region)
        for j in (0,m-1):
            p=pts[:,j];tube(p,np.linspace(.28,.10,n),'Seam',region,7)
        for i in (2,8,14,23):
            v=pts[i,-1];V=pts[i+1,-2]
            wire([v+[-.58,0,.19],v+[0,.23,.45],V+[.36,.16,.31]],.12,'Bionics',region)
        return pts
    # One continuous chest wall from the sternum around the surviving shoulder.
    # The opposite hem leaves the synthetic ribs in clear silhouette.
    trunk = wrap([(0,0,11,8,-109,-6,137),(0,.5,15.9,10.5,-124,0,132),
          (0,.65,15.6,12.9,-134,3,127),(0,1,14.75,12.85,-140,-1,122),
          (0,.85,14.55,13.4,-140,-2,117),(0,.7,13.4,12.3,-126,-5,112),
          (0,.4,12.55,10.8,-113,-12,105),(0,.7,10.55,9.4,-103,-31,99)],
         'trunk',71,[(.85,.10,.86,.19),(.72,.065,.24,.08),(.95,.09,.29,.16)])
    from relief_revenant_fittings import half_cuirass
    half_cuirass(trunk,emit,tube,lens)
    wrap([(-15.4,0,3.9,3.9,-139,88,134),(-17,0,4.4,4.4,-144,97,130),
          (-18.5,0,4.1,4.0,-143,96,123),(-20,0,3.3,3.1,-125,69,115),(-21.2,0,2.7,2.2,-104,15,109)],'arm-1',18,[(.82,.12,.73,.22)])
    wrap([(-8.9,1,5.9,5.4,-130,102,84),(-9.5,1,6.6,6.4,-145,97,78),
          (-9.4,.8,5.95,5.9,-133,94,69),(-9.5,.8,5.05,5.1,-120,79,61),
          (-9.2,.6,3.0,3.85,-110,50,51)],'thigh-1',41,[(.77,.19,.9,.14),(.49,.05,.39,.08)])
    wrap([(0,0,10.2,7.9,-107,-7,101),(0,0,12.8,8.7,-125,4,95),
          (0,0,14.,9.6,-129,16,88),(0,0,12.,8,-109,10,81)],'pelvis',17,[(.91,.13,.85,.18)])
    for j in range(4):
        a=np.array([-10.4+j*.73,1.5+.62*j,45.]);b=np.array([-10.1+j*.67,.4+.67*j,36.3])
        p=np.linspace(a,b,27);t=np.linspace(0,1,27);p[:,0]+=(.7*j-1)*np.sin(np.pi*t);p[:,1]-=1.7*np.sin(np.pi*t)
        tube(p,(.19+.16*(j==2))*(1.-.3*np.sin(np.pi*t)),'Seam' if j!=1 else 'Wire','flex|thigh-1|shin-1|'+str(21+j),8)
    for x,z in [(4.5,131),(8.9,125),(7.4,116),(10.7,111)]:
        y=10.35 if x<8 else 8.25
        wire([[x-2,y,z-.5],[x-1,y+.55,z+.43],[x+1.2,y+.57,z+.12],[x+2.4,y-.20,z-1.03]],.49,'Bionics','trunk',15,9)
        lens([x-1.9,y+.24,z-.22],[.42,.31,.49],'Copper','trunk',10,6)
    # Optional machined lens fits over the surviving eye of the bald variant.
    c=HEAD+[-3.17,9.23,6.59];theta=np.linspace(0,2*np.pi,53)
    for r,y,width,layer in [(1.64,.19,.30,'LensMount'),(1.14,.67,.18,'LensMount'),(.84,.84,.12,'Scarlet')]:
        p=c+np.c_[r*np.cos(theta),0*theta+y,r*np.sin(theta)]
        tube(p,np.full(len(p),width),layer,'head',9)
    lens(c+[0,.64,0],[1.29,.37,1.27],'LensMount','head')
    lens(c+[0,1.03,0],[.53,.25,.54],'Scarlet','head')
    from relief_revenant_fittings import fittings
    fittings(emit,tube,wire,lens)
