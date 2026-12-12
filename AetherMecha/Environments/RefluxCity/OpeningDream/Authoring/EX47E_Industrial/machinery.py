"""Fabricated details in carriage coordinates. Dimensions are in metres."""
def pane(x,t):
    # The top remains crowned. Across the lower fifth, both glass plies lie
    # on a single raked plane and land on a level sill with radiused corners.
    upper=t<.45
    end=t if upper else 1.-t
    radius=.224 if upper else .096
    corner=1.-min(1.,end/(.20 if upper else .10))
    w=.579-.131*t-radius*(1.-math.sqrt(max(0.,1.-corner*corner)))
    blend=max(0.,min(1.,(t-.55)/.25));blend=blend*blend*(3.-2.*blend)
    crown=-.039-.462*t-.12*sin(pi*t)-.186*(1.-x*x)
    raked=-.572-.155*(1.-t)
    z=.060-1.565*t+((1.-blend)*.052*x*x+blend*.022)*t
    depth=crown+(raked-crown)*blend
    if DESIGN>=2:
        # The deep upper bubble fairs into the fixed hinge at its outer ends.
        # Hermite tangents join a sloped lower pane without a crease at knee height.
        def smooth(q):
            q=max(0.,min(1.,q));return q*q*(3.-2.*q)
        # The axial profile is specified in the hinge's coordinate system. Shared
        # tangents carry the upper brow through the chest into the flat lower rake.
        keys=[(0.,-.225,-1.15),(.16,-.558,-1.24),(.32,-.677,-.53),
              (.47,-.717,-.025),(.62,-.685,.38),(.80,-.603,.48),(1.,-.507,.48)]
        for (lo,ya,ma),(hi,yb,mb) in zip(keys,keys[1:]):
            if t<=hi:
                q=(t-lo)/(hi-lo);h=hi-lo
                center=(2*q**3-3*q*q+1)*ya+(q**3-2*q*q+q)*h*ma+(-2*q**3+3*q*q)*yb+(q**3-q*q)*h*mb
                break
        hem=-.039-.462*t-.12*sin(pi*t)-.032*smooth(t/.22)*(1.-smooth((t-.38)/.20))
        f=smooth((t-.53)/.27);hem=hem+(center-hem)*f
        depth=hem+(center-hem)*(1.-x*x)
        w+=.018*smooth(t/.19)*(1.-smooth((t-.31)/.25))*(1.-smooth((abs(x)-.69)/.29))-.014*smooth((t-.63)/.28)
    return V((x*w,depth,z))


def perimeter():
    return ([pane(-1+i/19,0) for i in range(38)] +
            [pane(1,j/28) for j in range(28)] +
            [pane(1-i/19,1) for i in range(38)] +
            [pane(-1,1-j/28) for j in range(28)])

def aft(p):
    # The mating faces lie normal to instantaneous travel about the header hinge.
    top=max(0.,min(1.,(p.z+.12)/.18))
    bottom=max(0.,min(1.,(-1.26-p.z)/.16))
    side=min(1.,abs(p.x)/.35)
    return V((math.copysign(.58*side**4,p.x),1.,-.78*top-.63*bottom)).normalized()

def band(a,b,mat,reverse=False):
    for i in range(len(a)):
        q=[a[i-1],a[i],b[i],b[i-1]]
        g.face(q[::-1] if reverse else q,mat)

