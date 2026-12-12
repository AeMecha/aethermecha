"""Fitted rear and side armor and a continuous, skinned stretch sleeve in VRoid rest space (m)."""
import math
from math import sin, cos, pi

def fit(piece):
    chest='J_Bip_C_UpperChest'
    def panel(label,fn,bone,mat,nu=18,nv=8):
        verts=[fn(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]
        faces=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]
        return piece(label,verts,faces,bone,mat,smooth=True)
    # The back follows the broad scapular region, with flexible lames toward the belt.
    for z,width,height in [(1.169,.146,.041),(1.218,.157,.043),(1.271,.169,.045),(1.327,.170,.042),(1.379,.153,.039)]:
        for side in (-1,1):
            def shield(u,v,side=side):
                taper=.77+.23*min(1.,min(v,1-v)*9.)
                k=.034+(width-.034)*(.5+(u-.5)*taper)
                ridge=sin(pi*u)**.45*sin(pi*v)**.43
                return side*k,.153-.066*(k/.18)**2+.009*ridge,z+(v-.5)*height*1.38+.025*u-.011*sin(pi*u)
            panel('Floating dorsal lamina',shield,chest if z>1.25 else 'J_Bip_C_Chest','Ceramic',34,12)
            def lip(u,v):
                x,y,h=shield(u,.82+v*.035)
                return x,y+.0009,h
            panel('Fine edge of dorsal inlay',lip,chest if z>1.25 else 'J_Bip_C_Chest','Nickel',34,2)
    def spine(u,v):
        z=1.12+.277*v;return (u-.5)*.048,.158+.006*sin(pi*u)-.008*cos(pi*2*v),z
    panel('Flexible spine carrier',spine,'J_Bip_C_Chest','Gasket')
    for j in range(9):
        def link(u,v,j=j):return (u-.5)*.041,.166+.003*sin(pi*u),1.154+j*.026+.009*v
        panel('Spine keeper',link,'J_Bip_C_Chest','Ceramic',14,4)
    for side in (-1,1):
        pre='J_Bip_'+('L' if side>0 else 'R')+'_'
        # A continuous elbow bellows. The old sleeve was a rigid pipe hinged at its upper end.
        def sleeve(u,v):
            x=.136+.473*v
            a=u*2*pi;blend=max(0,min(1,(x-.145)/.07))
            rad=(.081*(1-v)+.038*v)*(1+.025*sin(16*a+7*v))
            bell=math.exp(-((x-.364)/.069)**2);rad+=.0029*bell*cos((x-.36)*290)
            return (side*x,-.012-.012*v-rad*sin(a),1.404-.012*v+rad*cos(a))
        ob=panel('Stretch sleeve with elbow gusset',sleeve,pre+'UpperArm','Canvas',54,80)
        upper=ob.vertex_groups[pre+'UpperArm'];fore=ob.vertex_groups.new(name=pre+'LowerArm')
        for v in ob.data.vertices:
            k=max(0,min(1,(abs(v.co.x)-.308)/.116));k=k*k*(3-2*k)
            if k:upper.add([v.index],1-k,'REPLACE');fore.add([v.index],k,'REPLACE')
        for j in range(3):
            def blade(u,v,j=j):
                ang=(-1.9+3.66*u);x=.165+.036*j+.043*v+.008*(1-abs(2*u-1))
                radius=.093-.008*j+.005*sin(pi*v)
                return side*x,-.011-radius*sin(ang),1.402+radius*cos(ang)
            panel('Articulated deltoid leaf',blade,pre+'UpperArm','Ceramic',44,9)
        for j in range(5):
            def vent(u,v,j=j):
                ang=-.96+j*.19+.049*v;rad=.067-.013*u
                return side*(.415+.096*u),-.010-rad*sin(ang),1.397+rad*cos(ang)
            panel('Forearm heat channel',vent,pre+'LowerArm','Nickel',13,2)
        for j in range(3):
            def lamp(u,v,j=j):
                x=.071+j*.011+.006*u
                return side*x,.158-.066*(x/.18)**2+.010,1.393+.005*v
            panel('Service status on rear yoke',lamp,chest,'Signal',4,3)
        for k in range(3):
            def harness(u,v,k=k):
                h=1.165+.077*k+.051*v;a=side*(.70+1.46*u)
                return (.204+.006*sin(pi*v))*sin(a),(.153+.002*v)*cos(a)-.017,h+.013*sin(pi*u)
            panel('Side webbing return',harness,chest if k else 'J_Bip_C_Chest','Canvas',25,6)
    # Twin recessed sockets and a badge-sized shift number at the back of the helmet.
    head='J_Bip_C_Head'
    for side in (-1,1):
        for k in range(3):
            def grate(u,v):
                a=side*(.35+u*.46);return .126*sin(a),.15*cos(a),1.651+k*.006+.003*v
            panel('Helmet breather slot',grate,head,'Gasket',20,2)
    segs=[(-.006,.009,.006,.009),(.006,.009,.006,0),(.006,0,.006,-.009),(-.006,-.009,.006,-.009),(-.006,0,-.006,-.009),(-.006,.009,-.006,0),(-.006,0,.006,0)]
    for j,ids in enumerate([(0,1,2,3,4,5),(0,1,2,3,5,6)]):
        for k in ids:
            x1,z1,x2,z2=segs[k];dx=x2-x1;dz=z2-z1;l=math.hypot(dx,dz)
            def mark(u,v):
                x=.076+j*.017+x1+dx*u-dz/l*(v-.5)*.0025
                return x,.164-.067*(x/.18)**2,1.330+z1+dz*u+dx/l*(v-.5)*.0025
            panel('Shift number 09',mark,chest,'Rank',4,2)

