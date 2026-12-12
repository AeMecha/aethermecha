"""Load-carrying exterior pressings, in the cab and local joint coordinate systems."""
def shift_pickup(first,dx):
    for i in range(first,len(g.v)):
        x,y,z=g.v[i];g.v[i]=(x+dx,y,z)

def reinforce_palm(s):
    # The new casting extends around the original wrist and five finger pickups.
    casting([(-.195,s*.014,.001,.115,.169),(-.160,s*.014,.006,.134,.180),
             (-.094,s*.017,.014,.141,.179),(-.055,s*.014,.018,.123,.143)],'Graphite')
    for j in range(4):
        y=(j-1.5)*.081
        panel([(s*x,y+dy,z) for x,dy,z in [(.153,-.031,-.152),(.158,-.026,-.090),(.155,.020,-.071),(.149,.037,-.105),(.144,.026,-.164)]],(s,0,0),.025,'Steel')
    joint((0,.008,-.029),.104,.193)

def shoulder_bridge(s):
    # Return-folded bridge from the upper cab to the shoulder drive.
    outline=[(.580,-.125,1.429),(.809,-.181,1.519),(1.135,-.170,1.541),(1.282,-.101,1.447),
             (1.340,.116,1.384),(1.243,.308,1.446),(.938,.360,1.505),(.657,.269,1.447)]
    panel([(s*x,y,z) for x,y,z in outline],(0,0,1),.071,'Steel')
    # Outboard shoulder vane has two folded faces; its lower edge uncovers the elbow motor.
    side_guard(s,(s*1.346,.078,1.326),89,[(-.215,.124),(-.122,.206),(.147,.168),(.236,.088),(.213,-.105),(.142,-.148),(-.121,-.092)],'Porcelain',.043)
    for y,z in ((-.103,1.421),(.198,1.382),(.150,1.227)):bolt((s*1.344,y,z),(s,0,0),.014)
    boom((s*.62,.233,1.171),(s*1.067,.225,1.314),.144,.101,'Graphite')

def running_light(s):
    # Fixed navigation lights bed into the exchanger face below the rotating beam.
    x=s*1.076;y=-.319;z=1.482
    plate(x,y,z,.234,.064,'Graphite',.19,.065)
    plate(x,y-.0015,z,.202,.042,'Steel',.19,.010)
    plate(x,y-.004,z,.181,.029,'LampGlass',.15,.006)
    for k in (-1,1):bolt((x+k*.106,y-.001,z),(0,-1,0),.005)

def pelvic_forks():
    casting([(-.291,0,-.087,.298,.212),(-.201,0,-.088,.508,.273),(-.130,0,-.108,.517,.248),(-.071,0,-.105,.372,.186)],'Steel')
    for s in (-1,1):
        boom((s*.198,-.314,-.147),(s*.615,.008,-.063),.109,.129,'Graphite')
        joint((s*.563,.065,-.082),.138,.206)
        p=[(.257,-.672,.090),(.401,-.715,.118),(.592,-.512,.073),(.683,-.289,-.010),(.654,-.205,-.108),(.535,-.290,-.143),(.335,-.541,-.055)]
        panel([(s*x,y,z) for x,y,z in p],(s*.60,-.77,.20),.039,'Steel')
        panel([(s*x,y,z) for x,y,z in [(.352,-.649,.082),(.441,-.642,.104),(.603,-.452,.048),(.654,-.306,-.003),(.586,-.350,-.058),(.420,-.553,.002)]],(s*.61,-.77,.15),.021,'Porcelain')

def drive_guard(part,s,w,d):
    # A single longitudinal pressing shields the leading face on each link.
    fore=part=='Gauntlet';leg=part in ('Thigh','Shin')
    if leg:
        # Broad outboard plate leaves a longitudinal well for the coolant on the forward quarter.
        shin=part=='Shin'
        stations=[(-.16,.61,.10),(-.25,.93,.14),(-.37,1.,.15),(-.54,.94,.14),(-.71,.72,.10),(-.81,.49,.065)]
        strips=[]
        for z,f,b in stations:
            x=w*(.80+.23*f);cy=.054 if shin else .040
            strips.append([V((s*(x-.028),cy-b*.99,z+.003)),V((s*(x+.027),cy-b*.53,z)),V((s*(x+.038),cy+b*.40,z-.020)),V((s*(x-.014),cy+b*1.03,z-.041))])
    else:
        # Asymmetric diagonal folds read as one casting from shoulder to wrist.
        stations=[(-.184,.74,.86),(-.242,1.08,1.11),(-.354,1.17,1.20),(-.58,.99,1.18),(-.706,.69,.985),(-.82,.39,.83)] if fore else [(-.130,.69,.88),(-.230,1.01,1.09),(-.37,1.10,1.19),(-.51,1.00,1.16),(-.69,.58,.92)]
        strips=[]
        for z,ww,dd in stations:
            strips.append([V((s*w*ww*x,-d*dd*y,z+dz)) for x,y,dz in [(-.78,.69,.025),(-.45,1.035,.014),(.31,1.06,-.021),(.70,.90,-.042),(.94,.61,-.058)]])
    back=[[p+V((-s*.024,0,0) if leg else (0,.024,0)) for p in row] for row in strips]
    for idx in range(len(strips)-1):
        a,b=strips[idx:idx+2];c,e=back[idx:idx+2]
        for i in range(len(a)-1):
            q=[a[i],a[i+1],b[i+1],b[i]]
            if s==1:q.reverse()
            g.face(q,'Steel' if i==len(a)-2 and leg else 'Porcelain')
            inner=[c[i],e[i],e[i+1],c[i+1]]
            if s==1:inner.reverse()
            g.face(inner,'Graphite')
        for i in (0,-1):g.face([a[i],b[i],e[i],c[i]],'Steel')
    for a,b in ((strips[0],back[0]),(strips[-1],back[-1])):
        for i in range(len(a)-1):g.face([a[i],a[i+1],b[i+1],b[i]],'Steel')
    if not leg:
        for j in (1,len(strips)-2):
            p=strips[j][1];bolt(p,(0,-1,0),.013)
        if fore:
            # The stripe follows the diagonal outer facet of the pressing.
            for j in (2,3):
                a,b=strips[j],strips[j+1]
                def sample(t,h):return a[2].lerp(b[2],t).lerp(a[3].lerp(b[3],t),h)+V((s*.0015,-.0018,0))
                g.face([sample(.16,.03),sample(.38,.94),sample(.54,.94),sample(.32,.03)],'Stripe')

