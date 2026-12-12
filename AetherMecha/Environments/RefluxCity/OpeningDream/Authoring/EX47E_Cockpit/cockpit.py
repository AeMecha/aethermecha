"""Purpose-built structures in local metres. Front is -Y, +Z is up."""
def boom(a,b,w,h,mat):
    a,b=V(a),V(b);axis=(b-a).normalized()
    across=axis.cross(V((0,0,1)) if abs(axis.z)<.85 else V((0,1,0))).normalized()
    deep=axis.cross(across)
    rings=[[p+across*x+deep*y for x,y in ringrect(w/2,h/2)] for p in (a,b)]
    band(*rings,mat);g.face(rings[0][::-1],mat);g.face(rings[1],mat)

def webbelt(points,width):
    path=smooth_path(points,5)
    rows=[]
    for i,p in enumerate(path):
        axis=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
        u=V((1,0,0));u=(u-axis*u.dot(axis)).normalized();n=axis.cross(u)*.002
        rows.append([p-u*width/2-n,p+u*width/2-n,p+u*width/2+n,p-u*width/2+n])
    for a,b in zip(rows,rows[1:]):band(a,b,'Fabric')
    for edge in (0,1):sweep([r[edge] for r in rows],.0016,'Rubber',8)

def pilot_station():
    lift=.235
    for s in (-1,1):
        x=s*.175
        # Longitudinal floor channels and locked scissor suspension.
        for k in (-1,1):boom((x+k*.023,-.345,-.12),(x+k*.023,.235,-.12),.019,.055,'Steel')
        for ya,yb in ((-.27,.12),(.14,-.21)):
            boom((x,ya,-.105),(x,yb,.518),.040,.042,'Graphite')
        for y,z in ((-.27,-.094),(.14,-.094),(.12,.518),(-.21,.518),(-.054,.217)):
            tube((x-.035,y,z),(x+.035,y,z),.032,'Steel',24)
        servo((s*.123,.16,-.085),(s*.127,-.094,.487),.033)
    # A dished cushion rolls up under each thigh; the back has lumbar and shoulder wings.
    def upholstery(rows,back):
        surfaces=[]
        for a,w,b,curve in rows:
            surf=[]
            for j in range(25):
                f=(j-12)/12;v=b+curve*abs(f)**2.8
                surf.append(V((w*f,v,a)) if back else V((w*f,a,v)))
            surfaces.append(surf)
        off=V((0,.049,0)) if back else V((0,0,-.057))
        for j,(left,right) in enumerate(zip(surfaces,surfaces[1:])):
            for i in range(24):
                q=[left[i],left[i+1],right[i+1],right[i]]
                if not back:q.reverse()
                g.face(q,'Fabric');g.face([p+off for p in q[::-1]],'Graphite')
            for k in (0,-1):g.face([left[k],right[k],right[k]+off,left[k]+off],'Graphite')
        for r in (surfaces[0],surfaces[-1]):
            for a,b in zip(r,r[1:]):g.face([a,b,b+off,a+off],'Rubber')
        for k in (1,-2):sweep([a[k] for a in surfaces],.005,'Rubber',12)
    upholstery([(-.397,.211,.575,.028),(-.349,.236,.586,.047),(-.25,.241,.569,.054),(-.16,.230,.564,.052),(-.071,.210,.574,.043),(.008,.188,.606,.033)],False)
    upholstery([(.591,.175,.018,-.025),(.705,.198,.014,-.050),(.833,.219,.004,-.047),(.936,.205,.012,-.043),(1.048,.247,.007,-.064),(1.130,.209,-.005,-.049),(1.178,.147,-.001,-.037)],True)
    for s in (-1,1):
        boom((s*.165,.072,.576),(s*.160,.086,1.145),.042,.038,'Steel')
        boom((s*.094,.076,1.130),(s*.094,.056,1.340),.020,.030,'Chrome')
    casting([(1.242,0,.022,.113,.032),(1.264,0,.018,.146,.050),(1.356,0,.015,.143,.050),(1.389,0,.021,.110,.034)],'Fabric')
    for s in (-1,1):
        # Four independent anchor runs converge at a metal quick release.
        webbelt([(s*.158,.064,1.094),(s*.146,-.059,1.160),(s*.129,-.161,1.187),(s*.110,-.240,1.132),(s*.095,-.259,1.042),(s*.088,-.245,.956),(s*.064,-.241,.863),(s*.014,-.238,.801)],.042)
        webbelt([(s*.213,.013,.61),(s*.195,-.077,.700),(s*.174,-.147,.755),(s*.106,-.211,.779),(s*.021,-.237,.798)],.043)
        for x,y,z in ((.158,.064,1.094),(.213,.013,.61)):bolt((s*x,y,z),(s,0,0),.015)
        plate(s*.102,-.264,1.064,.049,.036,'Graphite',.12,.008)
        # Floor-mounted heel-to-toe tread. Ribs kiss the outsole across the walking take.
        x=s*.150
        boom((x,-.345,-.149),(x,-.432,.047),.078,.052,'Graphite')
        casting([(.047,x,-.429,.070,.122),(.067,x,-.431,.086,.159),(.07754,x,-.431,.085,.159)],'Steel')
        for i in range(9):box((x,-.561+i*.032,.07479),(.139,.009,.006),'Rubber')
        # A one-degree heel rise follows the boot sole while leaving the arch clear.
        tread_start=len(g.v)
        casting([(.0754,x,-.342,.074,.062),(.07768,x,-.342,.073,.062)],'Rubber')
        for i in range(tread_start,len(g.v)):
            vx,vy,vz=g.v[i];g.v[i]=(vx,vy,vz+.0183*max(.543-vy,0.))
        tube((s*.48,-.255,.545),(s*.308,-.344,.625),.033,'Steel',24)
        tube((s*.308,-.344,.611),(s*.308,-.344,.647),.048,'Graphite',32)
    casting([(-.038,0,-.427,.295,.207),(.023,0,-.427,.295,.207),(.037,0,-.427,.277,.196)],'Graphite')
    plate(0,-.247,.800,.066,.062,'Steel',.28,.009)
    plate(0,-.251,.800,.030,.025,'Stripe',.16,.005)

