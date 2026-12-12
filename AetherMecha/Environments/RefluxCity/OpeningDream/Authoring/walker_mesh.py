"""Machined loader, articulated castings, and the Lantern Tenements maintenance landing. Units are metres."""
from pathlib import Path
from math import sqrt
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import boarding_stairs
from walker_hatch import pane,LUG_V,lower_pin
root=Path(__file__).resolve().parents[1]
shared=(root.parent/'DreamsTunnel/Authoring/tunnel.py').read_text()
# Weld adjacent facets, retaining hard machined corners and smoothing rolled steel.
builder=shared[:shared.index('def arch(')]
builder=builder.replace("obj=bpy.data.objects.new(name,mesh);", """import bmesh
  if not name.endswith(('Beam','Sump','Telemetry')):
   bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00003)
   for f in bm.faces:f.smooth=True
   for e in bm.edges:e.smooth=e.is_manifold and e.calc_face_angle(0.)<.54
   bm.to_mesh(mesh);bm.free();mesh.update()
  obj=bpy.data.objects.new(name,mesh);""")
builder=builder.replace("bpy.ops.export_scene.fbx(", """if not name.endswith(('Beam','Sump','Telemetry','Canopy')):
   mod=obj.modifiers.new('Forged edges','BEVEL');mod.width=.012;mod.segments=3;mod.limit_method='ANGLE';mod.angle_limit=.52;mod.harden_normals=True
   norm=obj.modifiers.new('Broad casting normals','WEIGHTED_NORMAL');norm.keep_sharp=True
  bpy.ops.export_scene.fbx(""")
builder=builder.replace('  bpy.ops.export_scene.fbx(', "  if name.endswith('_Stairs'):boarding_stairs.collision(name)\n  bpy.ops.export_scene.fbx(")
exec(builder)
out=root/'Source'/'Walker';out.mkdir(exist_ok=True)
def save(n):
    global g
    g.save('SM_Lantern_'+n);g=Batch()
def hull(rows,mat,n=24):
    """Elliptical armour pressings. Rounded rectangles leave broad worn face plates."""
    rings=[]
    for z,x,y,rx,ry in rows:
        rings.append([(x+rx*math.copysign(abs(cos(a))**.65,cos(a)),y+ry*math.copysign(abs(sin(a))**.65,sin(a)),z) for a in [2*pi*j/n for j in range(n)]])
    g.face(rings[0][::-1],mat);g.face(rings[-1],mat)
    for lo,hi in zip(rings,rings[1:]):
        for j in range(n):g.face([lo[j-1],lo[j],hi[j],hi[j-1]],mat)
def drum(x,y,z,r,width):
    for off,radius,m,length in [(0,r,'Iron',width),(-.5,r*.78,'TrainNickel',.045),(.5,r*.78,'TrainNickel',.045),(-.57,r*.34,'Brass',.055),(.57,r*.34,'Brass',.055)]:
        c=x+off*width;tube((c-length/2,y,z),(c+length/2,y,z),radius,m,24)
