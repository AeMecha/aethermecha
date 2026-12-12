"""A zip-front utility coverall cut around the shared humanoid's shoulder pivots."""
from math import sin,cos,pi
from mathutils import Vector
from bisect import bisect_right
def make(a,ring):
    body=[(.936,.160,.120,-.014),(.969,.162,.120,-.016),(1.02,.154,.130,-.018),(1.075,.157,.138,-.020),(1.135,.162,.140,-.021),(1.205,.166,.134,-.021),(1.28,.174,.123,-.018),(1.339,.185,.112,-.014),(1.386,.182,.099,-.010),(1.42,.165,.086,-.007),(1.445,.144,.075,-.003),(1.453,.112,.064,-.002),(1.462,.068,.057,-.001),(1.467,.049,.044,-.001)]
    def weight(p):
        if p.z>1.36 and abs(p.x)>.12:return a.arm_weights(p)
        return a.torso(p)
    rows=[]
    for z,rx,ry,cy in body:
        rows.append([(x*(1+.012*sin(6*t*.087+z*12)),y+.0015*cos(t*.29+z*23),zz+.0018*cos(t*.26+z*7)) for t,(x,y,zz) in enumerate(ring(rx,ry,z,cy))])
    # The underarm insert closes the sleeve/side-seam intersection as the arm
    # rotates forward to carry the cup, just inside the outer fabric.
    for s in (-1,1):
        gusset=[]
        for z,w,cy,depth in [(1.292,.024,-.001,.055),(1.320,.034,-.003,.069),(1.356,.041,-.007,.082),(1.391,.040,-.007,.078),(1.411,.026,-.005,.062)]:
            gusset.append([(s*(.156+w*cos(2*pi*i/32)),cy+depth*sin(2*pi*i/32),z) for i in range(32)])
        a.surface('Underarm gusset',gusset,'Coverall',a.arm_weights,True,(.75,.6),flip=s<0)
    a.surface('Work coverall | closed upper',rows,'Coverall',weight,True,(2.5,2.5))
    def front(x,z):
        i=max(0,min(len(body)-2,bisect_right([r[0] for r in body],z)-1));s=(z-body[i][0])/(body[i+1][0]-body[i][0])
        rx,ry,cy=[body[i][j]*(1-s)+s*body[i+1][j] for j in (1,2,3)]
        return cy-ry*max(0,1-(x/rx)**2)**.5-.005
    zipline=[(.002,front(0,z)-.003,z) for z,_,_,_ in body if z>=.96]
    a.tube('Covered zip welt',zipline,.0041,'CoverallTrim',a.torso,n=10);a.tube('Dull nickel zip',[(x+.001,y-.0027,z) for x,y,z in zipline],.0013,'Rivets',a.torso)
    for s in (-1,1):
        for z in (1.301,):
            pocket=[[(s*x,front(x,h)-.003,h) for x in (.048,.066,.085,.104,.123)] for h in (z-.069,z-.062,z,z+.005)]
            a.surface('Double-sewn breast pocket',pocket,'CoverallTrim',a.torso,flip=s<0)
            flap=[[(x,y-.003,h) for x,y,h in pocket[-1]],[(x,y-.006,h-.012) for x,y,h in pocket[-1]]]
            a.surface('Hemmed flap',flap,'Coverall',a.torso,flip=s>0)
            a.tube('Pocket stitch',pocket[1],.00085,'Binding',a.torso)
    collar=[]
    for t in (0,.32,.73,1):
        row=[]
        for i in range(61):
            th=.22+(2*pi-.44)*i/60
            row.append(((.052+.011*t)*sin(th),-.001-(.046+.010*t)*cos(th),1.462+.018*t-.010*t*cos(th)))
        collar.append(row)
    a.surface('Soft stand collar',collar,'CoverallTrim',a.torso);a.tube('Rolled collar edge',collar[-1],.0017,'Coverall',a.torso)
    patch=[]
    for h in (1.324,1.344):
        patch.append([(x,front(x,h)-.006,h) for x in (.058,.079,.100,.121)])
    a.surface('Woven service patch',patch,'ServicePatch',a.torso)
    a.band('Canvas belt',1.031,1.054,0,-.017,.163,.134,'CoverallTrim','J_Bip_C_Hips')
    a.box('Work belt slider',(0,-.154,1.042),(.043,.006,.024),'Metal','J_Bip_C_Hips',.003)
    for s in (-1,1):
        # The shoulder cap extends under the yoke, including when the elbow is flexed.
        rows=[]
        for j,(x,ry,rz) in enumerate([(.083,.071,.046),(.102,.079,.055),(.138,.083,.061),(.166,.080,.061),(.192,.072,.055),(.225,.066,.053),(.268,.063,.054),(.30,.06,.050),(.32,.062,.051),(.35,.055,.048),(.379,.056,.046),(.404,.054,.046),(.430,.047,.041),(.448,.046,.040),(.453,.044,.039)]):
            row=[]
            for i in range(48):
                th=2*pi*i/48;fold=.0022*max(0,(x-.23)/.21)*sin(th*3+j*1.2)
                row.append((s*x,-.007-(ry+fold)*cos(th),1.395+(rz+fold)*sin(th)))
            rows.append(row)
        a.surface('Mechanic sleeve',rows,'Coverall',a.arm_weights,True,(1.5,2),flip=s>0)
        a.surface('Bound sleeve cuff',rows[-3:],'CoverallTrim',a.arm_weights,True,(1.5,.18),flip=s>0)
        a.tube('Sleeve double seam',rows[-1],.0018,'CoverallTrim',a.arm_weights,loop=True)