def glazing_frame():
    # Return-folded annular pressings follow the header, pillars and sill in one piece.
    uv=[(-1+i/19,0) for i in range(38)]+[(1,j/28) for j in range(28)]+[(1-i/19,1) for i in range(38)]+[(-1,1-j/28) for j in range(28)]
    rings=[]
    for inset,depth in ((0,-.008),(.009,-.022),(.035,-.028),(.049,-.020),(.055,-.007),(.049,-.004)):
        ring=[]
        for x,t in uv:
            sill=1.+.54*max(0.,2*t-1.)
            p=pane(x*(1-inset*1.8),t+(1-2*t)*inset*sill/1.55)+V((0,depth,0))
            ring.append(p)
        rings.append(ring)
    for i in range(len(rings)):band(rings[i],rings[(i+1)%len(rings)],('Steel','Graphite','Steel','Graphite','Rubber','Graphite')[i])
    for sign in (-1,1):
        for t in (.16,.295,.47,.64,.79,.91):
            p=pane(sign*.947,t)+V((0,-.029,0));bolt(p,r=.008)
    for x in (-.72,-.38,0,.38,.72):
        p=pane(x,.976)+V((0,-.035,0));bolt(p,r=.009)

def sill_and_pillar(s):
    # Stamped outer cheek with a bridged bearing pocket at the fixed hydraulic pin.
    panel([(s*x,y,z) for x,y,z in [(.486,-.713,.084),(.552,-.681,.104),(.626,-.564,.338),(.667,-.449,.773),(.638,-.322,1.223),(.563,-.207,1.452),(.535,-.195,1.372),(.566,-.329,1.089),(.589,-.47,.615),(.540,-.595,.298)]],(s,.02,0),.028,'Steel')
    panel([(s*x,y,z) for x,y,z in [(.478,-.740,.11),(.572,-.676,.173),(.619,-.585,.333),(.607,-.534,.452),(.556,-.575,.388),(.485,-.69,.214)]],(s*.79,-.61,0),.036,'Porcelain')
    pin=V(lower_pin(s))
    for k in (-1,1):
        x=pin.x+k*.050
        bearing_plate(x,pin.y,pin.z,.092,.094,.029,k,'Steel')
        boom((x,-.493,.541),(s*.606,-.427,.490),.048,.054,'Graphite')
    for z,y in ((.225,-.666),(.315,-.606)):bolt((s*.585,y,z),(s*.65,-.75,0),.012)