def rail(points,r=.038,mat='TrainNickel'):cable(points,r,mat,12)
g=Batch()
# All cab pieces share a pivot at the pelvic trunnion, 1.66m above the landing.
hull([(-.18,0,.09,.48,.40),(-.04,0,.07,.69,.53),(.20,0,.08,.66,.54),(.28,0,.08,.50,.43)],'RailSkirt')
hull([(.13,0,.27,.52,.33),(.28,0,.39,.67,.29),(.85,0,.49,.74,.29),(1.37,0,.54,.62,.30),(1.60,0,.49,.48,.27)],'TrainLivery')
hull([(-.19,0,-.15,.47,.62),(-.14,0,-.18,.58,.67),(-.085,0,-.14,.55,.66)],'TreadSteel')
# Upholstered chair, headrest and outboard load-bearing cheeks.
hull([(.26,0,-.02,.28,.28),(.32,0,-.04,.34,.32),(.39,0,-.04,.31,.29)],'CabLining')
box((0,.12,.91),(.61,.16,.76),'CabLining');box((0,.10,1.36),(.35,.16,.24),'CabLining')
for s in (-1,1):
    # One outboard roll hoop per cheek. The inboard channel is reserved for the hydraulic stroke.
    rail([(s*.81,-.54,.38),(s*.85,-.68,.75),(s*.85,-.57,1.28),
          (s*.80,-.42,1.61),(s*.68,-.26,1.73),(s*.42,.06,1.73)],.048,'RailSkirt')
    # A pair of lugs on the cheek carries the fixed trunnion just ahead of the shoulder casting.
    _,pin_y,pin_z=lower_pin(s)
    for x in (.595,.754):
        rail([(s*(x+.01),-.29,.49),(s*x,pin_y,pin_z)],.033,'Iron')
        tube((s*(x-.011),pin_y,pin_z),(s*(x+.011),pin_y,pin_z),.059,'RailSkirt',24)
    # Keep the structural cheeks below and outboard of the pilot's elbow envelope.
    hull([(.19,s*.48,-.14,.085,.25),(.29,s*.50,-.22,.12,.34),
          (.40,s*.51,-.28,.14,.38),(.49,s*.555,-.24,.10,.31),
          (.65,s*.590,-.16,.080,.25),(.78,s*.607,-.12,.066,.21)],'TrainLivery')
    # A low cantilever and socket support the grip without filling the pilot's forearm space.
    tube((s*.488,-.26,.357),(s*.308,-.344,.389),.028,'RailSkirt',24)
    tube((s*.480,-.404,.331),(s*.308,-.344,.389),.019,'Iron',18)
    tube((s*.308,-.344,.379),(s*.308,-.344,.413),.049,'RailSkirt',32)
    for j in range(3):
        rail([(s*(.63+.055*j),.62,.33),(s*(.81+.05*j),.85,.76),(s*(.91+.08*j),.72,1.52),(s*(1.+.04*j),.23,1.48)],.044,'Cable')
    for z in (.45,.67,.92,1.14):
        tube((s*.73,.29,z),(s*.77,.29,z),.071,'TrainNickel',12)
    hull([(1.16,s*.86,.04,.27,.39),(1.27,s*.88,.04,.40,.48),(1.48,s*.89,.05,.39,.45),(1.66,s*.88,.07,.28,.34)],'TrainLivery')
    hull([(1.59,s*.89,.07,.31,.36),(1.65,s*.89,.07,.29,.34),(1.69,s*.89,.07,.23,.26)],'Enamel')
    hull([(1.64,s*.89,-.11,.17,.22),(1.676,s*.89,-.19,.169,.22),
          (1.706,s*.89,-.26,.15,.16)],'RailSkirt')
    tube((s*.89,-.26,1.70),(s*.89,-.26,1.84),.132,'RailSkirt',32)
    tube((s*.89,-.26,1.82),(s*.89,-.26,1.875),.107,'TrainNickel',24)
    # Boxed optics with louvres and impact cage.
    # Exhaust separators behind the shoulder, spaced armour seams and fasteners.
    tube((s*.57,.49,.55),(s*.57,.51,1.77),.13,'RailOxide',20)
    for j in range(6):tube((s*.57,.51,1.44+j*.062),(s*.57,.51,1.47+j*.062),.169,'RailSkirt',20)
    for j in range(7):box((s*.45,.675,.65+j*.094),(.37,.06,.032),'TrainNickel')
rail([(-.50,-.31,1.58),(-.38,-.36,1.69),(.38,-.36,1.69),(.50,-.31,1.58)],.056)
# Bolted cheeks, side ventilation, sill and a recessed pressure gauge on each cheek.
for side in (-1,1):
    for j in range(6):
        y=-.19+j*.112
        box((side*1.257,y,1.432),(.024,.078,.107),'RailSkirt')
        rail([(side*1.273,y-.039,1.38),(side*1.273,y+.039,1.46)],.012,'Iron')
    for row in (0,1):
        for i in range(4):
            x=side*(.63+i*.138);z=1.29+.268*row
            tube((x,-.398,z),(x,-.424,z),.020,'TrainNickel',6)
    rail([(side*.57,.01,1.56),(side*.65,-.12,1.61),(side*1.14,-.16,1.61)],.026,'Iron')
    for z in (.52,1.08):
        tube((side*.56,-.56,z),(side*.595,-.58,z),.061,'Iron',20)
    for axis in range(4):
        x=side*(.34+.044*axis);rail([(x,-.66,.35),(x,-.67,.43)],.012,'TrainNickel')
