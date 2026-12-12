"""A stand-collar Ruby staff shell cut over the work coverall, including embroidered house marks."""
from math import sin,cos,pi,sqrt
import numpy as np
def dress(a):
    # z, width, depth, center in y, half opening angle
    levels=[(.962,.170,.133,-.017,.15),(.968,.171,.135,-.017,.15),(.991,.171,.135,-.017,.13),(1.027,.166,.140,-.018,.12),(1.069,.166,.149,-.020,.11),(1.132,.170,.150,-.022,.11),(1.194,.177,.146,-.022,.115),(1.254,.183,.138,-.021,.15),(1.312,.193,.132,-.019,.22),(1.353,.196,.120,-.015,.29),(1.390,.194,.109,-.010,.36),(1.424,.179,.097,-.007,.42),(1.448,.158,.084,-.004,.47),(1.459,.111,.076,-.002,.49),(1.470,.067,.059,-.001,.50)]
    def weights(p):
        if p.z>1.36 and abs(p.x)>.12:return a.arm_weights(p)
        return a.torso(p)
    def parts(z):return [np.interp(z,[r[0] for r in levels],[r[j] for r in levels]) for j in (1,2,3)]
    rows=[]
    for z,rx,ry,cy,gap in levels:
        row=[]
        for j in range(91):
            th=gap+(2*pi-gap*2)*j/90
            fold=.0015*sin(th*8+z*19)+.0008*cos(th*15-z*28)
            row.append(((rx+fold)*sin(th),cy-(ry+fold)*cos(th),z+.0013*cos(th*5+z*9)))
        rows.append(row)
    a.surface('Shell / zipped staff jacket',rows,'ClubShell',weights,repeat=(3.4,2.9))
    a.tube('Bound lower hem',rows[1],.0029,'ShellWelt',weights)
    for s,ix in ((1,0),(-1,-1)):
        edge=[row[ix] for row in rows]
        a.tube('Zip facing',edge,.0043,'ShellWelt',weights)
        a.tube('Blackened zipper',[(x+s*.001,y-.002,z) for x,y,z in edge],.00145,'Metal',weights)
    def front(x,z,side=-1):
        rx,ry,cy=parts(z);return cy+side*ry*sqrt(max(.02,1-(x/rx)**2)) + side*.0035
    # An upright collar with a soft edge and two pointed front ends.
    collar=[]
    for t in (0,.13,.72,.95,1):
        row=[]
        for j in range(77):
            th=.56+(2*pi-1.12)*j/76;lift=.037-.009*cos(th)
            row.append(((.070+.004*t)*sin(th),-.001-(.061+.004*t)*cos(th),1.462+lift*t))
        collar.append(row)
    a.surface('Stand collar / shell',collar,'ClubShell',a.torso,repeat=(2,.33))
    inside=[collar[-1],[(x*.953,y*.953,z-.002) for x,y,z in collar[-1]],[(x*.93,y*.93,z-.025) for x,y,z in collar[-1]]]
    a.surface('Collar lining',inside,'ShellWelt',a.torso);a.tube('Collar piping',collar[-1],.0014,'ShellWelt',a.torso)
    # Sleeves, with a gusset cut to overlap the side seam through the cup pose.
    for s in (-1,1):
        rows=[]
        for j,(x,ry,rz) in enumerate([(.077,.080,.050),(.102,.089,.062),(.138,.091,.071),(.166,.089,.073),(.195,.083,.065),(.227,.074,.061),(.27,.072,.061),(.303,.067,.058),(.322,.071,.060),(.35,.062,.056),(.38,.064,.054),(.405,.062,.054),(.432,.054,.049),(.450,.052,.047),(.455,.050,.045)]):
            row=[]
            for i in range(56):
                th=i*2*pi/56;fold=.0027*max(0,(x-.22)/.22)*sin(3*th+j*.72)
                row.append((s*x,-.007-(ry+fold)*cos(th),1.396+(rz+fold)*sin(th)))
            rows.append(row)
        a.surface('Shell sleeve',rows,'ClubShell',a.arm_weights,True,(2,1.75),flip=s>0)
        a.surface('Elastic storm cuff',rows[-3:],'ShellWelt',a.arm_weights,True,(1.4,.3),flip=s>0)
        a.tube('Cuff stitch',rows[-2],.0014,'ClubShell',a.arm_weights,loop=True)
        yoke=[(s*x,front(x,h)-.001,h) for x,h in [(.047,1.407),(.082,1.404),(.112,1.396),(.139,1.384),(.159,1.365)]]
        a.tube('Yoke topstitch',yoke,.00105,'ShellWelt',weights)
        edge=[(s*x,front(x,h)-.001,h) for x,h in [(.071,1.113),(.081,1.123),(.098,1.14),(.112,1.157)]]
        a.tube('Slanted hand pocket',edge,.0034,'ShellWelt',weights)
    def badge(cx,z,w,h,frontface):
        side=-1 if frontface else 1
        patch=[]
        for j in range(5):
            zz=z-h*.5+h*j/4;r=[]
            for i in range(15):
                # Winding and UV direction are intentionally reversed on the back.
                x=cx+(i/14-.5)*w*(1 if frontface else -1)
                r.append((x,front(x,zz,side)+side*.0035,zz))
            patch.append(r)
        a.surface('The Ruby / embroidered staff insignia',patch,'RubyMark',weights)
        for row in (patch[0],patch[-1]):a.tube('Badge selvedge',row,.0009,'ShellWelt',weights)
    badge(.102,1.338,.100,.045,True);badge(0,1.329,.160,.069,False)
