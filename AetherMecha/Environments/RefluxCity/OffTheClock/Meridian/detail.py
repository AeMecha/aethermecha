"""Meter-scale retrofit parts, registered to existing carrier and contact pivots."""
from pathlib import Path
common=Path(__file__).resolve().parent.parent/"Contacts"
exec((common/"fabricate.py").read_text().split("for script in [")[0])
exec("def stud("+ (root/"controls.py").read_text().split("def stud(")[1].split("def pt(")[0])

def nacelles():
    for s in (-1,1):
        for t in (-1,1):
            o=V((.371*s,.198*t,-.04))
            # Split seal below the upper lip, with webbing over the bearings.
            annulus(o,[(-.024,.153),(-.022,.156),(-.010,.156),(-.009,.153)],"Steel",80)
            annulus(o,[(.018,.153),(.019,.155),(.024,.155),(.024,.153)],"Rubber",80)
            annulus(o,[(.028,.029),(.028,.034),(.035,.036),(.041,.032),(.041,.027)],"Zinc")
            for radius in (.066,.102,.122):
                hoop(o+Z*(.037+.005*radius/.147),X,Y,radius,.00175,"Steel")
            for k in range(8):
                d=X*cos(k*tau/8)+Y*sin(k*tau/8)
                if k%2: beam(o+Z*.036+d*.031,o+Z*.041+d*.144,.005,.0035,"Zinc")
                stud(o+d*.143+Z*.045,Z,.0038)
                c(o+d*.037-Z*.021,o+d*.037-Z*.029,.0042,"Copper",12)
                beam(o+d*.023-Z*.026,o+d*.046-Z*.026,.006,.005,"Cast")
            for k in range(4):
                a=tau*k/4+.31
                d=X*cos(a)+Y*sin(a)
                beam(o+d*.154+Z*.005,o+d*.154+Z*.022,.007,.003,"Ochre")
                stud(o+d*.154,d)
            # Paired motor leads leave the grommet below the cradle.
            for i,m in enumerate(("Copper","Rubber")):
                wire([o-Z*.044+Y*(.013*i),o-X*s*.077-Z*.051+Y*(.013*i),(.231*s,.156*t+.013*i,-.087),(.205*s,.16*t+.013*i,-.083)],.0035,m)
            p=V((s*.195,t*.174,.109))
            band(p,X,Y,.044,.038,.006,.012,.003,"Steel")
            for h in (.026,.037):band(p+Z*h,X,Y,.042,.036,.005,.004,.002,"Rubber")
            stud(p+.020*X*s,X*s)
            # Optic gasket and lens retaining screws.
        o=V((.181*s,-.245,-.019))
        hoop(o,X,Z,.018,.0014,"Teal")
        for dx in (-.014,.014):stud(o+X*dx+Z*.013+Y*.004,-Y,.0023)
        for j in range(4):
            stud((.212*s,.038*j-.121,.103),Z)
    band((0,-.261,-.024),X,Z,.276,.094,.012,.003,.003,"Zinc")
    for a in (-1,1):
        for t in (-1,1):stud((.143*a,-.256,.04*t-.022),-Y,.003)

def carrier_spring(sign):
    for y in (-.087,.087):
        p=V((sign*.19,y,.123))
        spindle(p,Z,[(0,.007),(.002,.007),(.002,.005),(.004,.005)],"Zinc")
        c(p+.004*Z,p+.0042*Z,.0024,"Black",6)
        for dz in (.001,.005):
            b((sign*.17,y,.116+dz),(.008,.03,.001),"Frame")
    c((sign*.189,-.104,.116),(sign*.189,.104,.116),.0025,"BrushedMetal")

courier=(common/"courier.py").read_text()
courier=courier.replace("buffers = (","nacelles()\nbuffers = (").replace('part(n + "Catch"', 'carrier_spring(s)\n    part(n + "Catch"')
courier=courier.replace('part("Impeller", 0)', '''
for j in range(7):
    a=tau*j/7
    lip=[(X*cos(a-.36*t*t)+Y*sin(a-.36*t*t))*(.028+.097*t)+Z*(.004+.003*sin(t*pi)) for t in (.79,.86,.93,1)]
    pipe(lip,.00093,"Spare" if j!=1 else "Ochre",8)
part("Impeller",0)''')
exec(courier, globals())