def hydraulic(part):
    # Cylinder and rod are machined around the original pin centres. Both have a real bore.
    def bore(rows):
        rings=[[V((r*cos(i*tau/40),r*sin(i*tau/40),z)) for i in range(40)] for z,r,m in rows]
        for i,row in enumerate(rows):band(rings[i],rings[(i+1)%len(rings)],row[2])
    if part=='HatchCylinder':
        bore([(-.055,.045,'Steel'),(-.083,.052,'Graphite'),(-.558,.046,'Graphite'),(-.599,.046,'Steel'),(-.612,.048,'Steel'),(-.659,.048,'Graphite'),(-.675,.042,'Steel'),(-.679,.028,'Rubber'),(-.670,.026,'Graphite'),(-.054,.026,'Steel')])
        for z in (-.113,-.525):
            tube((.036,0,z),(.062,0,z),.016,'Steel',6)
        rail([(.062,0,-.107),(.073,.012,-.149),(.072,.013,-.419),(.066,.005,-.515),(.058,0,-.523)],.0075,'Rubber')
        for k in (-1,1):
            boom((k*.028,0,-.135),(k*.030,0,-.013),.027,.040,'Graphite')
    else:
        tube((0,0,-.682),(0,0,-.051),.023,'Chrome',40)
        tube((0,0,-.110),(0,0,-.061),.030,'Steel',24)
        boom((0,0,-.084),(0,0,-.011),.051,.043,'Graphite')
    bearing_plate(.024,0,0,.042,.046,.018,1,'Steel')
    bearing_plate(-.024,0,0,.042,.046,.018,-1,'Steel')
    tube((-.048,0,0),(.048,0,0),.016,'Chrome',32)

def arm_pressing(part,s,w,d):
    fore=part=='Gauntlet'
    # One brake-formed outer shield spans the middle seam and wraps the lateral drive.
    rows=[(-.176,.71,.88),(-.236,1.09,1.08),(-.351,1.18,1.18),(-.55,1.15,1.16),(-.684,.94,.99),(-.747,.65,.85)]
    if not fore:rows=[(-.147,.72,.93),(-.215,1.10,1.09),(-.335,1.13,1.16),(-.50,1.10,1.13),(-.64,.92,.97),(-.714,.61,.82)]
    secs=[]
    for z,ww,dd in rows:
        secs.append([V((s*w*ww*x,d*dd*y,z)) for x,y in [(-.66,-.66),(-.46,-1.02),(.53,-1.02),(.98,-.70),(1.13,-.34)]])
    inner=[[p+V((-s*.011,.017,0)) for p in a] for a in secs]
    for j in range(len(secs)-1):
        for k in range(4):
            a,b=secs[j],secs[j+1];q=[a[k],a[k+1],b[k+1],b[k]]
            if s==1:q.reverse()
            g.face(q,'Porcelain')
            u,v=inner[j],inner[j+1];q=[u[k],v[k],v[k+1],u[k+1]]
            if s==1:q.reverse()
            g.face(q,'Graphite')
        for k in (0,-1):g.face([secs[j][k],inner[j][k],inner[j+1][k],secs[j+1][k]],'Steel')
    for r,rr in ((secs[0],inner[0]),(secs[-1],inner[-1])):
        for k in range(4):g.face([r[k],r[k+1],rr[k+1],rr[k]],'Steel')
    # A recessed service cassette and lapped louvers break the broad face of the casting.
    station=-.424 if fore else -.37
    front_y=-d*(1.17 if fore else 1.18)-.009
    plate(0,front_y,station,w*.67,.118,'Graphite',.18,.022)
    for i in range(3):plate(0,front_y-.0035,station-.033+i*.033,w*.47,.011,'Steel',.16,.006)
    # A raised removable side plate stands above the coolant line on four lugs.
    x=s*w*(1.39 if fore else 1.40)
    poly=[(x,y,z) for y,z in [(-.138,-.22),(-.070,-.169),(.09,-.201),(.126,-.30),(.093,-.54),(.037,-.676),(-.045,-.643),(-.088,-.483)]]
    panel(poly,(s,0,0),.018,'Porcelain')
    for y,z in ((-.072,-.23),(.074,-.257),(.050,-.531),(-.028,-.608)):
        sleeve((x-s*.049,y,z),(x,y,z),.016,'Steel');bolt((x,y,z),(s,0,0),.012)
    if fore:
        for i in range(3):
            z=-.359-i*.058
            panel([(x+s*.002,y,z+h) for y,h in [(-.071,0),(.072,-.069),(.076,-.036),(-.066,.034)]],(s,0,0),.001,'Stripe')
    for z,ww,dd in rows[1:4]:
        for k in (-.34,.39):bolt((s*w*ww*k,-d*dd*1.023,z-.002),r=.011)

