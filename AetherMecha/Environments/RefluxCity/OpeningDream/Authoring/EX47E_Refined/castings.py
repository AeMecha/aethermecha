"""Cross-sections for serviceable steel frame and compound-formed removable armor."""
def cowl(rows,mat='Porcelain',wall=.024,segments=9):
 # Each ring section has its own angular cutback, radii and longitudinal center.
 shells=[]
 for depth in [0.,wall]:
  shell=[]
  for z,rx,ry,lo,hi,cy in rows:
   span=[]
   for i in range(segments+1):
    a=math.radians(lo+(hi-lo)*i/segments)
    span.append(V(((rx-depth)*sin(a),cy-(ry-depth)*cos(a),z)))
   shell.append(span)
  shells.append(shell)
 for k,rows2 in enumerate(shells):
  for a,b in zip(rows2,rows2[1:]):
   for i in range(segments):
    q=[a[i],a[i+1],b[i+1],b[i]]
    g.face(q if k else q[::-1],mat)
 a,b=shells
 for j in [0,-1]:
  for i in range(segments):g.face([a[j][i],b[j][i],b[j][i+1],a[j][i+1]],'Steel')
 for i in [0,-1]:
  for j in range(len(a)-1):g.face([a[j][i],a[j+1][i],b[j+1][i],b[j][i]],'Steel')
def panel(pts,normal,thickness,mat,bolts=()):
 normal=V(normal).normalized();p=list(map(V,pts))
 if (p[1]-p[0]).cross(p[2]-p[0]).dot(normal)<0:p.reverse()
 q=[v-normal*thickness for v in p];g.face(p,mat);g.face(q[::-1],'Graphite')
 for j in range(len(p)):g.face((p[j-1],q[j-1],q[j],p[j]),'Steel')
 for pt in bolts:bolt(pt,normal,.012)
def sleeve(a,b,r,m='Graphite'):
 a,b=map(V,(a,b));d=(b-a).normalized();tube(a,b,r,m,32)
 for st in [.08,.87]:
  p=a+(b-a)*st;tube(p,p+d*.024,r*1.12,'Steel',28)
def servo(a,b,r):
 a,b=map(V,(a,b));v=b-a;n=v.normalized()
 sleeve(a,a+v*.62,r);tube(a+v*.60,b-n*.025,r*.56,'Chrome',32)
 for p in [a,b]:
  tube(p-V((r*.78,0,0)),p+V((r*.78,0,0)),r*.96,'Steel',28)
  bolt(p+V((r*.78,0,0)),(1,0,0),r*.39)
def plate_outline(s,z,wide,depth):
 return [(s*x,y,z+dz) for x,y,dz in [(-wide*.82,-depth,.13),(wide*.52,-depth,.14),(wide*.93,-depth,.076),(wide*.85,-depth,-.044),(wide*.34,-depth,-.10),(-wide*.70,-depth,-.095),(-wide*.98,-depth,-.012)]]
def shoulder(s):
 joint((s*.867,.046,1.277),.184,.54)
 # Angular rear cast and rolled top box with a cutaway for the low-mounted gimbal.
 casting([(1.115,s*.944,.099,.142,.158),(1.23,s*.958,.09,.271,.298),(1.415,s*.971,.093,.290,.320),(1.552,s*.934,.087,.178,.20)],'Graphite')
 panel([(s*x,y,z) for x,y,z in [(.683,-.145,1.50),(.788,-.212,1.579),(1.088,-.205,1.558),(1.185,-.122,1.496),(1.158,.202,1.519),(1.060,.264,1.574),(.776,.254,1.579),(.699,.181,1.532)]],(0,0,1),.043,'Porcelain')
 panel([(s*x,y,z) for x,y,z in [(.753,-.239,1.48),(.817,-.266,1.535),(1.103,-.254,1.518),(1.201,-.225,1.42),(1.181,-.227,1.242),(1.103,-.245,1.185),(.808,-.258,1.222)]],(0,-1,0),.038,'Porcelain')
 if PASS>=2:
  vents(s*.972,-.284,1.368,.322,.196,4)
  for z,y in [(1.48,-.02),(1.28,.067)]:
   panel([(s*1.232,yy,zz) for yy,zz in [(y-.14,z+.004),(y-.096,z+.057),(y+.18,z+.071),(y+.235,z+.014),(y+.179,z-.072),(y-.106,z-.056)]],(s,0,0),.039,'Porcelain')
  for dx in [-.149,.151]:bolt((s*(.966+dx),-.267,1.487),r=.015)