# Narrow fascia with the unit stencil in the enamel sill.
box((0,-.764,-.09),(.61,.096,.145),'RailSkirt')
g.face([(-.27,-.816,-.14),(.27,-.816,-.14),(.27,-.816,-.037),(-.27,-.816,-.037)],'UnitID',[(1,0),(0,0),(0,1),(1,1)])
save('Carriage')
# Narrow, contoured rubber grips follow the inside of the operator's curled fingers.
# Both stick bases and the button follow the same cab transform, including during footfall.
for side in (-1,1):
    base=(side*.308,-.344,.411)
    tube(base,(side*.306,-.354,.440),.046,'Iron',32,.041)
    tube((side*.306,-.354,.437),(side*.294,-.371,.465),.039,'CabLining',32,.025)
    tube((side*.294,-.371,.463),(side*.250,-.452,.541),.014,'TrainNickel',28)
    tube((side*.250,-.452,.538),(side*.245,-.441,.562),.018,'RailSkirt',28,.0185)
    # Horizontal elliptical sections follow the hollow of the four unequal fingers.
    sections=[(.558,.245,-.441,.016),(.575,.243,-.444,.0220),
              (.593,.241,-.447,.0228),(.601,.2392,-.4505,.0230),
              (.6125,.2365,-.4532,.0226),(.6245,.2347,-.4581,.0224),
              (.6365,.2327,-.4604,.0222),(.6445,.2317,-.4624,.0221),
              (.6475,.2310,-.4628,.0205),(.6485,.2310,-.4628,.0188)]
    rings=[[(side*x+r*cos(2*pi*k/40),y+r*sin(2*pi*k/40),z) for k in range(40)]
           for z,x,y,r in sections]
    g.face(rings[0][::-1],'CabLining');g.face(rings[-1],'CabLining')
    for lower,upper in zip(rings,rings[1:]):
        for k in range(40):g.face([lower[k-1],lower[k],upper[k],upper[k-1]],'CabLining')
    if side<0:
        tube((side*.230,-.460,.646),(side*.230,-.460,.651),.008,'Iron',28,.006)
save('ControlSticks')
# A short switch collar is machined into the top of the starboard grip.
tube((0,0,-.004),(0,0,0.),.0094,'RailSkirt',32,.0087)
tube((0,0,-.0008),(0,0,.0005),.0070,'TrainNickel',32)
save('SwitchHousing')
tube((0,0,-.009),(0,0,-.0019),.0042,'Iron',28)
tube((0,0,-.002),(0,0,-.0005),.0064,'Enamel',32,.0057)
tube((0,0,-.0006),(0,0,0),.0057,'Enamel',32,.0037)
save('CloseSwitch')
# Telescoping lift struts run down the outer cheeks of the canopy.
# The cast eye pins are integral to the barrel and rod and rotate with their links.
drum(0,0,0,.064,.13)
# Revolve an open bore: the chrome rod actually nests inside the sleeve and packing gland.
rings=[(-.045,.047,'TrainLivery'),(-.090,.054,'TrainLivery'),(-.108,.056,'Enamel'),
       (-.132,.054,'Enamel'),(-.619,.054,'TrainLivery'),(-.635,.061,'Iron'),
       (-.674,.061,'Iron'),(-.688,.048,'Brass'),(-.688,.035,'Brass'),(-.061,.035,'RailSkirt')]
for (z,r,mat),(zz,rr,_) in zip(rings,rings[1:]):
    for j in range(32):
        u,v=2*pi*j/32,2*pi*(j+1)/32
        g.face([(r*cos(u),r*sin(u),z),(rr*cos(u),rr*sin(u),zz),
                (rr*cos(v),rr*sin(v),zz),(r*cos(v),r*sin(v),z)],mat)