def enclosure():
    pivot=V(PIVOT)
    border=perimeter()
    rim=[pivot+p+aft(p)*.039 for p in border]
    # A recessed headliner leaves the header hinge and its rotating knuckles free.
    def shellpoint(p,back):
        top=max(0,min(1.,(p.z+1.45)/1.48))
        return V((p.x*(.94 if back else 1.032),(.43 if back else .015)+(.035 if back else -.024)*top,
                  (pivot.z+p.z)*(.88 if back else .93)+(-.087 if back else -.050)))
    belt=[shellpoint(p,False) for p in border]
    back=[shellpoint(p,True) for p in border]
    middle=[V((p.x*1.018,(p.y+b.y)*.54,p.z*.93-.014)) for p,b in zip(rim,belt)]
    for i,p in enumerate(border):
        well=max(0.,min(1.,(-p.z-1.045)/.35))
        for row in (middle,belt,back):
            row[i].z=row[i].z*(1.-well)-.188*well
        middle[i].y-=.19*well
    outer=[rim,middle,belt,back]
    center=V((0,.06,.79))
    inner=[[p+(center-p).normalized()*.018 for p in row] for row in outer]
    # Both skins terminate on a continuous return flange. The rear is closed.
    for layers,inside in ((outer,False),(inner,True)):
        for index,(a,b) in enumerate(zip(layers,layers[1:])):
            band(a,b,'Graphite' if inside or index==0 else 'Steel',inside)
        ring=layers[-1]
        cp=sum(ring,V())/len(ring)
        for i,v in enumerate(ring):
            q=[ring[i-1],v,cp];g.face(q[::-1] if inside else q,'Graphite')
    band(rim,inner[0],'Steel')
    for shift,r,mat in ((.031,.013,'Rubber'),(.048,.009,'Steel')):
        path=[pivot+p+aft(p)*shift for p in border]
        sweep(path+[path[0]],r,mat,16)
    for s in (-1,1):
        x=s*.588
        # Bored stationary hinge ear. The chrome pin turns inside the bore.
        rings=[[V((x+dx,-.36+r*cos(i*tau/40),1.64+r*sin(i*tau/40))) for i in range(40)]
               for dx,r in ((-.006,.026),(-.006,.042),(.006,.042),(.006,.026))]
        for a,b in zip(rings,rings[1:]+rings[:1]):band(a,b,'Steel')
        panel([(x,y,z) for y,z in [(-.336,1.61),(-.326,1.65),(-.237,1.59),(-.204,1.536),(-.243,1.511)]],(s,0,0),.008,'Steel')
        sleeve((x,-.228,1.539),(s*.480,-.138,1.49),.034,'Graphite')
        p=pivot+pane(s,.83)+aft(pane(s,.83))*.087
        box(p,(.056,.075,.085),'Steel')
        bolt(p+V((s*.03,0,0)),(s,0,0),.014)
        for z in (.46,.85,1.19):
            panel([(s*x,y,z+h) for x,y,h in [(.552,-.13,-.085),(.549,.038,-.10),(.542,.106,-.037),(.542,.116,.055),(.548,.054,.108),(.552,-.11,.081)]],(s,0,0),.020,'Graphite')

def moving_door():
    edge=perimeter()
    # Laminated glass has distinct front and inner faces and a continuous edge.
    # Inner ply periphery is hidden under the binding.
    for j in range(28):
        for i in range(38):
            pts=[pane(x/19-1,t/28) for x,t in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]]
            coord=[(x/38,t/28) for x,t in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]]
            g.face(pts[::-1],'Windshield',coord[::-1])
            g.face([p+V((0,.012,0)) for p in pts],'GlassInner',coord)
    band(edge,[p+V((0,.012,0)) for p in edge],'GlassInner')
    sweep(edge+[edge[0]],.020,'Graphite',24)
    path=[p+aft(p)*.010 for p in edge]
    sweep(path+[path[0]],.010,'Rubber',16)
    path=[p-aft(p)*.012 for p in edge]
    sweep(path+[path[0]],.012,'Steel',20)
    for s in (-1,1):
        for j,k in ((.09,.34),(.35,.63),(.64,.88)):
            ps=[pane(s,j+(k-j)*i/20)-V((s*.019,.014,0)) for i in range(21)]
            sweep(ps,.0065,'Amber',12)
        upper=V(upper_pin(s));match=pane(s,(.06-upper.z)/1.565)
        knee=V((s*.632,match.y-.039,match.z))
        sleeve(match-V((0,.013,0)),knee,.025,'Steel')
        sleeve(knee,upper,.027,'Steel')
        tube(upper-V((.053,0,0)),upper+V((.053,0,0)),.046,'Graphite',28)
        # Lower toggle handle and fulcrum are on the moving leaf.
        p=pane(s,.834)
        tube(p+V((0,-.020,-.025)),p+V((0,-.022,.019)),.026,'Steel',24)
        sleeve(p+V((0,-.03,0)),p+V((-s*.023,-.04,-.082)),.014,'Graphite')
        tube((s*.543,0,0),(s*.577,0,0),.039,'Steel',36)
        tube((s*.535,0,0),(s*.599,0,0),.023,'Chrome',32)
        rail([tuple(pane(s,.043)),(s*.549,-.072,-.01),(s*.559,-.014,-.002),(s*.559,0,0)],.017,'Steel')