def pelvis():
 # Bridge the keel down to the load-bearing hip pins with a fork and service saddle.
 casting([(-.242,0,-.215,.278,.265),(-.128,0,-.272,.453,.347),(.04,0,-.268,.517,.36),(.122,0,-.223,.432,.291)],'Graphite')
 for s in [-1,1]:
  tube((s*.27,-.19,-.055),(s*.61,.06,-.084),.117,'Steel',32)
  sleeve((s*.422,-.034,-.072),(s*.583,.051,-.08),.105)
  panel([(s*x,y,z) for x,y,z in [(.255,-.543,.132),(.438,-.532,.148),(.624,-.254,.011),(.598,-.191,-.111),(.471,-.247,-.139),(.294,-.492,-.028)]],(s*.47,-.76,.22),.035,'Porcelain')
def limb(part,s,w,d):
 leg=part in ['Thigh','Shin'];shin=part=='Shin';fore=part=='Gauntlet'
 # Recess the drive drum so the steel clevis carries the hinge, rather than an exposed oversized cylinder.
 joint((0,.015,-.014),w*(.68 if part=='Thigh' else .56),w*1.61)
 for sign in (-1,1):
  sleeve((sign*w*.46,.035,-.086),(sign*w*.33,.044,-.856),w*.238,'Graphite')
 casting([(-.935,0,.032,w*.44,d*.29),(-.79,0,.064,w*.54,d*.47),(-.33,0,.048,w*.60,d*.55),(-.095,0,.04,w*.49,d*.44)],'Steel')
 if leg:
  # Distinct cast hip fairing, floating lateral thigh splint and split greave.
  top=.98 if shin else 1.04
  cowl([(-.095,w*.76,d*.70,-44,43,.024),(-.185,w*1.03,d*.99,-71,74,.02),(-.325,w*1.015,d*top,-67,77,.01),(-.418,w*.94,d*.93,-39,50,.005)],'Porcelain')
  if shin:
   cowl([(-.377,w*.99,d*.99,-68,38,.005),(-.463,w*1.02,d*1.09,-84,43,.002),(-.654,w*.88,d,-72,37,.016),(-.765,w*.72,d*.78,-44,14,.022)],'Graphite')
   cowl([(-.405,w*1.06,d*1.01,-92,-44,.01),(-.504,w*1.04,d*1.04,-105,-38,.012),(-.714,w*.80,d*.83,-91,-46,.02),(-.789,w*.68,d*.69,-78,-56,.03)],'Porcelain')
   cowl([(-.767,w*.80,d*.75,-58,57,.013),(-.803,w*.87,d*.83,-67,68,.016),(-.891,w*.74,d*.72,-59,61,.024)],'Steel')
  else:
   cowl([(-.332,w*1.075,d*.98,-78,61,.012),(-.45,w*1.06,d*1.03,-94,72,-.005),(-.599,w*.95,d*.98,-80,59,-.004),(-.683,w*.81,d*.86,-56,26,.011)],'Porcelain')
   cowl([(-.579,w*.97,d*.80,71,128,.017),(-.666,w*.90,d*.80,51,143,.026),(-.786,w*.79,d*.66,65,130,.033)],'Steel')
  # Outer longitudinal cheek. The square service opening exposes the moving rods.
  for zz,rx,ry in [(-.242,w*1.06,d*.99),(-.475,w*1.02,d*.97)]:
   a=math.radians(s*49);bolt((rx*sin(a),.012-ry*cos(a),zz),(sin(a),-cos(a),0),.016)
 else:
  # Forearm splint has a long hazard insert and an open inside elbow.
  cowl([(-.105,w*.74,d*.69,-39,39,.01),(-.192,w*1.12,d*1.04,-64,71,0),(-.350,w*1.08,d*1.12,-69,75,-.014),(-.443,w*.98,d*1.01,-35,55,-.009)],'Porcelain')
  cowl([(-.365,w*1.11,d*1.07,-56,61,-.006),(-.469,w*1.07,d*1.12,-81,80,-.012),(-.666,w*.94,d*1.01,-72,63,.001),(-.752,w*.77,d*.83,-45,44,.007)],'Porcelain' if fore else 'Steel')
  if fore and PASS<5:
   hazard(0,-.27,-.50,.220,.25)
 if PASS>=2:
  servo((-s*w*.68,.117,-.185),(-s*w*.65,.104,-.89),.065 if leg else .045)
  # Parallel spindle, wiper and externally serviceable clevis.
  servo((s*w*.55,.148,-.302),(s*w*.53,.124,-.917),.052 if leg else .039)
  for yy in [-.009,.059]:
   rail([(-s*w*.84,yy,-.134),(-s*w*.83,yy+.022,-.312),(-s*w*.733,yy+.046,-.624),(-s*w*.48,yy+.037,-.811)],.015 if leg else .011,'Rubber')
  if leg:
   # Finned heat-rejection block around the outside/front of the shin or thigh.
   x=-s*w*.44;z=-.458 if shin else -.233;y=-d*(1.09 if shin else .97)-.012
   plate(x,y,z,.211 if shin else .183,.259 if shin else .177,'Graphite',clip=.21,depth=.103)
   for i in range(6 if shin else 4):
    t=z+(.093 if shin else .055)-i*.036
    plate(x,y-.003,t,.164 if shin else .14,.020,'Amber' if i%2==0 else 'Steel')
    box((x,y-.015,t+.011),(.178 if shin else .155,.049,.010),'Steel')
  else:
   for k in range(4):
    pos=(s*w*.73,-d*.68,-.241-.063*k)
    bolt(pos,(s*.7,-.71,0),.012)
  # A clevis and paired cylindrical seals at the lower articulation.
  for k in [-1,1]:
   panel([(k*w*.545,y,z) for y,z in [(-.041,-.756),(.098,-.737),(.146,-.824),(.093,-.934),(.028,-.951),(-.052,-.871)]],(k,0,0),.034,'Steel')
 if PASS>=3:
  # Long bends travel from the carrier behind the joint down to the fore-face return manifold.
  if leg:
   route=[(s*w*.44,.029,-.048),(s*w*.83,-.011,-.099),(s*w*1.04,-d*.62,-.181),(s*w*.93,-d*1.02,-.289),(s*w*.84,-d*1.15,-.465),(s*w*.74,-d*.976,-.642),(s*w*.63,-d*.79,-.778),(s*w*.42,-d*.45,-.864)]
   fluid(route,.049 if shin else .043,spacing=.207)
   if shin:
    rail([(s*w*.97,-d*.56,-.21),(s*w*1.036,-d*.91,-.274),(s*w*.96,-d*1.10,-.451),(s*w*.79,-d*.91,-.681)],.010,'Steel')
  else:fluid([(s*w*.65,.065,-.097),(s*w*1.16,.021,-.23),(s*w*1.17,-.051,-.426),(s*w*.98,-.045,-.606),(s*w*.61,.009,-.805)],.032,.22)
 else:
  rail([(s*w*.70,.04,-.13),(s*w*1.09,-.04,-.29),(s*w*.87,-.11,-.65),(s*w*.48,-.04,-.83)],.03,'Graphite')