# A single die cut. Impression lines at hinge, laminated exposed edges,
# lock tabs, thumb recess and the same crushed corner on all shots.
def carton_base():
    for s in (-1,1):
        for z in (.005,.048):
            b((s*.1641,0,z),(.0005,.31,.00086),"Pulp")
        for j in range(2):
            b((s*.161,-.022+.046*j,.051),(.004,.030,.00048),"Pulp")
        for y in (-.132,.131):
            b((s*.16425,y,.033),(.00048,.012,.003),"Brick")
        b((s*.131,-.1644,.035),(.022,.00061,.009),"Pulp")
    for r in (.109,.125):
        b((0,r,.00354),(.035,.0006,.0004),"Grease")
    remap(0,lambda x,y,z:(x-.006*max(0,1-abs(x-.164)/.035)*max(0,1-abs(y+.164)/.032), y,z))
def carton_top():
    for s in (-1,1):
        for y in (.153,.158):
            b((s*.071,y,.05408),(.137,.00084,.00028),"Pulp")
        plaque((s*.104,-.161,.043),X,Z,.049,.021,.004,.002,"Pulp")
        for j in range(2):
            b((s*.1641,0,.0516+j*.0013),(.00033,.317,.00037),"Pulp")
        beam((s*.161,.161,.0542),(s*.141,.141,.0542),.001,.00042,"Pulp")
    for z in (.0500,.0492):b((0,.162,z),(.307,.003,.001),"Pulp")
    for j in range(14):
        a=j*.29+.45
        p=V((.091*cos(a),.088*sin(a),.0500))
        c(p-Z*.00017,p,.003+(.001*j)% .007,"Grease",14)
    remap(0,lambda x,y,z:(x-.006*max(0,1-abs(x-.164)/.035)*max(0,1-abs(y+.164)/.032), y,z-.002*max(0,1-abs(x-.164)/.038)*max(0,1-abs(y+.164)/.029)))
tx=(common/"supper.py").read_text().split('part("Crease", 0, hinge)')[0]
exec(tx.replace('part("Carton", 0)','carton_base()\npart("Carton", .00029)')+'carton_top()\npart("Crease",.00023,hinge)',globals())

# Two cone drivers, separate surrounds, dust cap and fixing flange. Reuse
# the salvaged timber desk and the existing LCD opening and screen pixels.
for x in (-.374,.774):
    plaque((x,-1.564,.952),-X,Z,.157,.338,.012,.016,"Steel")
    for z in (.878,1.034):
        p=V((x,-1.55,z))
        spindle(p,Y,[(-.005,.066),(.003,.067),(.005,.062),(.005,.052),(.001,.047),(.002,.031),(.005,.019),(.01,.016),(.012,.006)],"Frame",56)
        hoop(p+Y*.006,X,Z,.051,.005,"Rubber")
        hoop(p+Y*.006,X,Z,.061,.0011,"Zinc")
        spindle(p,Y,[(.003,.019),(.012,.016),(.014,.012),(.015,.003)],"Cast",32)
        for s in (-1,1):
            for t in (-1,1):stud(p+X*.057*s+Z*.058*t-Y*.006,Y)
    letters("06   /   AC", (x,-1.555,.799),X,.008,.065,"Spare")
    for j in range(6): b((x, -1.553,1.109+j*.002),(.083,.002,.001),"Rubber")
p=V((.2,-1.539,1.174))
band(p,-X,Z,.934,.5,.032,.005,.0024,"Zinc")
band(p,-X,Z,.919,.488,.028,.005,.005,"Frame")
for s in (-1,1):
    for t in (-1,1):
        stud(p+X*.448*s+Z*.230*t,Y,.005)
        plaque((.2+s*.476,-1.684,1.174+t*.147),Y,Z,.137,.117,.009,.035,"Steel")
    for j in range(9):
        b((.2+s*.497,-1.689,.983+j*.009),(.005,.114,.005),"Frame")
        b((.2+s*.496,-1.691,.986+j*.009),(.008,.107,.001),"Zinc")
    band((.2,-1.626+s*.023,1.174),-X,Z,.981,.541,.047,.004,.004,"Rubber")
band((.2,-1.535,.931),-X,Z,.184,.024,.008,.004,.003,"Steel")
letters("LOCAL   /   402   ·   A",(.2,-1.531,.931),X,.009,.142,"Spare")
for x in (-2.46,-2.05):
    for r,mat in ((.079,"Frame"),(.073,"Rubber"),(.039,"Cast")):
        hoop((x,-2.575,1.402),X,Z,r,.0036,mat)
    for i in range(17):
        h=.009*(i-8); d=math.sqrt(.081**2-h*h)
        b((x,-2.569,1.402+h),(2*d,.004,.002),"Steel")