def lamp_mount(s):
    # Twin triangular gussets transfer the load to the front face of the shoulder.
    cx=s*.932;cy=-.38
    for ofs in (-.062,.062):
        x=cx+ofs
        panel([(x,y,z) for y,z in [(-.423,1.521),(-.419,1.534),(-.206,1.525),(-.171,1.458),(-.2,1.413),(-.247,1.414)]],(1,0,0),.018,'Steel')
    # Machined annular socket with a rotating journal. Upper lip sits below the yoke crossbar.
    rings=[[V((cx+r*cos(i*tau/48),cy+r*sin(i*tau/48),z)) for i in range(48)]
           for z,r in ((1.524,.034),(1.524,.083),(1.538,.083),(1.538,.034))]
    for a,b in zip(rings,rings[1:]+rings[:1]):band(a,b,'Steel')
    rail([(cx,-.393,1.512),(s*1.025,-.325,1.476),(s*1.075,-.198,1.458),(s*1.035,.039,1.426)],.010,'Rubber')

def searchlight():
    for y1,y2,r,mat in ((-.125,-.105,.121,'Steel'),(-.106,-.053,.128,'Graphite'),(-.052,.029,.124,'Porcelain'),(.029,.068,.114,'Steel'),(.068,.087,.094,'Graphite')):
        tube((0,y1,0),(0,y2,0),r,mat,48)
    for y in (.039,.057):tube((0,y,0),(0,y+.007,0),.119,'Graphite',48)
    # Shallow spherical cap, continuous normals and a recessed bright aperture.
    rings=[]
    for i in range(11):
        r=.108*(1-i/11);y=-.125-.013*(1-(r/.108)**2)
        rings.append([V((r*cos(a*tau/64),y,r*sin(a*tau/64))) for a in range(64)])
    for a,b in zip(rings,rings[1:]):band(a,b,'LampGlass')
    g.face(rings[-1],'LampGlass')
    for k in range(6):
        a=k*tau/6;bolt((.115*cos(a),-.126,.115*sin(a)),r=.005)
    for s in (-1,1):
        tube((s*.114,0,0),(s*.146,0,0),.039,'Graphite',32)

def lamp_yoke():
    for s in (-1,1):
        panel([(s*.155,y,z) for y,z in [(-.033,.025),(.027,.033),(.039,.012),(.043,-.113),(.017,-.168),(-.016,-.167),(-.039,-.093),(-.041,.004)]],(s,0,0),.012,'Steel')
        bolt((s*.157,0,0),(s,0,0),.020)
        sleeve((s*.145,.007,-.153),(s*.028,0,-.181),.022,'Steel')
    tube((0,0,-.221),(0,0,-.196),.029,'Chrome',32)
    tube((0,0,-.202),(0,0,-.175),.071,'Graphite',40)
    tube((0,0,-.184),(0,0,-.174),.077,'Chrome',40)
    rail([(-.052,.006,-.181),(-.126,.050,-.156),(-.151,.065,-.103),(-.15,.065,-.035),(-.149,.029,0)],.008,'Rubber')

def armor_arm(part,s,w,d):
    fore=part=='Gauntlet'
    joint((0,0,0),.118 if fore else .135,.276)
    for k in (-1,1):
        x=w*.40*k
        panel([(x,y,z) for y,z in [(-.043,-.083),(.07,-.075),(.095,-.209),(.06,-.75),(.025,-.936),(-.064,-.895),(-.069,-.33)]],(k,0,0),.041,'Graphite')
    for z in (-.175,-.37,-.664,-.86):sleeve((-w*.57,.016,z),(w*.57,.016,z),.047,'Steel')
    servo((-s*w*.61,.072,-.134),(-s*w*.57,.082,-.878),.044)
    servo((s*w*.48,.123,-.276),(s*w*.45,.093,-.914),.039)
    for k in (-1,1):
        x=k*.098
        bearing_plate(x,.0,-.032,.102,.118,.044,k,'Steel')
    arm_pressing(part,s,w,d)
    for k in (-1,1):
        rail([(k*w*.37,-.062,-.71),(k*w*.38,-.039,-.808),(k*w*.32,.00,-.915)],.022,'Chrome')
    casting([(-.94,0,.008,w*.48,.073),(-.901,0,0,w*.63,.104),(-.857,0,.004,w*.62,.098)],'Steel')
    fluid([(s*w*1.09,.015,-.235),(s*w*1.16,.012,-.29),(s*w*1.17,-.051,-.426),(s*w*.98,-.045,-.606),(s*w*.61,.009,-.805)],.032,.22)