save('HatchCylinder')
drum(0,0,0,.045,.105)
tube((0,0,-.035),(0,0,-.685),.030,'TrainNickel',32)
save('HatchRod')
# Compound curved triplex windscreen rotating into the cheek seals.
for iv in range(10):
 for ix in range(18):
    x=-1.+2*ix/18;v=iv/10;g.face([pane(x,v),pane(x+2/18,v),pane(x+2/18,v+.10),pane(x,v+.10)],'CabGlass')
for s in (-1,1):rail([pane(s,j/14) for j in range(15)],.028,'RailSkirt')
for v in (0,1):rail([pane(-1+2*j/16,v) for j in range(17)],.032,'TrainNickel')
for side in (-1,1):
    # Offset the moving eye onto the same plane as its lower trunnion.
    x,y,z=pane(side,LUG_V)
    tube((x,y,z),(side*.616,y,z),.045,'RailSkirt',24)
    tube((side*.607,y,z),(side*.735,y,z),.023,'TrainNickel',24)
drum(0,0,0,.082,1.07);save('Canopy')
# The shin guard nests inside the lower casting while the operator climbs in.
hull([(.006,0,-.57,.31,.13),(.12,0,-.65,.47,.135),(.34,0,-.71,.48,.117),(.49,0,-.73,.46,.10),(.57,0,-.71,.40,.085)],'TrainLivery')
for sign in (-1,1):
    for j in range(4):
        x=sign*(.16+j*.059)
        rail([(x,-.848,.28),(x+sign*.044,-.827,.39)],.010,'TrainNickel')
    rail([(sign*.33,-.67,.06),(sign*.47,-.75,.20),(sign*.46,-.76,.50)],.023,'Iron')
save('ShinGuard')
# Etched visor HUD, deliberately open across the face.
def hudline(x1,z1,x2,z2):
 a=pane(x1,z1);b=pane(x2,z2);rail([(a[0],a[1]-.009,a[2]),(b[0],b[1]-.009,b[2])],.004,'Telemetry')
for s in (-1,1):
 for k in range(9):
    z=.39+.031*k;hudline(s*.74,z,s*(.76+.10*(k%3==0)),z)
 hudline(s*.58,.36,s*.72,.36);hudline(s*.72,.36,s*.72,.405)
for j in range(6):hudline(-.80+j*.084,.72,-.75+j*.084,.72)
for j in range(14):
 aa=2*pi*j/18;bb=aa+2*pi/36;hudline(.45+.11*cos(aa),.69+.05*sin(aa),.45+.11*cos(bb),.69+.05*sin(bb))
save('Telemetry')
for part,rx,ry in [('Thigh',.237,.275),('Shin',.225,.224),('UpperArm',.202,.220),('Gauntlet',.247,.25)]:
    drum(0,0,0,.212 if part in ('Thigh','Shin') else .162,2*rx+.08)
    hull([(-.94,0,.02,rx*.66,ry*.63),(-.80,0,.04,rx*.84,ry*.78),(-.42,0,.02,rx,ry),(-.19,0,.01,rx*1.1,ry*1.15),(-.10,0,.02,rx*.85,ry*.90)],'TrainLivery')
    hull([(-.66,0,-ry*.68,rx*.76,.06),(-.53,0,-ry*.74,rx*.93,.09),(-.30,0,-ry*.84,rx*.87,.094),(-.22,0,-ry*.78,rx*.72,.066)],'Enamel')
    for s in (-1,1):
        tube((s*rx,.035,-.16),(s*rx*.84,.12,-.86),.036,'TrainNickel',14)
        for j in range(3):tube((s*(rx-.006),.0,-.24-j*.154),(s*(rx+.028),.0,-.24-j*.154),.034,'Brass',10)
    cable([(0,ry*.77,-.09),(.01,ry*1.28,-.28),(.02,ry*1.31,-.68),(0,ry*.7,-.9)],.046,'Cable',12)
    for sign in (-1,1):
        for j in range(3):
            x=sign*(rx-.045-j*.012);z=-.31-j*.132
            box((x,-ry*.96,z),(.045,.026,.016),'RailSkirt')
    save(part)