# Enamel rolled rim and dark foot rings, pair of stackable mugs with worn bands.
for n,(x,y,z,r) in enumerate([(-2.30,-.756,.4135,.041),(-1.58,-.936,.4135,.041),(-.362,-1.282,.772,.041)]):
    q=V((x,y,z))
    for h,R,w,m in [(.006,.039,.0017,"Rubber"),(.113,.045,.0016,"Zinc"),(.099,.045,.0014,"Spare" if n!=0 else "Teal"),(.09,.0448,.00085,"Frame")]:
        hoop(q+Z*h,X,Y,R,w,m)
    for j in range(3):
        c(q+V((-.006+.006*j,.042,.066)),q+V((-.006+.006*j,.044,.066)),.0023,"Twine",12)
part("RadioTrim",.00047)

# Relay passage. Latchable recessed louvres in the returns beside the shutter.
for i,x in enumerate((-3.87,-2.17)):
    p=V((x,6.126,1.253))
    plaque(p,X,Z,1.026,1.196,.046,.102,"Cast")
    band(p-Y*.070,X,Z,1.008,1.185,.044,.051,.037,"Steel")
    plaque(p-Y*.054,X,Z,.903,1.077,.022,.009,"Black")
    for j in range(11):
        b(p+Z*(.079*j-.297)-Y*.064,(.829,.026,.019),"Frame")
        b(p+Z*(.079*j-.290)-Y*.079,(.817,.005,.004),"Zinc")
    for s in (-1,1):
        for t in (-1,1):stud(p+Z*.544*t+X*s*.482-Y*.097,-Y,.012)
    wire([p+X*.484-Z*.239,p+X*.611-Z*.239,p+X*.611-Z*.901,p+X*.741-Z*1.023],.019,"Rubber")
    for j in range(3): b(p+X*.611-Z*(.31+.27*j),(.057,.078,.033),"Steel")
    for z in (1.80,2.07):
        r=.048 if z<2 else .095
        q=V((x+.17,6.04 if z<2 else 5.99,z))
        for side in (-1,1):
            c(q+X*.005*side,q+X*.024*side,r+.034,"Steel",40)
            c(q,q+X*.005*side,r+.027,"Black")
            for j in range(8):
                direction=Y*cos(j*tau/8)+Z*sin(j*tau/8)
                stud(q+X*.024*side+direction*(r+.019),X*side,.008)
# Short removable grates outside the walking line, return landing and trunk feed.
for y in (4.005,5.62):
    for j in range(6):
        x=-3.4+.53*j
        plaque((x,y,.006),X,Y,.525,.162,.009,.014,"Steel")
        for i in range(14):
            b((x+(i-6.5)*.033,y,.013),(.019,.109,.002),"Black")
        for dx in (-.242,.242):stud((x+dx,y,.013),Z,.006)
for x in (-1.55,1.86):
    for z in (.25,1.88,2.395):
        plaque((x,6.018,z),X,Z,.31,.14,.017,.069,"Steel")
        for dx in (-.11,.11):stud((x+dx,5.98,z),-Y,.017)
    for z in (.69,1.11,1.53):
        b((x,6.041,z),(.145,.038,.398),"Frame")
        b((x,6.02,z),(.103,.016,.339),"Cast")
part("AccessReturn",.0016)
# Retain asymmetric throw profile. Bound hem, doubled selvedge and
# stitches follow the actual swept fabric, including the forward fold.
bedding=(prior/"keepsakes.py").read_text().split('part("Bedding", 0)')[0]
bedding=bedding.replace('quilt(rows, pattern)','''quilt(rows, pattern)
    for k in (2,78):
        pipe([r[k] for r in rows],.0019,"Twine" if fur else "Welt",8)
        for i in range(len(rows)-1):
            a,b0=rows[i][k],rows[i+1][k]
            n=max(1,round((b0-a).length/.012))
            for t in range(n): c(a.lerp(b0,t/n),a.lerp(b0,(t+.56)/n),.00212,"Cloth",6)
    if fur:
        pipe(rows[-2],.0026,"Welt",7)
        pipe(rows[-1],.0031,"Twine",7)''')
exec(bedding+'part("Bound",0)',globals())
(root/"Details.json").write_text(json.dumps(fab.modules,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/"Fixtures.blend"),compress=True)