def bearing_plate(x,cy,cz,ry,rz,hole,outward,mat):
 # An annular cheek carries load around a machined central inspection bore.
 outline=[(-1.,-.26),(-.94,-.62),(-.53,-.94),(.40,-1.),(.78,-.69),(.91,-.24),(.85,.48),(.50,.94),(-.37,1.),(-.83,.74)]
 source=[V((x,cy+y*ry,cz+z*rz)) for y,z in outline]
 inner=[V((x,cy+hole*y/math.hypot(y,z),cz+hole*z/math.hypot(y,z))) for y,z in outline]
 for i in range(len(source)):
  a,b=source[i-1],source[i];e,f=inner[i-1],inner[i];delta=V((-outward*.031,0,0))
  q=[a,b,f,e]
  if (b-a).cross(f-a).x*outward<0:q.reverse()
  g.face(q,mat);g.face([v+delta for v in q[::-1]],'Graphite')
  g.face([a,a+delta,b+delta,b],'Steel');g.face([e,f,f+delta,e+delta],'Chrome')
 for a in [.28,2.2,3.73,5.12]:
  bolt((x+outward*.003,cy+ry*.70*cos(a),cz+rz*.68*sin(a)),(outward,0,0),.013)
def side_guard(s,center,angle,points,m,depth=.024):
 c=V(center);a=math.radians(angle);normal=V((s*sin(a),-cos(a),0));tangent=V((s*cos(a),sin(a),0))
 poly=[c+tangent*u+V((0,0,h)) for u,h in points];panel(poly,normal,depth,m)
 return c,tangent,normal