def foot_frame():
    casting([(-.078,0,.202,.166,.102),(-.045,0,.17,.225,.157),(.073,0,.113,.228,.156),(.149,0,.063,.169,.11)],'Graphite')
    # The heel is its own rocker. Only the replaceable shoes contact the floor.
    for s in (-1,1):
        casting([(-.140,s*.160,.266,.085,.074),(-.109,s*.165,.246,.095,.103),(-.060,s*.165,.215,.097,.104),(-.034,s*.165,.20,.080,.087)],'Steel')
        x=s*.183
        panel([(x,y,z) for y,z in [(.253,.062),(.18,.147),(.053,.163),(-.202,.072),(-.326,-.031),(-.307,-.078),(-.212,-.066),(.072,.015),(.23,-.009)]],(s,0,0),.07,'Graphite')
        sleeve((s*.163,-.23,.002),(s*.081,.06,.148),.045,'Steel')
        servo((s*.240,.143,.049),(s*.200,-.185,.055),.028)
        panel([(s*xx,y,z) for xx,y,z in [(.084,.23,.125),(.163,.24,.106),(.258,.155,.087),(.242,.035,.117),(.167,-.056,.21),(.082,.042,.218)]],(s*.33,.22,.92),.031,'Porcelain')
        bolt((s*.16,.118,.162),(s*.33,.22,.92),.014)
    for s in (-1,1):
        # Sloping instep cheeks leave a central inspection channel above the flexors.
        panel([(s*x,y,z) for x,y,z in [(.047,-.242,.079),(.135,-.236,.074),(.176,-.180,.097),(.151,-.040,.184),(.095,.001,.188),(.042,-.065,.165)]],(s*.18,-.55,.80),.025,'Porcelain')
        bolt((s*.100,-.123,.137),(s*.18,-.55,.80),.012)
        for y in (.20,.27):
            sleeve((s*.236,y,-.074),(s*.247,y,-.074),.015,'Steel')
    joint((0,.05,.145),.097,.429)
    tube((-.289,-.248,.004),(.289,-.248,.004),.046,'Chrome',32)
    for x in (-.27,-.096,.096,.27):
        panel([(x,y,z) for y,z in [(-.303,.020),(-.271,.065),(-.077,.107),(-.033,.055),(-.175,-.041),(-.274,-.044)]],(1,0,0),.020,'Steel')

def toe(index):
    spread=index-1
    # Each keyed pin is a separate service part. Outer shoes flare and terminate earlier.
    end=-.392+.043*abs(spread);offset=.030*spread
    def row(z,x,y,w,d):return (z,x,y,w,d)
    casting([row(-.144,offset,(end-.162)/2,.067,(-end-.162)/2),row(-.101,offset,(end-.145)/2,.079,(-end-.145)/2),row(-.068,offset,(end-.12)/2,.078,(-end-.12)/2)],'Steel')
    casting([(-.086,offset*.55,-.19,.078,.15),(-.042,offset*.45,-.158,.083,.154),(.034,0,-.081,.068,.084)],'Graphite')
    joint((0,0,0),.059,.123)
    # Two removable facets protect the toe link; vertical breaks expose the pin and contact pad.
    start=len(g.v)
    casting([(-.045,offset,-.216,.077,.115),(.008,offset,-.216,.077,.108),(.027,offset*.84,-.179,.063,.076),(.075,offset*.48,-.131,.049,.029)],'Graphite')
    # Individual folded plates bridge the inner drive, with an open seam at the strike face.
    for side in (-1,1):
        panel([(offset+side*x,y,z) for x,y,z in [(.013,-.303,.024),(.060,-.297,.022),(.082,-.261,.028),(.078,-.207,.051),(.055,-.139,.088),(.020,-.123,.093),(.009,-.166,.077)]],(side*.22,-.38,.90),.022,'Porcelain')
        # Flush black socket and bright six-sided retaining head on each sloped top.
        n=V((side*.20,-.46,.87)).normalized()
        bolt((offset+side*.044,-.194,.063),n,.013)
        panel([(offset+side*x,y,z) for x,y,z in [(.068,-.28,-.031),(.081,-.25,-.022),(.082,-.197,.009),(.083,-.215,.037),(.078,-.262,.023)]],(side,0,0),.009,'Steel')
    # Separate blunt steel striking shoe with a return under the leading edge.
    casting([(-.090,offset,-.323,.063,.034),(-.06,offset,-.322,.076,.040),(-.014,offset,-.316,.076,.036),(.013,offset,-.299,.066,.023)],'Steel')
    for k in (-1,1):
        tube((offset+k*.067,-.103,.011),(offset+k*.086,-.103,.011),.022,'Steel',24)
        bolt((offset+k*.087,-.103,.011),(k,0,0),.012)
    # Shorter outboard guards splay with the three contact shoes beneath them.
    for i in range(start,len(g.v)):
        x,y,z=g.v[i];splay=.072*spread*max(0,y-.066)
        g.v[i]=(x+splay,y*(1.-.075*abs(spread)),z)
    for y in (-.216,-.299):box((offset,y,-.125),(.160,.020,.025),'Graphite')