for s,n in [(-1,'Port'),(1,'Starboard')]:
    hull([(-.135,0,-.13,.32,.47),(-.085,0,-.15,.38,.54),(.035,0,-.13,.37,.51),(.17,0,-.05,.29,.32)],'RailSkirt')
    for j in (-1,0,1):
        hull([(-.095,j*.21,-.44,.122,.22),(.01,j*.21,-.43,.126,.22),(.10,j*.20,-.37,.103,.17)],'TrainLivery')
    drum(0,0,.09,.15,.56)
    for j in range(6):box((s*.354,-.52+.15*j,-.032),(.065,.081,.10),'TreadSteel')
    save('Foot'+n)
    # Inboard palms face each other. Fingers run from index at the front to ring
    # at the rear; the opposed thumb starts ahead of the index and hooks inward.
    def hinge(point,r,w):
        x,y,z=point
        tube((x,y-w/2,z),(x,y+w/2,z),r,'Iron',20)
        for face in (-1,1):tube((x,y+face*w*.49,z),(x,y+face*w*.57,z),r*.57,'Brass',16)
    def digit(a,b,r):
        tube(a,b,r,'TrainLivery',12,r*.87)
    hull([(-.235,0,-.013,.098,.160),(-.16,0,0,.128,.177),(-.062,0,.015,.115,.159),(.034,0,.029,.083,.115)],'TrainLivery')
    tube((s*.102,0,-.11),(s*.139,0,-.11),.096,'Iron',24)
    for j in range(3):
        y=-.112+.112*j;x=-s*.018
        p=(x,y,-.201);q=(-s*(.043+.008*j),y,-.304-.015*(j==1))
        r=(-s*(.108+.006*j),y,-.373-.013*(j==1));tip=(-s*.181,y-.008,-.37-.014*(j==1))
        for v,w in [(p,q),(q,r),(r,tip)]:digit(v,w,.047)
        for v,k in [(p,.052),(q,.042),(r,.035)]:hinge(v,k,.080)
        tube(r,tip,.038,'CabLining',10,.032)
    thumbroot=(-s*.049,-.146,-.092);thumbjoint=(-s*.132,-.205,-.160);thumbtip=(-s*.204,-.144,-.218)
    digit(thumbroot,thumbjoint,.062);digit(thumbjoint,thumbtip,.055)
    hinge(thumbroot,.058,.081);hinge(thumbjoint,.043,.067)
    tube(thumbjoint,thumbtip,.043,'CabLining',12,.034)
    save('Hand'+n)
# Free-hanging hydraulic whip between backpack and articulated elbow (one section per mesh).
tube((0,0,0),(0,0,-1),.043,'Cable',14);save('PressureHose')
tube((0,0,0),(0,0,-.54),.052,'RailSkirt',16);tube((0,0,-.54),(0,0,-1),.032,'TrainNickel',16);save('Piston')
# Landing at the foot of the front gallery, cantilevered into solid bedrock.
hull([(-.60,0,1,5.75,7.),(-.12,0,1,6.25,7.36),(-.02,0,1,6.25,7.36)],'CliffMasonry',32)
for j in range(-4,5):
 for k in range(-4,6):
    x=j*1.27;y=k*1.28+.50
    if abs(x)>4.5 and abs(y-1)>4.9:continue
    box((x,y,-.026),(1.259,1.263,.046),'Paving' if (j+2*k)%5 else 'TreadSteel')
# The work lights need a continuous receiving surface across the landing lip.
# Worn plates continue the approach past the curved masonry beneath them.
for j in range(-4,5):
    x=j*1.27
    for row in range(3):
        y=-5.90-row*1.28
        box((x,y,-.130),(1.259,1.267,.253),'RailSkirt')
        box((x,y,-.011),(1.248,1.258,.025),'Paving')
    if j in (-4,4):
        for k in range(5):
            y=-5.58-.70*k
            box((x,y,.005),(.108,.34,.007),'Ochre')
for x in (-4.99,-2.48,0,2.48,4.99):
    box((x,-6.93,-.32),(.13,3.66,.38),'RailSkirt')