def final_leg(part,s,w,d):
 shin=part=='Shin'
 # A split exterior yoke visibly wraps each end of the hinge; the slot stays open.
 for k in [-1,1]:
  bearing_plate(k*(.219 if shin else .237),.015,-.024,.138,.168,.061 if shin else .079,k,'Graphite' if k==-s else 'Steel')
  if k==s:
   x=k*(.226 if shin else .245)
   tube((x,.015,-.024),(x+k*.011,.015,-.024),.058 if shin else .073,'Graphite',36)
   tube((x+k*.014,.015,-.024),(x+k*.020,.015,-.024),.030,'Amber',28)
 if shin:
  # Faceted flaring knee brow leaves a dark crescent of the inset rotor behind it.
  panel([(-.147,-.164,.070),(.086,-.179,.095),(.165,-.157,.048),(.149,-.184,-.061),(.079,-.202,-.100),(-.092,-.202,-.095),(-.169,-.179,-.036)],(0,-1,.11),.037,'Steel')
  for k in [-1,1]:
   bolt((k*.121,-.190,-.008),(0,-1,0),.012)
  front([(-.111,.016),(.073,.034),(.100,.010),(-.084,-.007)],-.196,.008,'Graphite')
  cowl([(.013,w*.80,.159,-53,51,.014),(-.023,w*.89,.188,-69,65,.012),(-.088,w*.86,.192,-68,57,.016),(-.142,w*.66,.171,-36,37,.02)],'Steel',.025,8)
  # Shoulder of the external radiator, plumbed into the forward feed.
  center=(s*.207,-.183,-.523);outline=[(-.077,.146),(.064,.157),(.094,.115),(.094,-.118),(.045,-.173),(-.078,-.152),(-.093,.067)]
  c,t,n=side_guard(s,center,47,outline,'Steel',.044)
  side_guard(s,c+n*.012,47,[(-.061,.118),(.059,.118),(.064,-.120),(-.059,-.120)],'Graphite',.02)
  for i in range(7):
   z=.094-i*.032
   side_guard(s,c+n*.024,47,[(-.051,z-.006),(.050,z-.006),(.056,z+.006),(-.056,z+.006)],'Amber' if i%2==0 else 'Chrome',.012)
  route=[(-s*.104,.026,-.078),(-s*.155,-.065,-.137),(-s*.171,-.183,-.22),(-s*.130,-.225,-.34),(-s*.112,-.256,-.565),(-s*.115,-.204,-.676),(-s*.125,-.106,-.778)]
  fluid(route,.029,.255)
  # Long asymmetrical outer armor bridge, independent of the front radiator.
  side_guard(s,(s*.205,.084,-.526),98,[(-.060,.179),(.070,.201),(.130,.107),(.114,-.165),(.045,-.252),(-.045,-.184),(-.075,-.018)],'Porcelain',.030)
 else:
  # Paired cheek plates flank a service slot. The gear is readable from head-on.
  for side in [-1,1]:
   panel([(side*x,y,z) for x,y,z in [(.043,-.265,-.323),(.135,-.253,-.286),(.220,-.211,-.351),(.194,-.232,-.527),(.102,-.271,-.591),(.051,-.278,-.551)]],(side*.23,-.96,.03),.027,'Porcelain')
   bolt((side*.129,-.266,-.351),(side*.23,-.96,0),.013)
  sleeve((0,-.241,-.355),(0,-.260,-.573),.027,'Graphite')
  tube((0,-.257,-.524),(0,-.250,-.675),.019,'Chrome',28)
  c,t,n=side_guard(s,(s*.212,-.111,-.43),62,[(-.124,.123),(-.087,.213),(.092,.184),(.145,.095),(.097,-.181),(-.012,-.218),(-.101,-.115)],'Porcelain',.034)
  for xx,zz in [(-.078,.111),(.075,.104),(.040,-.129)]:
   bolt(c+t*xx+n*.002+V((0,0,zz)),n,.013)
  side_guard(s,(s*.153,-.231,-.554),37,[(-.064,.080),(.061,.104),(.077,-.032),(.011,-.109),(-.045,-.081)],'Steel',.022)
  # Concave open wishbone below the thigh shell, leaving the knee drive visible.
  for k in [-1,1]:
   servo((k*.148,.028,-.611),(k*.126,-.074,-.906),.039)