def palm_shell(s):
    # Raised metacarpal bridge, separate thumb saddle and protected wrist fasteners.
    x=s*.150
    panel([(x,y,z) for y,z in [(-.152,-.079),(-.092,-.035),(.100,-.035),(.151,-.082),(.128,-.184),(.067,-.203),(-.127,-.184)]],(s,0,0),.038,'Porcelain')
    for y in (-.112,-.038,.037,.109):
        boom((s*.116,y,-.144),(s*.060,y,-.203),.043,.028,'Steel')
        bolt((x,y,-.102),(s,0,0),.008)
    for k in (-1,1):
        p=(-s*.05+k*.027,-.14,-.09)
        tube((p[0],p[1],p[2]),(p[0]+k*.010,p[1],p[2]),.033,'Steel',24)

def finger_guard(length,r):
    for s in (-1,1):
        x=s*r*1.16
        panel([(x,y,z) for y,z in [(-r*.54,-.013),(r*.49,-.011),(r*.61,-length*.39),(r*.35,-length*.73),(-r*.49,-length*.77),(-r*.69,-length*.38)]],(s,0,0),.009,'Steel')
        bolt((x,-r*.06,-length*.33),(s,0,0),.005)

def leg_structure(part,s):
    if part=='Thigh':
        # Paired tapered fork ends surround the inboard knee bearing.
        for k in (-1,1):
            x=k*.144
            panel([(x,y,z) for y,z in [(.082,-.74),(.137,-.77),(.108,-.916),(.048,-.996),(-.034,-.990),(-.060,-.949),(-.048,-.885),(.006,-.850)]],(k,0,0),.030,'Steel')
        return
    # Knuckle face. The hub is visible through the bore in each separate side wing.
    front([(-.218,-.083),(-.184,-.004),(-.095,.032),(.118,.028),(.204,-.007),(.223,-.086),(.135,-.161),(-.116,-.170)],-.224,.046,'Porcelain')
    for x in (-.125,.125):bolt((x,-.227,-.057),r=.013)
    for k in (-1,1):
        bearing_plate(k*.188,.012,-.028,.157,.194,.060,k,'Porcelain')
        panel([(k*x,y,z) for x,y,z in [(.200,-.177,-.015),(.224,-.144,-.042),(.228,-.062,-.110),(.219,-.073,-.215),(.181,-.158,-.206),(.167,-.200,-.128)]],(k*.8,-.55,0),.025,'Steel')
        # Box-section calf rails tie the heel yoke to the knee carrier.
        boom((k*.143,.117,-.220),(k*.110,.103,-.900),.078,.096,'Graphite')
        sleeve((k*.136,.155,-.274),(k*.099,.140,-.849),.029,'Chrome')
        x=k*.207
        panel([(x,y,z) for y,z in [(-.067,-.255),(.099,-.220),(.198,-.302),(.194,-.481),(.131,-.733),(.068,-.803),(-.015,-.732),(-.042,-.494)]],(k,0,0),.027,'Porcelain')
        for y,z in ((.070,-.291),(.126,-.412),(.062,-.705)):bolt((x,y,z),(k,0,0),.011)
        for i in range(5):
            z=-.35-i*.048
            boom((k*.171,.208,z),(k*.078,.224,z),.028,.018,'Steel')
        panel([(k*.128,y,z) for y,z in [(.076,-.806),(.121,-.845),(.097,-.973),(.050,-1.010),(-.017,-.987),(-.027,-.947),(.029,-.869)]],(k,0,0),.025,'Graphite')
    casting([(-.75,0,.105,.091,.069),(-.626,0,.122,.142,.115),(-.361,0,.130,.158,.126),(-.262,0,.106,.116,.089)],'Steel')