for s in (-1,1):
    for j in range(8):
        y=-3.6+j*1.2
        tube((s*5.45,y,-.19),(s*5.45,y,.93),.046,'RailOxide',12)
    for z in (.47,.96):rail([(s*5.45,-3.6,z),(s*5.45,4.8,z)],.039,'TrainNickel')
    for y in (-3.3,.0,3.3):
        rail([(s*5.4,y,-.52),(s*3.5,y+4.3,-3.0),(s*2.5,y+8,-4.6)],.155,'RailOxide')
    box((s*3.2,3.85,1.85),(.36,.83,3.74),'RailSkirt')
    rail([(s*3.18,3.39,.10),(s*3.18,3.39,3.45),(s*2.42,3.39,4.10)],.10,'RailOxide')
    # A recessed fuse cabinet at each rail gives the service bay a working scale.
    x=s*3.92
    box((x,3.37,.53),(1.06,1.31,1.02),'TrainLivery')
    box((x,3.37,1.043),(1.105,1.36,.073),'RailSkirt')
    box((x,2.702,.54),(.96,.045,.84),'RailSkirt')
    for dx in (-.209,.209):
        bay=x+dx
        box((bay,2.674,.54),(.394,.047,.74),'Iron')
        for j in range(5):
            box((bay,2.642,.354+.060*j),(.262,.036,.019),'CabLining')
        box((bay+.106,2.638,.709),(.064,.044,.097),'RailSkirt')
        tube((bay+.106,2.612,.738),(bay+.106,2.607,.701),.015,'Brass',12)
    box((x-.205,2.643,.764),(.206,.017,.065),'TrainNickel')
    box((x+.212,2.642,.808),(.104,.018,.028),'Enamel')
    for dx in (-.40,.40):
        box((x+dx,3.37,.093),(.14,1.45,.12),'RailSkirt')
    for j in range(3):
        rail([(x+.15*j-.15,4.01,.81),(x+.15*j-.15,4.19,.71),(x+.15*j-.20,4.27,.16)],.022,'Cable')
for j in range(2):
    box((0,4.14+j*.29,4.0),(6.52,.22,.32),'RailOxide')
for x in [-2.8,-1.4,0,1.4,2.8]:box((x,3.84,3.81),(.63,.11,.062),'Amber')
# Permanent boarding steps and handholds enter the cab from its left shoulder.
for j in range(5):
    x=2.75+.052*j;rail([(x,3.8,.17),(x,2.8,.18),(x+.52,1.45,.12),(x+.68,.68,.072)],.026,'Cable')
# Ventilation and electrical switchgear line the back wall at working height.
for k in range(3):
    x=-2.6+k*.86
    hull([(.06,x,3.58,.40,.25),(.13,x,3.58,.43,.26),(1.56,x,3.60,.43,.26),(1.62,x,3.60,.38,.24)],'RailSkirt')
    box((x,3.31,.93),(.74,.025,1.07),'Iron')
    for row in range(8):box((x,3.277,.53+row*.052),(.51,.034,.018),'CabLining')
    box((x-.21,3.263,1.19),(.14,.033,.09),'CabDial')
    box((x+.15,3.24,.97),(.027,.068,.15),'TrainNickel')
for z,r in ((2.20,.155),(2.59,.105),(2.83,.052)):
    tube((-4.5,3.87,z),(4.65,3.87,z+.04),r,'RailOxide',28)
    for x in (-4.15,-3.26,-1.72,-.18,1.84,3.8):
        tube((x,3.87,z+.022),(x+.075,3.87,z+.022),r+.029,'Iron',24)
# The existing Relay blade hangs under the lip of the landing.
for x in (-.04,2.57):
    rail([(x,-4.94,-.23),(x,-5.89,-.39),(x,-6.06,-.84)],.086,'RailOxide')
    rail([(x,-3.81,-.45),(x,-6.05,-1.07)],.058,'Iron')