def final_arm(part,s,w,d):
 if part=='Gauntlet':
  center=(s*.202,-.130,-.493);poly=[(-.141,.133),(-.105,.197),(.089,.198),(.140,.142),(.115,-.145),(.040,-.207),(-.111,-.176),(-.152,-.086)]
  c,t,n=side_guard(s,center,54,poly,'Porcelain',.043)
  side_guard(s,c+n*.002,54,[(-.116,.111),(-.082,.153),(.090,.150),(.113,.109),(.092,-.122),(.036,-.169),(-.096,-.144)],'Stripe',.019)
  for k in range(3):
   z=.065-k*.078
   side_guard(s,c+n*.005,54,[(-.094,z-.035),(.074,z+.059),(.095,z+.025),(-.094,z-.077)],'Graphite',.005)
  for x,z in [(.084,.167),(-.095,.131),(.045,-.175)]:bolt(c+t*x+V((0,0,z))+n*.004,n,.011)
 else:
  # Front-facing forged plate, fastened separately from the outside biceps guard.
  panel([(s*x,y,z) for x,y,z in [(-.124,-.179,-.198),(-.055,-.232,-.175),(.123,-.205,-.22),(.150,-.193,-.303),(.089,-.221,-.418),(-.084,-.222,-.380)]],(0,-1,.09),.030,'Porcelain')
  for xx,z in [(-.045,-.225),(.082,-.312)]:bolt((s*xx,-.23,z),r=.012)
  # Three removable shoulder-side leaves overlap above the elbow swivel.
  for j in range(2):
   c,t,n=side_guard(s,(s*(.180-.013*j),-.080,-.254-j*.211),67,[(-.115,.115),(.059,.143),(.116,.086),(.091,-.091),(-.043,-.135),(-.108,-.054)],'Porcelain' if not j else 'Graphite',.026)
   bolt(c+n*.003+t*.047+V((0,0,.080)),n,.012)
def roof_and_rear():
 for s in [-1,1]:
  cowl_cover=[(s*x,y+.142,z) for x,y,z in [(.076,-.211,1.951),(.108,-.280,1.911),(.511,-.263,1.886),(.562,-.169,1.872),(.472,-.038,1.927),(.172,-.025,1.981)]]
  panel(cowl_cover,(0,-.20,.98),.032,'Graphite')
  rail([(s*.474,-.044,1.76),(s*.476,.053,1.82),(s*.362,.140,1.85),(s*.171,.228,1.824)],.034,'Steel')
  panel([(s*x,y,z) for x,y,z in [(.49,.59,1.383),(.58,.514,1.333),(.60,.58,1.008),(.52,.695,.934),(.465,.712,1.154)]],(s*.82,.57,0),.032,'Steel')
  for i in range(5):
   z=1.204-i*.058;box((s*.431,.747,z),(.072,.096,.020),'Graphite')
  for a,b in [((s*.148,.823,.545),(s*.385,.789,.311)),((s*.138,.834,.909),(s*.350,.769,1.18))]:sleeve(a,b,.026,'Steel')
  for xx,zz in [(s*.133,.47),(s*.128,.89)]:bolt((xx,.851,zz),(0,1,0),.019)
 # A shallow dark liner and two orange roof practicals frame the pilot at seated eye height.
 for s in [-1,1]:
  panel([(s*x,y,z) for x,y,z in [(.055,-.10,1.554),(.317,-.105,1.558),(.445,-.02,1.502),(.410,.24,1.414),(.121,.298,1.439)]],(0,-.12,-.99),.03,'Graphite')
  rail([(s*.071,-.114,1.544),(s*.264,-.115,1.547),(s*.373,-.084,1.515)],.012,'Amber')
 # Central diagnostic recess is part of the sealed thermal cassette.
 box((0,.858,.681),(.211,.027,.242),'Graphite')
 for j in range(5):
  for i in range(4):
   if abs(i-1.5)+abs(j-2)>3.1:continue
   box(((i-1.5)*.037,.877,.681+(j-2)*.036),(.026,.008,.021),'Amber' if (i+j)%3 else 'Steel')