def foot_deck():
    # Central cast saddle sits above the toe-pin corridor. The sole stays open between contact pads.
    casting([(-.053,0,-.020,.197,.170),(-.016,0,-.032,.262,.207),(.061,0,-.038,.285,.217),(.104,0,-.043,.249,.202)],'Graphite')
    for k in (-1,1):
        pts=[(k*x,y,z) for x,y,z in [(.013,-.374,.121),(.155,-.363,.119),(.309,-.290,.100),(.321,-.181,.117),(.287,-.077,.142),(.192,.033,.207),(.075,.052,.216),(.024,-.041,.188)]]
        panel(pts,(k*.16,-.24,.96),.027,'Porcelain')
        # Collision-free eyebrow above the independent toe guards.
        panel([(k*x,y,z) for x,y,z in [(.021,-.375,.122),(.158,-.366,.121),(.290,-.304,.111),(.277,-.310,.077),(.151,-.378,.080),(.024,-.386,.084)]],(k*.14,-.96,.14),.014,'Steel')
        for x,y,z in ((.173,-.264,.136),(.177,-.117,.167)):bolt((k*x,y,z),(k*.15,-.25,.95),.011)
        # Rear split counterweight and cast tow eye are tied into the heel rocker.
        casting([(-.079,k*.183,.213,.092,.080),(-.026,k*.186,.215,.102,.108),(.069,k*.161,.201,.089,.103),(.111,k*.145,.164,.072,.071)],'Steel')
        bearing_plate(k*.267,.204,.061,.075,.063,.021,k,'Graphite')
    for i in range(4):box((0,-.120-i*.043,.171-i*.010),(.038,.024,.009),'Rubber')

def gland(center,axis,radius,bore,length,mat):
    p=V(center);axis=V(axis).normalized()
    u=axis.cross(V((0,0,1)) if abs(axis.z)<.8 else V((0,1,0))).normalized();v=axis.cross(u)
    rings=[]
    for dz,rad in ((-length/2,bore),(-length/2,radius*.94),(-length*.32,radius),(length*.32,radius),(length/2,radius*.94),(length/2,bore)):
        rings.append([p+axis*dz+rad*(u*cos(i*tau/32)+v*sin(i*tau/32)) for i in range(32)])
    for a,b in zip(rings,rings[1:]+rings[:1]):band(a,b,mat)

def conduit(pts,r,spacing=.20):
    path=smooth_path(pts,16)
    sweep(path,r*.74,'Coolant',32);sweep(path,r,'Sleeve',36)
    # Only two saddle stations on long runs. The luminous bore is continuous through each one.
    length=sum((b-a).length for a,b in zip(path,path[1:]))
    for fraction in ((.32,.73) if length>.73 else (.57,)):
        i=int((len(path)-1)*fraction);axis=(path[i+1]-path[i-1]).normalized()
        gland(path[i],axis,r*1.115,r*.985,.014,'Steel')
        p=path[i];inboard=V((-1 if p.x>0 else 1,0,0))
        tube(p+inboard*r,p+inboard*(r+.024),r*.32,'Graphite',16)
    for i,j in ((0,1),(-1,-2)):
        p=path[i];axis=(path[j]-p).normalized()
        gland(p+.012*axis,axis,1.31*r,r*.90,.028,'Graphite')
        gland(p+.028*axis,axis,1.16*r,r*.93,.009,'Chrome')
        tube(p-.040*axis,p+.002*axis,1.22*r,'Steel',8)