def shoe_and_heel(s):
    for k in (-1,1):
        # Rolled edge joins the broad ankle casting to a raised forefoot and heel rail.
        panel([(k*x,y,z) for x,y,z in [(.115,.175,.195),(.260,.149,.173),(.351,-.058,.138),(.372,-.217,.099),(.324,-.324,.085),(.244,-.274,.105),(.215,-.135,.148)]],(k*.55,-.09,.83),.035,'Porcelain')
        casting([(-.061,k*.210,.204,.084,.099),(-.018,k*.221,.218,.104,.123),(.071,k*.198,.190,.091,.102),(.113,k*.176,.153,.066,.072)],'Graphite')
        boom((k*.248,.259,.008),(k*.316,-.107,.093),.045,.052,'Steel')
        for y,z in ((.119,.158),(-.188,.102)):bolt((k*(.254 if y>0 else .340),y,z),(k*.3,0,.95),.011)

def heat_cassette():
    # Centrally shielded power cassette between separate serviceable exchanger banks.
    outline=[(-.193,.405),(-.242,.498),(-.216,.986),(-.132,1.123),(.126,1.123),(.223,1.004),(.247,.516),(.167,.407)]
    panel([(x,.892,z) for x,z in outline],(0,1,0),.085,'Steel')
    panel([(x,.903,z) for x,z in [(-.18,.512),(-.176,.872),(-.129,.984),(.088,1.012),(.165,.937),(.183,.509),(.098,.461),(-.108,.461)]],(0,1,0),.027,'Porcelain')
    for x,z in ((-.145,.529),(.141,.535),(-.123,.899),(.105,.925)):bolt((x,.906,z),(0,1,0),.012)
    def label(x,y,z,w,h,mat):
        p=[(x+dx*w,y,z+dz*h) for dx,dz in [(-.5,-.5),(-.5,.5),(.5,.5),(.5,-.5)]]
        g.face(p,mat,[(0,1),(0,0),(1,0),(1,1)])
    label(0,.906,.720,.097,.084,'Warning')
    for s in (-1,1):
        # Louver cheeks retain a protected side channel to the lower manifold.
        panel([(s*x,y,z) for x,y,z in [(.232,.813,1.198),(.338,.864,1.152),(.458,.841,1.064),(.464,.838,.382),(.392,.855,.307),(.294,.844,.368),(.310,.848,.989)]],(s*.3,.95,0),.052,'Graphite')
        for j in range(7):
            z=.465+j*.077
            panel([(s*x,y,z+h) for x,y,h in [(.300,.852,.017),(.415,.864,.009),(.421,.858,-.013),(.317,.842,-.018)]],(0,.84,.53),.014,'Steel')
        for j in range(3):box((s*(.053+j*.026),.910,.552),(.014,.009,.010),'Amber')
        boom((s*.435,.68,1.11),(s*.703,.48,1.30),.083,.124,'Steel')

def cockpit_quarter(s):
    # A cold-formed fixed cheek spans the distance from the forward glazing to the cab.
    # Its front hem follows the seal, allowing the glass leaf to leave the frame freely.
    rows=[]
    for t,aft_depth in ((.145,.093),(.222,.180),(.349,.240),(.493,.195),(.592,.100)):
        edge=V(PIVOT)+pane(s,t)+aft(pane(s,t))*.128
        edge.x=s*min(abs(edge.x),.566);edge.y+=.043
        rows.append([edge+V((s*dx,dy,dz)) for dx,dy,dz in [(.002,0,0),(.024,.039,-.004),(.049,aft_depth*.82,-.022),(.028,aft_depth,-.027)]])
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        for i in range(3):
            panel([a[i],a[i+1],b[i+1],b[i]],(s,0,.06),.012,'Graphite' if i==0 else 'Steel')
    for row in (rows[1],rows[-2]):bolt(row[2],(s,0,0),.011)

def rear_feed_terminal(s):
    # Strain relief around the live supply at the rear shoulder pickup.
    boom((s*.39,.624,1.108),(s*.70,.473,1.236),.111,.119,'Graphite')
    boom((s*.68,.468,1.232),(s*.834,.419,1.253),.090,.097,'Steel')
    panel([(s*x,y,z) for x,y,z in [(.454,.717,1.145),(.539,.707,1.233),(.743,.530,1.310),(.850,.472,1.278),(.823,.464,1.224),(.635,.550,1.163)]],(s*.46,.80,.36),.024,'Porcelain')
    for x,y,z in ((.532,.695,1.182),(.761,.523,1.266)):bolt((s*x,y,z),(s*.40,.83,.38),.009)