# A load-bearing return wall wraps the maintenance bay. Each camera can see the
# same conduit following the corner, including the side looking out over the lane.
def gallery_wall(start,end):
    dx=end[0]-start[0];dy=end[1]-start[1]
    length=math.hypot(dx,dy);ux,uy=dx/length,dy/length;angle=math.atan2(dy,dx)
    def place(s,inset,h):
        return (start[0]+ux*s-uy*inset,start[1]+uy*s+ux*inset,h)
    def panel(s,inset,h,width,thick,tall,mat):
        box(place(s,inset,h),(width,thick,tall),mat,angle)
    # The structure extends below the landing. Inside and exterior faces are closed.
    panel(length/2,-.24,.18,length+.04,.52,8.90,'TenementBrick')
    for z,thick,high in [(-1.65,.85,.42),(.27,.68,.53),(3.75,.75,.27),(4.64,.82,.30)]:
        panel(length/2,-.21,z,length+.04,thick,high,'CliffMasonry')
    count=max(1,round(length/2.75));bay=length/count
    for k in range(count):
        center=(k+.5)*bay
        panel(k*bay,.09,2.07,.17,.24,3.42,'RailSkirt')
        panel(k*bay,.14,.57,.32,.34,.42,'RailOxide')
        panel(center,.07,2.57,bay*.67,.13,1.02,'RailSkirt')
        panel(center,.145,2.57,bay*.59,.042,.77,'CabLining')
        for h in (2.33,2.48,2.63,2.78):
            panel(center,.178,h,bay*.59,.075,.034,'Iron')
        if k%2==0:
            panel(center,.155,3.29,.79,.17,.19,'RailSkirt')
            panel(center,.249,3.27,.62,.026,.055,'Amber')
        panel(center,.075,.91,bay*.54,.10,.23,'CliffMasonry')
    for height,radius,mat in [(1.24,.067,'RailOxide'),(1.45,.033,'Brass')]:
        tube(place(-.07,.235,height),place(length+.07,.235,height),radius,mat,20)
        for k in range(count):
            s=(k+.26)*bay
            tube(place(s-.045,.235,height),place(s+.045,.235,height),radius+.016,'Iron',16)

# Consistent winding puts the dressed faces into the room and onto the landing.
gallery_wall((5.96,-2.22),(5.96,4.80))
gallery_wall((5.96,4.80),(-5.78,4.80))
gallery_wall((-5.78,4.80),(-5.78,-8.22))
gallery_wall((-5.78,-8.22),(-2.30,-8.22))
save('ServiceLanding')
# Thin water skin; dynamic normals and finite expanding wavefronts come from the material.
for i in range(96):
 a=i*2*pi/96;b=(i+1)*2*pi/96
 def edge(t):
    k=1+.079*sin(5*t)+.048*cos(9*t);return (.12+1.98*k*cos(t),-1.8+1.91*k*sin(t),.005)
 g.face([(.12,-1.8,.005),edge(a),edge(b)],'SumpWater')
save('Sump')


box((0,0,0),(.51,.17,.29),'RailSkirt');box((0,-.08,0),(.47,.035,.22),'Brass')
for j in (-1,0,1):box((j*.144,-.106,0),(.115,.023,.166),'WorkLens')
for j in (-1,1):
    rail([(j*.25,-.115,-.15),(j*.25,-.115,.15)],.019)
    rail([(-.25,-.115,j*.15),(.25,-.115,j*.15)],.019)
save('Lamp')
box((0,0,6),(5.8,5.8,12.1),'AmberAir');save('Beam')

boarding_stairs.build(g,box,tube,rail,out/'Grab3D/industrial-stairs.glb')
save('Stairs')

# Two eroded buttresses of the gallery overhang frame the boarding approach.
for side,x1,y1,z1,x2,y2,z2,thick in [(1,5.42,7.6,10.3,4.75,.68,5.42,1.58),(-1,-3.25,7.9,8.65,-3.54,.33,3.44,1.24)]:
    prev=None
    for j in range(41):
        k=j/40;cx=x1+(x2-x1)*k+.32*sin(k*pi*1.6)*side
        cy=y1+(y2-y1)*k;cz=z1+(z2-z1)*k+.60*sin(k*pi)
        rr=.045+thick*(1-k)**.78
        row=[]
        for i in range(32):
            t=2*pi*i/32
            radius=rr*(1+.12*sin(5*t+1.8*k)+.07*sin(9*t-2*k)+.045*sin(3*t+8*k))
            row.append((cx+cos(t)*radius,cy+.30*radius*sin(t),cz+1.26*radius*sin(t)))
        if prev:
            for i in range(32):g.face([row[i-1],row[i],prev[i],prev[i-1]],'Flowstone')
        prev=row
    g.face(prev,'Flowstone')
save('BayRock')
