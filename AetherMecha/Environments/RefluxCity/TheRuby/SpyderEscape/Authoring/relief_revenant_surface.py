"""Hardware follows individual bones. The loose wires and locks break the silhouette."""
from math import pi
import numpy as np
from relief_revenant_pose import HEAD,anchors

def build(emit,tube):
    rng=np.random.default_rng(682)
    def path(points,n=17):
        p=np.array(points,float);sp=np.vstack([p[0],p,p[-1]])
        x=np.linspace(0,len(p)-1,n);i=x.astype(int).clip(0,len(p)-2);t=(x-i)[:,None]
        a,b,c,d=(sp[i+k] for k in range(4))
        return b+.5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*b-3*c+d-a)))
    def wire(pts,w,layer,bone,n=17,sides=8):
        p=path(pts,n);tube(p,np.full(n,w),layer,bone,sides)
    def lens(c,r,layer,bone,arcs=16,rings=10):
        c=np.array(c);v=[];ff=[];rx,ry,rz=r
        for j in range(rings+1):
            t=.004+(pi-.008)*j/rings
            for i in range(arcs):
                a=2*pi*i/arcs;v.append(c+[rx*np.cos(a)*np.sin(t),ry*np.sin(a)*np.sin(t),rz*np.cos(t)])
        for j in range(rings):
            for i in range(arcs):
                a=j*arcs+i;b=j*arcs+(i+1)%arcs;ff.append((a,a+arcs,b+arcs,b))
        emit(layer,v,ff,bone)
    def shell(p0,p1,w,depth,bone,sweep,face):
        axis=p1-p0;axis=axis/np.linalg.norm(axis);side=np.cross([0.,1.,0.],axis);side/=np.linalg.norm(side);front=np.cross(axis,side)
        v=[];ff=[];grid=np.linspace(-sweep*pi,sweep*pi,13)+face
        for t,k in ((0.,.58),(.035,.77),(.13,.99),(.64,1.),(.89,.78),(.98,.62),(1.,.54)):
            for a in grid:v.append((1-t)*p0+t*p1+side*(w*k*np.sin(a))+front*(depth*k*np.cos(a)))
        for j in range(6):
            for i in range(12):
                a=j*13+i;ff.append((a,a+1,a+14,a+13))
        emit('Plate',v,ff,bone)
        for j in (0,12):wire([v[k*13+j] for k in range(7)],.17,'Steel',bone)
    lens(HEAD+[.2,6.42,-1.57],[3.15,1.82,2.63],'Gum','head')
    for s in (-1,1):
        def hp(x,y,z):return HEAD+[s*x,y,z]
        # Loose vermilion folds curl back into the cheek on the living side.
        # The exposed side ends earlier so the teeth break the silhouette.
        for upper in (True,False):
            verts=[];faces=[]
            for j,t in enumerate(np.linspace(0.,1.,29)):
                x=(4.15 if s<0 else 2.85)*t
                depth=9.21-2.65*t*t
                crest=(.45+.33*np.exp(-((t-.28)/.19)**2)+.50*t*t if upper else -2.66+.96*t*t)
                width=(.99 if upper else .87)*(1.-.87*t**1.6)*(1 if s<0 else .72)
                for k,v in enumerate(np.linspace(0.,1.,9)):
                    dip=.10*np.sin(18*t+v)*t
                    z=crest+(1 if upper else -1)*width*(v-.25)+dip
                    y=depth+.53*np.sin(np.pi*v)*(1.-.59*t)-.72*v*v
                    verts.append(hp(x,y,z))
                    if j and k:
                        i=j*9+k;face=(i-10,i-9,i,i-1)
                        faces.append(face if (s<0)==upper else face[::-1])
            emit('Gum',verts,faces,'head' if upper else 'jaw')
        for j in (1,3):
            t=j/4;start=hp(.38+2.99*t,9.42-2.24*t*t,-.69+.70*t)
            end=start+np.array([s*(.18+.82*t),.7+.55*t,-(2.8+.85*np.sin(j*1.88+s)+1.45*t)])*.46
            v=path([start,start+[s*.13,.41,-.78],.38*start+.62*end+[0,.3,0],end],16)
            tube(v,(.12+.05*t)*(1.-.95*np.linspace(0,1,16)**1.7),'Steel','head',8)
        for j in range(4 if s>0 else 2):
            y=2.4+.85*j
            wire([hp(6.4,y,10.8-j*.62),hp(6.67,y+1.6,7.1),hp(5.68,y+2.3,4),hp(4.18,y+2.7,1.8),hp(3.6,y+2.8,.2)],.13+.045*(j%2),'Wire','head')
        lens(hp(5.8,3.2,3.1),[.81,.73,.87],'Steel','head')
        lens(hp(6.41,3.6,3.2),[.31,.47,.42],'Copper','head')
        wire([hp(5.95,3.,2.17),hp(6.15,4.7,.52),hp(4.9,6.85,-2.2),hp(3.55,7.75,-3.95)],.27,'Steel','jaw')
        for j in range(6):
            wire([[s*(4.1+.49*j),1.45+j*.55,145.2],[s*(3.2+.61*j),2.9+j*.41,140.8],
                  [s*(3.5+.70*j),4.2+j*.55,135.3],[s*(2.35+1.14*j),4.9+.57*j,131.8]],.21+.17*(j%2),('Wire','Steel','Wire')[j%3],'trunk',20)
        for k in range(6):
            z=131.3-3.16*k;w=8.25+3.9*np.sin((k+1)*.39)
            pts=[[s*1.2,7.9+k/6,z-.70],[s*w*.52,9.7,z-1.4],[s*w,6.1,z+.66],[s*(w+.75),1.8,z+2.86],[s*(w-.77),-3.05,z+4.15]]
            if s>0 or k in (0,1,5):
                wire(pts,.45+.22*np.sin(k*.51),'Steel','trunk',24,10)
                wire([np.array(p)+[s*.14,-.27,-.65] for p in pts],.22,'Wire','trunk',24)
                lens(pts[0],[.52,.43,.53],'Copper','trunk')
        wire([[s*2,1.4,90],[s*9,3.5,91],[s*12.5,1.1,94],[s*12,-2.9,96]],.82,'Steel','pelvis')
        for j in range(4):
            wire([[s*(5.5+j*1.85),-4,125-j*.5],[s*(4+j*1.95),-6,115],[s*(2+j*2),-5.8,103],[s*(3+j*1.7),-3.6,88.5]],.25+j*.065,'Wire','trunk',28)
        hip,knee,ankle,shoulder,elbow,wrist=anchors(s);side=str(s)
        # A single-sided carbon and steel brace is bonded to the right femur and tibia.
        # Each rod ends at its own hinge. The opposite leg keeps its exposed bones.
        for name,a,b,w,dep in [('arm',shoulder,elbow,2.35,1.8),('fore',elbow,wrist,1.90,1.45),('thigh',hip,knee,3.45,2.8),('shin',knee,ankle,2.7,2.15)]:
            bone=name+side
            if s>0 and name in ('thigh','shin'):
                d=b-a
                for k in range(2):
                    offset=np.array([1.6+.78*k,-.83+1.7*k,0.])
                    A=a+.095*d+offset;B=a+.91*d+offset*.61
                    wire([A,.40*A+.60*B+[.34,0,0],B],.59 if k==0 else .34,'Steel' if k==0 else 'Wire',bone,22,10)
                    # Sleeves at each bone interface expose the polished sliding length.
                    tube([A,A+.035*d,A+.23*d],[.91,.89,.70],'Plate',bone,12)
                    tube([B-.085*d,B-.012*d,B],[.76,.84,.71],'Plate',bone,12)
                shell(a+.11*d,a+.31*d,w,dep,bone,.26,1.02)
                shell(a+.65*d,a+.78*d,w*.81,dep*.77,bone,.24,1.07)
                for frac in (.18,.70):
                    lens(a+frac*d+[2.6,.64,0],[.44,.36,.49],'Copper',bone,10,6)
            elif name=='fore':
                wire([a+.09*(b-a)+[s*.87,-1.,0],(a+b)*.5+[s*1.45,-1.1,0],b+[s*.50,-.55,0]],.37,'Wire',bone)
                if s>0:shell(a+.23*(b-a),a+.49*(b-a),w,dep,bone,.22,.95)
        if s>0:
            # The exposed femur is the centre of one manufactured leg. A single
            # offset post forms an open triangle with the shin, leaving daylight between.
            for start,end,rigid,direction in ((hip,knee,'thigh1',1.),(knee,ankle,'shin1',-1.)):
                dz=end-start
                upper=start+.09*dz+[1.1,1.05,0];lower=start+.91*dz+[1.46,.68,0]
                crown=upper+[3.5,2.3,0];shoe=lower+[2.15,1.8,0]
                wire([upper,crown,shoe,lower],.55,'Bionics',rigid,27,10)
                vector=shoe-crown
                for t1,t2,r1,r2 in ((.04,.43,1.01,.89),(.43,.78,.55,.55),(.78,.93,.76,.81)):
                    P=crown+t1*vector;Q=crown+t2*vector
                    tube([P,P+.08*(Q-P),Q-.08*(Q-P),Q],[r1*.92,r1,r2,r2*.92],'Bionics',rigid,14)
                for t in (.07,.39,.83):
                    pos=crown+t*vector;unit=vector/np.linalg.norm(vector)
                    tube([pos-.34*unit,pos-.23*unit,pos+.23*unit,pos+.34*unit],[1.04,1.16,1.16,1.04],'Copper',rigid,12)
                wire([start+.15*dz+[2.,.66,0],start+.24*dz+[5.2,3.1,0],start+.37*dz+[3.8,2.55,0]],.41,'Bionics',rigid)
            ring=np.linspace(0,2*pi,39)
            centre=knee+[2.55,1.85,.22]
            p1=centre+np.c_[np.full(len(ring),.3),2.38*np.cos(ring),2.58*np.sin(ring)]
            tube(p1,np.full(len(p1),.39),'Bionics','shin1',9)
            lens(centre+[.38,0.,0],[.45,.82,.82],'Copper','shin1')
        lens(elbow+[s*.83,-.1,.1],[.83,1.08,1.13],'Steel','fore'+side)
        if s>0:
            lens(knee+[1.85,-.18,0],[1.16,2.18,2.05],'Plate','shin'+side)
            lens(knee+[2.72,-.13,.02],[.51,1.05,1.06],'Steel','shin'+side)
            lens(ankle+[1.7,.1,0],[.98,1.30,1.35],'Steel','foot'+side)
        bone='hand'+side;lens(wrist+[s*.3,.26,-3.1],[2.16,.98,3.6],'Plate',bone,14,9)
        for j in range(5):
            x=(j-1.7)*1.08;splay=.34*(j-1.7);L=[5.65,6.36,6.8,6.1,4.4][j]
            p=wrist+[s*x,1.05 if j==4 else .30,-4.2 if j==4 else -5.8]
            b=p+[s*splay,.22,-L*.43];c=p+[s*splay*1.4,1.15,-L*.82];e=p+[s*splay*1.25,1.62,-L]
            for k,(start,end) in enumerate(((p,b),(b,c),(c,e))):
                tube(np.vstack((start,(start+end)*.5,end)),[.61-.12*k,.60-.12*k,.47-.16*k],'Steel',bone,8)
                lens(start,[.57,.51,.50],'Wire',bone,8,5)
            tip=path([e,e+[0,.30,-.77],e+[-s*.16,.81,-1.37]],7);tube(tip,np.linspace(.29,.018,7),'Steel',bone,7)
        bone='foot'+side
        for j,(y,w,h) in enumerate(((-2.7,3.14,2.71),(2.,3.7,3.58),(7.2,3.8,2.82),(12.7,3.49,1.7))):
            lens([ankle[0],y,.64+h],[w,4.25,h],'Plate' if j!=2 else 'Steel',bone,14,8)
        for j in range(4):lens([ankle[0]+s*(j-1.5)*1.53,15.35+(1-j)*.24,1.5],[.91,2.2,1.0],'Wire',bone,10,6)
    # Broken belt follows the iliac crest, its separate overlapping scales expose the spine.
    for j in range(15):
        angle=j*2*pi/15;rad=np.array([np.cos(angle),np.sin(angle),0.]);side=np.array([-rad[1],rad[0],0.])
        z=91.4+1.9*rad[0]-.75*rad[1];c=rad*[12.3,8.5,0]+[0,0,z]
        points=[c+side*x+rad*y+[0,0,h] for x,y,h in
                ((-2.4,-.3,-2.3),(-2.1,.4,-2.75),(2.,.5,-2.1),(2.3,-.2,-1.6),
                 (-2.6,.0,1.8),(-2.1,.85,2.35),(2.35,.64,2.15),(2.6,-.25,1.75))]
        emit('Plate',points,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(4,5,6,7),(0,3,2,1)],'pelvis')
        lens(c+rad*.85+[0,0,.75],[.38,.38,.38],'Copper','pelvis',8,5)
    for s in (-1,1):
        def at(x,y,z):return [s*x,y,z]
        for j in range(4):
            p=path([at(2.1+j*1.18,6.5,99.2),at(4.0+j*.97,6.6,97.0),at(6.3+j*.77,5.,94.2),at(8.4+j*.48,3.9,91.8)],18)
            tube(p,.33+.29*np.sin(np.linspace(0,pi,18)),'Wire','pelvis',8)
        for j in range(3):
            p=path([at(5.2+j*.8,6.5,109.9),at(5.5+j*.81,6.,106.6),at(5.1+j*.9,5.8,102.7),at(5.4+j,5.35,99.)],19)
            tube(p,np.full(19,.26+j*.07),'Steel','trunk',8)
        axis='arm'+str(s)
        # Short ferrule seated in the shoulder socket, leaving the humeral head exposed.
        c=np.array(at(15.88,-.64,133.7))
        lens(c+[s*1.45,0,0],[.68,1.13,1.07],'Plate',axis,12,8)
        lens(c+[s*1.98,0,0],[.29,.66,.64],'Copper',axis,10,6)
        # Thin plated brow and orbital rivets sit on the broken half only.
        if s>0:
            for j in range(4):
                p=path([HEAD+[1.1+j*.41,7.36,13.4-j*.36],HEAD+[2.67+j*.37,8.03,11.74-j*.28],
                        HEAD+[4.24+j*.30,7.31,10.66-j*.22],HEAD+[5.53+j*.20,6.1,10.6-j*.35]],19)
                tube(p,np.sin(np.linspace(.05,3.1,19))*(.25 if j%2 else .34)+.035,'Plate','head',8)
                lens(p[12]+[0,.17,.08],[.20,.22,.22],'Copper','head',8,6)
    from relief_revenant_shedding import drapes
    drapes(emit,tube,wire,lens)
    for z in (98.,103.,108.,113.,118.,123.,128.):
        lens([0,-4.83,z],[2.34,1.76,1.87],'Plate','trunk')
        lens([0,-6.24,z],[.64,.53,.73],'Copper','trunk',10,6)
    t=np.linspace(0,1,26)
    for j in range(610):
        theta=rng.uniform(-pi,pi);front=np.sin(theta);thick=j<133
        a0=rng.uniform(.13,.77) if front>.05 else rng.uniform(.23,1.16)
        a=a0+(1.77-a0)*np.clip(t/.65,0,1);g=theta-(.66+.21*np.sin(theta))*np.sin(t*pi*.76)
        if front>.05:
            target=(pi-.12) if np.cos(theta)<.37 else .12
            blend=np.sin(np.clip(t/.58,0,1)*pi*.5)**1.6;g=g*(1-blend)+target*blend
        tail=np.clip((t-.37)/.63,0,1);length=rng.uniform(22.,50.)
        x=(8.05+1.05*tail)*np.sin(a)*np.cos(g);y=-1.44+9.42*np.sin(a)*np.sin(g)
        z=6.9+11.35*np.cos(a)-length*tail**1.50
        x+=np.cos(g)*(2.3+2.*np.sin(t*9.4+j*.53))*t+.8*np.sin(14*t+j*.21)*tail
        y-=tail*(4.4+2.8*np.cos(8*t+j*.49));y+=.88*tail*np.sin(11*t+j*.75)
        r=(rng.uniform(.25,.54) if thick else rng.uniform(.036,.185))*(.28+.72*np.sin(.18+2.76*t)**.55)*(1-.965*t**2.65)
        tube(HEAD+np.c_[x,y,z],r,'AshHair' if j%5 in (0,1) else 'Fibres','hair',5 if not thick else 7)
    for j in range(108):
        u=j/107
        pts=[HEAD+[2.8-2*u,2.1+3.7*u,17.7-.92*u],HEAD+[.25-2*u,6.5+1.6*u,16.5-u],
             HEAD+[-3.4-2.1*u,8.15+.7*u,13.9-1.9*u],HEAD+[-6.1-2.2*u,7.76-u,10.2-2.2*u],HEAD+[-8.4-2*u,5.9-u,4.8-3.7*u]]
        p=path(pts,27);t2=np.linspace(0,1,27);p[:,1]+=.22*np.sin(t2*7+j*.24)
        tube(p,(.10+.17*(j%5)/4)*(.51+.49*np.sin(t2*pi))*(1.-.96*t2**3),'Fibres' if j%3 else 'AshHair','hair',6)


    from relief_revenant_dermis import skin_and_optics
    skin_and_optics(emit,tube,wire,lens)
