from shape import *
import random
random.seed(8)
root=Path('/mnt/MECHA/AetherMecha/Environments/RefluxCity/MaintenanceRoom/JaysQuarters/Modules');root.mkdir(exist_ok=True,parents=True)
items=[]
def start(key,title,origin,sec,collision=True):
 global m,B,T,O,L
 if 'm' in globals():items.append(m.save(root))
 m=Mesh(key,title,origin,sec,collision);B=m.box;T=m.tube;O=m.oval;L=m.revolve
def plate(c,w,h,t,side=1,lit=False):
 x,y,z=c;B('Rubber',(x,y,z),(w+2,1.3,h+2),.4);m.card('Display' if lit else 'Ink',(x,y+side*.69,z),(side,0,0),(0,0,1),w,h,t)
def handle(x,y,z,w=10,side=1,mat='Brass'):
 T(mat,[(x-w/2,y,z),(x-w/2,y+side*2.6,z),(x+w/2,y+side*2.6,z),(x+w/2,y,z)],.65,8)
def stand(x,y,z,r=3):
 T('Steel',[(x,y,2),(x,y,z)],r,10);T('Rubber',[(x,y,1),(x,y,4)],r+1,12)
def drawer(x,y,z,w,h,side=1,tint='Paint'):
 B(tint,(x,y,z),(w,2.3,h),.7);handle(x,y+side*1.5,z+.7,min(w*.36,12),side)
def neon(x,y,z,w,side,hue):
 B('Iron',(x,y,z),(w+7,7,8),1.1);yy=y+side*5;T(hue,[(x-w/2,yy,z),(x+w/2,yy,z)],1.45,12)
 for xx in [x-w/2,x+w/2]:B('Rubber',(xx,yy,z),(3,5.3,5),.65)
 for xx in np.linspace(x-w/2+5,x+w/2-5,max(2,int(w/22))):
  T('Steel',[(xx,y,z-4),(xx,yy+side*3,z-3),(xx,yy+side*3,z+3),(xx,y,z+4)],.38,6)
def mug(x,y,z):
 L('Enamel',(x,y),[(.1,.1,z),(4.2,4.2,z),(4.7,4.7,z+9),(4.05,4.05,z+9),(3.9,3.9,z+.8),(.1,.1,z+.8)],20)
 T('Brass',[(x+4,y,z+7.7),(x+6.7,y,z+7.6),(x+7.7,y,z+5.8),(x+7.4,y,z+3.5),(x+4.4,y,z+2.6)],.65,8)
def jar(x,y,z,r,h,mat='Brass'):
 L(mat,(x,y),[(.1,.1,z),(r-.5,r-.5,z),(r,r,z+1),(r,r,z+h-1),(r-.5,r-.5,z+h),(.1,.1,z+h)],18)
 T('Steel',[(x,y,z+h),(x,y,z+h+1.3)],r,16)
def basin(x,y,z,rx,ry,mat='Enamel'):
 L(mat,(x,y),[(1,1,z-20),(rx*.64,ry*.64,z-16),(rx,ry,z-1),(rx,ry,z),(rx-1.7,ry-1.7,z+.2),(rx*.74,ry*.74,z-10),(3,3,z-14)],36)
 T('Steel',[(x,y,z-14.3),(x,y,z-13.8)],3,16)
def faucet(x,y,z,side):
 T('Steel',[(x,y,z),(x,y,z+15),(x,y+side*2,z+18),(x,y+side*10,z+18),(x,y+side*12,z+16),(x,y+side*12,z+13)],1.3,12)
 for dx in [-7,7]:T('Brass',[(x+dx,y,z),(x+dx,y,z+3)],2.3,10)
# structural interior panels, recessed service spine and perforations
start('CastLining','Cast lining and service channels',(190,0,0),'Structure',False)
B('Concrete',(195,0,-.26),(830,473,.6));B('Concrete',(195,0,320),(830,474,1.3))
for side in [-1,1]:
 y=side*236
 for a,b in zip([-211,-97,20,137,254,371,488],[-98,19,136,253,370,487,607]):
  B('Concrete',((a+b)*.5,y,156),(b-a,1.9,309),.6)
  for x in (a+5,b-5):
   for z in [17,152,288]:T('Oxide',[(x,y-side*.9,z),(x,y-side*1.07,z)],1.15,9)
 B('Iron',(195,side*233,10),(826,4,17),.45)
 for x in range(-148,600,116):B('Iron',(x,y-side*2,286),(2.3,3.5,44),.45)
for y in (-174,-58,58,174):B('Concrete',(-210,y,158),(1.6,115,315),.5)
start('ServiceGrilles','Flush steel floor grilles',(195,0,0),'Structure',False)
for yy in (-69,68):
 for xx in range(-175,590,75):
  B('Rubber',(xx,yy,.47),(73,39,.75)); 
  for y in [yy-18.8,yy+18.8]:B('Iron',(xx,y,1.1),(73,1.8,1.8))
  for x in [xx-35.5,xx+35.5]:B('Iron',(x,yy,1.1),(2,36,1.8))
  for x in np.arange(xx-32,xx+34,4.1):B('Steel',(x,yy,1.1),(1.02,34.8,1.38))
  for y in [yy-9,yy,yy+9]:B('Oxide',(xx,y,.84),(69,.8,.8))
# Inspection covers and expansion joints sit flush above the collision deck.
for x in (-107,48,207,372,532):
 for lo,hi in [(-231,-90),(-48,47),(90,231)]:B('Oxide',(x,(lo+hi)/2,.13),(.52,hi-lo,.20))
for y in [-142,132]:B('Oxide',(191,y,.13),(812,.5,.2))
for xx,yy in [(499,-2),(-40,5)]:
 B('Rubber',(xx,yy,.3),(64,44,.4),.12);B('Iron',(xx,yy,.68),(62.5,42.5,.55),.18)
 for x in [xx-27.5,xx+27.5]:
  for y in [yy-18,yy+18]:T('Steel',[(x,y,.89),(x,y,1.14)],1.15,7)
 for x in [xx-18,xx+18]:
  B('Rubber',(x,yy,1),(3.4,10,.23),.07);B('Brass',(x,yy,1.16),(1.25,6.7,.25),.09)
for yy in [-116,109]:
 for i in range(6):
  x=568+i*5
  m.face('Tape',[(x-1.2,yy-6,.20),(x+1,yy-6,.20),(x+5.4,yy+6,.20),(x+3.1,yy+6,.20)],(0,0,1))
# salvage bunk and bedding
start('RailBunk','Rail berth with underbed kit',(161,-178,0),'Berth')
for x in (57,260):
 for y in [-221,-132]:stand(x,y,59,2.4)
for y in [-224,-130]:
 B('Iron',(159,y,38),(212,5,10),1);B('Brass',(159,y,42.5),(212,5.2,1.1))
for x in (55,263):
 B('Paint',(x,-177,49),(5,97,20),1);T('Iron',[(x,-224,46),(x,-224,65),(x,-221,69),(x,-134,69),(x,-130,65),(x,-130,46)],2,12)
for x in range(65,258,15):B('Wood',(x,-177,39),(9,88,4))
for x,w in [(103,66),(192,78)]:
 B('Paint',(x,-176,16.5),(w,65,29),2.2);B('Steel',(x,-176,29.4),(w+1.2,66,4),.9)
 for xx in [x-w*.31,x+w*.31]:B('Brass',(xx,-142,25),(4,2.4,7),.5)
 handle(x,-142,19,14)
# Off-shift work boots, scuffed toes pointing into the aisle.
for x,y,ang in [(285,-191,-.08),(303,-185,.12)]:
 O('Rubber',(x,y+4,3.4),(7,13.2,2.6),.63,22,8,ang)
 O('Twill',(x,y+5,7.4),(6.8,12,5.5),.72,22,9,ang)
 L('Quilt',(x,y-1.5),[(6,7.1,7),(6.7,7.6,12),(5.6,6.2,17),(5.9,6.6,22),(5.3,6,23),(4.8,5.5,22),(4.8,5.4,17)],20)
 T('Rubber',[(x,y-1.5,16.6),(x,y-1.5,17.2)],4.8,18)
 for k in range(3):
  z=12+k*2.5;T('Tape',[(x-3.1,y+5.2,z+1),(x+3.1,y+5.2,z-1)],.39,6)
  T('Tape',[(x+3.1,y+5.25,z+1),(x-3.1,y+5.25,z-1)],.39,6)
start('BerthTextiles','Canvas quilt and paired pillows',(160,-178,50),'Berth',False)
B('Sheet',(159,-177,49.5),(204,90,18),6)
# soft pillows use a shallow crown and compressed rim
def pillow(x,y,ang,r):
 ca,sa=cos(ang),sin(ang)
 def rub(a,b,side):
  dx=r[0]*a*(1-.15*abs(b)**5);dy=r[1]*b*(1-.13*abs(a)**6)
  crown=max(0,(1-a*a)*(1-b*b));wr=.42*(sin(20*a+4*b)+.65*sin(18*b-3*a))*(max(abs(a),abs(b))**3)
  z=62.0+side*(.55+r[2]*crown**.68)+wr+.65*sin(a*2+b)*max(abs(a),abs(b))**4
  return vec([x+ca*dx-sa*dy,y+sa*dx+ca*dy,z])
 coords=np.linspace(-1,1,25)
 for side in [-1,1]:
  for a,b in zip(coords,coords[1:]):
   for c,e in zip(coords,coords[1:]):
    ab=[(a,c),(b,c),(b,e),(a,e)];pts=[rub(s,t,side) for s,t in ab];ns=[]
    for s,t in ab:
     du=rub(s+.0007,t,side)-rub(s-.0007,t,side);dv=rub(s,t+.0007,side)-rub(s,t-.0007,side);ns.append(unit(np.cross(du,dv))*side)
    m.face('Sheet',pts,np.mean(ns,0),[(s*1.1,t*1.3) for s,t in ab],ns)
 outline=[(s,-1) for s in coords]+[(1,t) for t in coords[1:]]+[(s,1) for s in coords[-2::-1]]+[(-1,t) for t in coords[-2::-1]]
 mid=lambda a,b:(rub(a,b,1)+rub(a,b,-1))*.5
 T('Sheet',[mid(s,t) for s,t in outline],.64,8)
for x,y,ang,r in [(80,-196,-.10,(21,23.3,8.8)),(86,-154,.15,(21,20.6,7.8))]:pillow(x,y,ang,r)
# blanket top, soft side drape, folded-back hem and hand-quilted channels
def cloth(u,v):
 x=107+149*u+2.4*sin(4.7*v+.8)*(1-u)**3
 y=-177+53*v+.95*sin(9*u+v)*abs(v)**4
 dr=max(0,(abs(v)-.855)/.145);z=64.1-17.5*dr**1.6+1.6*sin(14*u+v*3)+1.0*sin(26*u-v*4)+.72*cos(14*v+u*3)+2.5*math.exp(-((u-.085)/.045)**2)-1.7*u**13
 return np.array([x,y,z])
for i in range(46):
 for j in range(28):
  a,b=i/46,(i+1)/46;c,e=-1+2*j/28,-1+2*(j+1)/28
  pts=[cloth(a,c),cloth(b,c),cloth(b,e),cloth(a,e)]
  n=np.cross(pts[1]-pts[0],pts[-1]-pts[0]);m.face('Tape' if i in (1,2,4,43) else 'Quilt',pts,n)
for j in [-.72,-.43,-.14,.15,.44,.73]:T('Quilt',[cloth(i/42,j)+[0,0,.18] for i in range(43)],.10,5)
for j in [-1,1]:T('Tape',[cloth(i/40,j) for i in range(41)],.55,7)
# bedside cabinet alarm and shelf
start('Bedside','Alarm clock, nightstand and berth shelf',(25,-186,0),'Berth')
B('Wood',(24,-185,34),(52,66,57),2);B('Iron',(24,-185,62),(55,67,4),.9);drawer(24,-151,46,46,18);drawer(24,-151,20,46,26)
B('Paint',(22,-181,70.5),(31,14,13),1.6);plate((22,-173.6,71),25,9,1,1,True)
for x in [15,21,29]:B('Brass',(x,-178,77.6),(3.8,3,1.2),.35)
T('Rubber',[(20,-187,69),(22,-199,68),(48,-205,64),(51,-211,47),(49,-224,29)],.55,7)
mug(8,-204,64)
B('Wood',(135,-221,149),(141,25,4),1.1)
for x in (80,187):T('Iron',[(x,-232,128),(x,-211,146),(x,-232,146)],1,8)
for k in range(5):B(['Quilt','Ash','Wood'][k%3],(88+4*k,-222,161),(3.6,14,19+k%3),.45)
plate((157,-232,200),66,36,7);plate((217,-232,181),28,25,8);plate((36,-232,135),39,20,2)
neon(131,-231,171,69,1,'Amber')
# consoles workbench with drawers, tool wall and desktop items
start('RepairBench','Steel repair bench and parts drawers',(421,-190,0),'Workshop')
B('Wood',(433,-198,91),(215,71,6),1.4);B('Iron',(433,-165,86),(216,5,7),.8)
for x in (331,533):
 for y in (-225,-169):stand(x,y,89,3)
B('Paint',(351,-201,45),(47,59,80),1.8)
for iz in range(5):drawer(351,-170,15+iz*14.3,42,13)
B('Iron',(500,-205,36),(57,47,3),.6)
B('Iron',(436,-232,147),(208,4,95),1.2)
for x in range(342,534,8):
 for z in range(104,193,8):B('Rubber',(x,-229.8,z),(1.35,.4,1.35))
plate((348,-228.5,180),36,13,15)
for i in range(5):
 x=335+i*8;z=148+3*sin(i);T('Steel',[(x,-226,z),(x,-226,z+15)],1.15,10);T('Brass' if i%2 else 'Tape',[(x,-226,z-3),(x,-226,z+6)],1.8,9)
for i in range(3):
 x=473+i*10;z=130+i*4;T('Steel',[(x,-225,z),(x,-225,z+21),(x-3,-225,z+23),(x-3.5,-225,z+27)],1.25,8);T('Steel',[(x,-225,z+21),(x+3,-225,z+23),(x+3.5,-225,z+27)],1.25,8)
plate((510,-228,171),35,25,9)
neon(435,-229,203,133,1,'Mint')
# parts organizer on desktop right
B('Paint',(510,-215,116),(53,31,43),1.3)
for j in range(4):
 for i in range(4):
  x=491+i*12.6;z=100.8+j*9.7;B(['Steel','Paint','Oxide'][(i+j)%3],(x,-198.7,z),(11.7,2.6,8.5),.45);B('Bone',(x,-197.2,z+.8),(5.5,.4,2));B('Rubber',(x,-196.8,z-1.9),(7,1.2,.9))
plate((510,-215,140),42,6,6)
mug(473,-180,94)
for x,y in [(343,-190),(349,-195),(356,-187)]:jar(x,y,94,2.9,4.7)
# soldering iron, handle and flexible lead
T('Brass',[(362,-182,96),(375,-185,96)],1.2,9);T('Steel',[(375,-185,96),(383,-187,95)], [.8,.15],8)
T('Rubber',[(362,-182,96),(359,-178,95),(352,-177,95),(350,-182,95),(356,-190,95),(373,-196,95)],.48,7)
start('ServicePC','Salvaged diagnostics PC with mechanical keyboard',(417,-195,94),'Workshop',False)
B('Paint',(418,-205,97),(49,31,5),1.2);B('Steel',(417,-209,104),(17,18,12),2)
B('Paint',(417,-209,125),(55,36,40),3.2);B('Rubber',(417,-189.5,126),(51,4,35),1.5)
plate((415,-186.9,127),42,26,0,1,True)
for x in [436.8,439.5]:B('Brass',(x,-185.5,113.5),(1.6,1,1.6),.3)
for x in range(396,438,3):B('Rubber',(x,-210,145.2),(1.1,13,.5))
B('Rubber',(415,-174.5,95.6),(48,16,3),.8)
for r in range(5):
 count=14 if r<4 else 8
 for j in range(count):
  if r==4:
   offs=[0,3,6,17.6,29,32.5,36.5,40.1][j];wid=18.5 if j==3 else 2.7
  else:offs=j*3.02+(.35 if r%2 else 0);wid=2.55
  B('Bone' if (r==0 and j<3) or j==13 else ('Ash' if r==0 else 'Key'),(395+offs,-180+r*2.78,97.6),(wid,2.3,1.3),.28)
O('Rubber',(447,-174,96),(3.3,5,2),.82,14,7);T('Rubber',[(447,-178,95),(448,-184,95),(444,-193,95),(434,-198,97)],.45,7)
# perforated tower below right
B('Paint',(497,-196,54),(26,40,33),1.4);B('Rubber',(497,-175,54),(23,2.2,30),.7)
for z in range(44,58,2):B('Steel',(497,-173.6,z),(16,.6,.65))
B('Mint',(505,-173.4,65),(1.1,.8,1.1));B('Iron',(496,-173.5,63),(14,.8,2))
start('WorkshopStool','Reupholstered machinist stool',(414,-122,0),'Workshop')
for a in range(4):
 t=pi*.25+a*pi/2;T('Iron',[(414+19*cos(t),-124+19*sin(t),1.8),(414+11*cos(t),-124+11*sin(t),37)],1.65,10)
L('Steel',(414,-124),[(14,14,16),(15,15,16.8),(15,15,18),(14,14,18.2)],24)
T('Iron',[(414,-124,36),(414,-124,42)],4,12);O('Quilt',(414,-124,44),(20,20,5),.63,25,9)
start('KitLocker','Open kit locker with coats and folded workwear',(155,199,0),'Wardrobe')
for x in [80,228]:B('Paint',(x,201,103),(4.3,66,200),1)
B('Iron',(154,232,103),(149,5,201),1.2)
for z in (10,46,182,204):B('Paint',(154,201,z),(151,65,4),1)
T('Brass',[(83,199,171),(225,199,171)],1.4,12)
for k in range(4):
 B(['Ash','Quilt','Olive','Twill'][k],(111,195,51+k*3.8),(44-k,32,4.6),1.5)
for x in [170,192]:
 B('Wood',(x,201,25),(18.5,39,25),1.3);B('Steel',(x,180.5,27),(8,1.2,3.3),.4)
for k in range(2):B('Sheet' if k==0 else 'Olive',(120,205,188+k*4.1),(46,29,4.4),1.7)
B('Paint',(189,200,192),(28,39,13),1.3);plate((155,168.6,203),52,9,13,-1)
for idx,(x,y,mat,length) in enumerate([(107,199,'Olive',62),(133,206,'Twill',69),(158,198,'Ash',58),(187,205,'Quilt',72),(206,196,'Twill',54)]):
 # coat on a wire hanger, with a flared hem, dropped shoulders and hanging sleeves
 T('Brass',[(x-2,199,169),(x-2,199,173),(x,199,175),(x+2,199,172),(x,199,165),(x,y,161)],.55,8)
 T('Steel',[(x,y,161),(x-12,y,154),(x+12,y,154),(x,y,161)],.5,6)
 if idx==2:
  # Worn bib overalls hung by the straps, with two separate tapered legs.
  for side in (-1,1):
   T('Tape',[(x+side*8,y,157),(x+side*7,y-1,151),(x+side*5,y-3.3,142)],1.15,9)
   T('Twill',[(x+side*5.5,y,119),(x+side*5.9,y+.1,109),(x+side*6.8,y-1,89),(x+side*7.6,y+.8,68)],[6.2,6.1,5.05,4.3],13)
   T('Tape',[(x+side*7.6,y+.8,68),(x+side*7.6,y+.8,69.5)],4.4,13)
  O('Twill',(x,y,128),(10.7,4.6,15.3),.5,22,8);B('Ash',(x,y-4.7,136),(9,.9,5.4),.25)
  T('Quilt',[(x-9,y-3.5,121),(x,y-5,121.4),(x+9,y-3.5,121)],.75,7)
  continue
 bottom=158-length;prof=[(12,6,bottom),(13,6.8,bottom+2),(12.5,5.8,bottom+17),(10.5,5.3,141),(13,6.2,151),(10,5.4,155),(4,3.7,158)]
 n=28
 for (aa,bb,z),(cc,ee,z2) in zip(prof,prof[1:]):
  def cp(t,a,b,h):
   f=1+.085*cos(t*7+idx+.04*h);return [x+a*f*cos(t)+.025*(158-h)*sin(idx),y+b*f*sin(t),h+1.2*sin(t*3+idx)*(158-h)/length]
  for j in range(n):
   a=j*2*pi/n;b=(j+1)*2*pi/n;m.face(mat,[cp(a,aa,bb,z),cp(b,aa,bb,z),cp(b,cc,ee,z2),cp(a,cc,ee,z2)],(cos((a+b)/2),sin((a+b)/2),.12))
 for side in [-1,1]:
  T(mat,[(x+side*8.5,y,151.8),(x+side*13,y+.8,146),(x+side*14.4,y-1.3,130),(x+side*15,y-2,119),(x+side*14.6,y-3.5,111-idx%2*4)],[4.8,5.5,4.8,4.15,3.8],14)
  T('Tape',[(x+side*14.6,y-3.5,112-idx%2*4),(x+side*14.6,y-3.5,109-idx%2*4)],3.9,12)
  T('Tape',[(x+side*5,y-3,157),(x+side*6,y-6,153),(x,y-6.6,148)],.82,7)
 T('Tape',[(x,y-6.5,148),(x+.4,y-6.3,132),(x-.6,y-6.7,bottom+3)],.42,6)
 B('Tape',(x+5.6,y-6.4,139),(6,.6,1.7),.2)
start('ComputeBay','Twin reclaimed server columns',(292,201,0),'Servers')
for idx,(x,w) in enumerate([(264,45),(316,49)]):
 for xx in [x-w*.47,x+w*.47]:B('Steel',(xx,198,107),(3.3,67,206),.7)
 B('Iron',(x,230,105),(w,5,206),1);B('Rubber',(x,201,104),(w-2,57,196),1)
 for z in [6,205]:B('Paint',(x,198,z),(w+2,69,8),.9)
 for j in range(12):
  z=16+j*15.6;B(['Paint','Oxide','Iron','Paint'][(j+idx)%4],(x,167,z),(w-6,7,13.8),.8)
  for xx in [x-w*.35,x+w*.35]:T('Steel',[(xx,163.4,z-3),(xx,161.4,z-2),(xx,161.4,z+3),(xx,163.4,z+4)],.6,7)
  if j in (2,8) and idx==0:plate((x,162.9,z),23,9.6,10,-1,True)
  else:
   for k in range(6):B('Rubber',(x-9+k*2.8,163.12,z),(1.15,1.1,7.5))
   for k in range(2):B('Amber' if (j+k)%5==0 else 'Mint',(x+11,162.85,z-1.6+k*3),(1.15,1.1,.85))
 plate((x,164,202),w-10,6.5,4,-1)
for j in range(4):
 x=251+j*5;T('Rubber',[(x,210,207),(x,212,224+j*2),(x+3,219,232+j*2),(x+20,224,238+j*2),(x+45,229,245+j*2)],1.15,8)
# fitted kitchen with actual sink opening
start('Galley','Rebuilt field galley and cold cabinet',(463,201,0),'Galley')
for x,w in [(397,69),(468,65),(539,76)]:
 B('Paint',(x,204,49),(w,58,82),2);B('Rubber',(x,205,6),(w-4,51,9),.6)
for z,h in [(26,31),(56,24),(76,13)]:drawer(395,173,z,61,h,-1,'Enamel')
B('Enamel',(467,173,50),(59,3,72),1.5);handle(478,171,78,18,-1);B('Rubber',(467,171,21),(50,1,13),.45)
for j in range(4):B('Steel',(467,169.9,16+j*2.7),(44,1,.7))
for x in [520,556]:B('Paint',(x,173.2,51),(32.7,3.3,72),.75);handle(x,171.1,73,10,-1)
B('Steel',(432,201,92),(143,67,4.5),.9)
# sheet countertop around sink rather than through bowl
for x,w in [(510,15),(570,14)]:B('Steel',(x,201,92),(w,67,4.5),.5)
for y,dep in [(174,13),(224.5,18)]:B('Steel',(540,y,92),(48,dep,4.5),.4)
basin(540,199,94.2,23.2,17.6,'Steel');faucet(540,222,94.2,-1)
B('Enamel',(397,203,95),(58,46,3),1.4)
for x,y,r in [(383,199,10),(410,205,12)]:
 T('Rubber',[(x,y,96.6),(x,y,97.5)],r,30)
 for k in (r*.36,r*.64,r*.88):T('Steel',[(x+k*cos(a),y+k*sin(a),98) for a in np.linspace(0,2*pi,31)],.65,6)
for x in [379,393,407,420]:T('Brass',[(x,177,87),(x,170,87)],2.2,10)
# pan on rear hob with a handle
L('Paint',(408,205),[(.1,.1,98.8),(9,9,98.8),(11.1,11.1,103),(10.4,10.4,103.2),(8.9,8.9,100),(.1,.1,100)],24)
T('Iron',[(416,202,101),(429,196,102.7)],1.8,8)
B('Wood',(482,224,156),(180,22,3.3),.7)
for x in [403,466,553]:T('Iron',[(x,233,139),(x,217,153.8),(x,233,153.8)],1.1,8)
for j in range(5):jar(415+j*12,222,158,3+j%3,8+j%2*3,['Bone','Oxide','Enamel'][j%3])
for i in range(4):L('Bone',(527,224),[(.5,.5,158+i*1.25),(7,7,159+i*1.25),(9,9,160.6+i*1.25),(8,8,160.8+i*1.25)],22)
mug(487,222,158);mug(484,194,94.3)
plate((481,233,192),55,18,5,-1);neon(480,231,135,115,-1,'Amber')
# washroom shell and fittings
start('WashCell','Salvaged wet-cell partitions',(-98,-139,0),'Washroom')
for y in (-84,-153,-213):
 dep= min(69,2*min(y+235,-38-y)) if y==-213 else 68
 B('Enamel',(-2,y,107),(6,max(40,dep),211),.6)
for y in [-231,-158,-92,-40]:B('Iron',(-2,y,109),(9,3,216),.7)
B('Iron',(-2,-136,107),(7,198,4),.6)
# North entrance x=-139 .. -34 wide. Entrance accessible without a door swing
for x,w in [(-176,69),(-17,30)]:
 B('Enamel',(x,-38,109),(w,6,214),1)
 for xx in [x-w*.5,x+w*.5]:B('Iron',(xx,-38,111),(3.5,8,220),.65)
B('Iron',(-105,-38,224),(212,9,15),1)
plate((-100,-32.8,224),64,11.8,3,1)
# Open sliding privacy door parks against the wider of the two jambs.
B('Steel',(-116,-32,216),(177,6,5),.65)
B('Paint',(-167,-31,109),(77,4.4,201),1.1)
for xx in [-199,-135]:
 B('Iron',(xx,-27.6,109),(3,2.7,194),.5);T('Steel',[(xx,-32,208),(xx,-32,218)],2.8,11)
for zz in [16,66,144,203]:B('Iron',(-167,-27.7,zz),(67,1.8,2.1),.4)
for zz in np.arange(155,192,5):B('Steel',(-167,-27.7,zz),(48,1.7,1.6),.3)
T('Brass',[(-139,-28,91),(-139,-23,92),(-139,-23,113),(-139,-28,114)],1.2,10)
plate((-169,-27.9,118),41,16,3)
# upper pipe with a gathered shower curtain near shower west half, not blocking the doorway
T('Steel',[(-208,-137,202),(-108,-137,202),(-108,-228,202)],1.5,12)
for j in range(16):
 x=-205+j*2.7;y=-140+2.7*cos(j*pi*.48)
 if j<15:
  xx=x+2.7;yy=-140+2.7*cos((j+1)*pi*.48);m.face('Olive',[(x,y,192),(xx,yy,192),(xx,yy+1,41+sin(j+1)*1.2),(x,y+1,41+sin(j)*1.2)],(0,1,.01))
 if j%3==0:T('Brass',[(x,-141,192),(x,-141,200),(x,-139,204),(x,-136,204),(x,-134,201),(x,-135,198)],.5,7)
start('WashFittings','Shower, cistern toilet and hand basin',(-110,-174,0),'Washroom')
B('Concrete',(-156,-187,2),(93,91,4),1.6)
for y in [-231,-143]:B('Steel',(-156,y,4.1),(94,2.2,2.8),.7)
for x in [-201,-111]:B('Steel',(x,-187,4.1),(2.2,87,2.8),.7)
for j in range(7):B('Iron',(-163+j*2,-183,4.3),(1.1,14,.8))
T('Brass',[(-153,-228,70),(-153,-228,189),(-153,-223,196),(-153,-210,196),(-153,-206,191)],1.6,14)
T('Steel',[(-153,-207,193),(-153,-204,189),(-153,-202,186)],[2.2,6,7],18)
for x in [-162,-144]:
 T('Steel',[(x,-232,99),(x,-222,99)],1.5,10);T('Brass',[(x-3,-221,99),(x+3,-221,99)],1,9)
# toilet faces +X away from the west wall
L('Bone',(-174,-86),[(8,7,1),(12,10,3),(9,8,13),(11,10,23),(21,16,33),(24,18,41),(23,17.6,43),(19.3,13.6,43),(15,10,36),(6,5,27),(1,1,27)],32)
T('Rubber',[(-174,-86,29.8),(-174,-86,30.2)],7,24)
L('Rubber',(-173,-86),[(23.5,18,43),(24,18.5,44.5),(23,17.8,46.4),(19,13,46.5),(18,12.6,44.3)],32)
B('Enamel',(-198,-86,56),(16,41,36),2.4);B('Bone',(-198,-86,74),(18,43,3.8),1.2);B('Brass',(-189,-101,65),(2.8,6,1.5))
T('Oxide',[(-201,-88,42),(-202,-88,18),(-208,-88,13)],2.3,10)
basin(-31,-182,87,24,17);T('Steel',[(-30,-179,71),(-30,-179,50),(-26,-179,47),(-12,-179,47)],2.4,11)
T('Steel',[(-11,-186,87),(-11,-186,102),(-15,-186,105),(-22,-186,105),(-24,-186,101)],1.2,10)
B('Steel',(-6.7,-180,137),(2.2,46,54),1.4);B('Mirror',(-8.2,-180,137),(.8,41,49),.6)
T('Mint',[(-9,-207,164),(-9,-155,164)],1.1,12)
# towel on rail inside stall
T('Brass',[(-8,-110,115),(-12,-110,115),(-12,-144,115),(-8,-144,115)],.8,8)
for j in range(12):
 ya=-140+j*2.1;yb=ya+2.1;xx=lambda y:-14-.85*cos(y*1.8)
 m.face('Sheet',[(xx(ya),ya,115),(xx(yb),yb,115),(xx(yb),yb,85+sin(j+1)),(xx(ya),ya,85+sin(j))],(-1,0,.03))
start('AirReturn','Ductwork, flanges and air return',(-90,125,240),'Structure',False)
# Main supply over north run, jogged around the overhead framing
pts=[(-206,143,265),(-185,143,265),(-172,146,265),(-162,155,269),(-145,177,273),(-130,182,274),(568,182,274),(586,186,271),(594,198,266),(594,232,266)]
T('Iron',pts,16,26)
for x in np.arange(-112,570,53):T('Steel',[(x-1.6,182,274),(x+1.6,182,274)],17.1,26)
for x in [-45,114,276,434,546]:
 T('Iron',[(x,161,318),(x,161,270),(x,166,259),(x,178,254),(x,189,255),(x,201,267),(x,201,318)],1.35,9)
for i in range(3):
 y=-211+i*10;z=257+i*4;T('Oxide' if i==1 else 'Steel',[(-205,y,z),(540,y,z),(555,y,z-3),(565,y,z-14),(565,y,z-34),(565,-230,z-40)],2.4-i*.37,12)
 for x in range(-180,560,79):T('Brass',[(x-.85,y,z),(x+.85,y,z)],3.2-i*.37,12)
# big intake at far end, fan visible behind cage
B('Paint',(-205,127,162),(8,128,127),2.2);T('Rubber',[(-201,127,162),(-199,127,162)],52,52)
for i in range(9):
 a=i*2*pi/9;pts=[]
 for r,t in [(11,a-.20),(33,a-.42),(46,a-.31),(47,a-.03),(29,a+.18),(11,a+.19)]:pts.append((-196-.045*r,127+r*cos(t),162+r*sin(t)))
 m.face('Enamel',pts,(1,0,0))
T('Brass',[(-199,127,162),(-192,127,162)],11,24)
for r in [17,25,33,41,49,52]:
 T('Steel',[(-190,127+r*cos(t),162+r*sin(t)) for t in np.linspace(0,2*pi,62)],.68 if r<50 else 1.9,8)
for a in np.linspace(0,2*pi,12,endpoint=False):
 T('Iron',[(-188,127+11*cos(a),162+11*sin(a)),(-188,127+52*cos(a),162+52*sin(a))],.65,8)
m.card('Ink',(-199.6,128,107),(0,-1,0),(0,0,1),59,12,12)
start('ShiftStores','Filter lockers and water reclaim',(-108,205,0),'Stores')
for x,w in [(-161,62),(-92,62),(-27,55)]:
 B('Paint',(x,206,40),(w,57,75),1.8);B('Steel',(x,205,77),(w+2,59,4),.8)
 for xx in [x-w*.36,x+w*.36]:B('Brass',(xx,176,63),(4.5,2.5,8),.5)
 handle(x,176,48,14,-1)
for x in [-153,-117]:
 L('Oxide',(x,213),[(.1,.1,79),(11,11,79),(13,13,84),(13,13,132),(11.5,11.5,138),(5,5,141),(.3,.3,141)],28)
 for z in [90,124]:T('Steel',[(x,213,z),(x,213,z+3)],13.6,24)
 T('Brass',[(x,213,139),(x,213,147)],3.2,12)
T('Brass',[(-153,213,145),(-153,213,152),(-149,213,155),(-121,213,155),(-117,213,152),(-117,213,146)],1.3,10)
plate((-62,232.2,144),56,25,14,-1);neon(-65,231,193,79,-1,'Mint')
start('HouseLighting','Utility luminaires and berth markers',(164,-18,230),'Structure',False)
for x in [-71,236,519]:
 for y in [-14,14]:T('Iron',[(x,y,316),(x,y,279)],.75,8)
 B('Paint',(x,0,277),(68,34,6),1.3)
 for y in [-8,8]:T('Warm',[(x-29,y,273),(x+29,y,273)],1.6,12)
 for xx in np.arange(x-28,x+30,9.5):T('Steel',[(xx,-15,277),(xx,-15,270),(xx,15,270),(xx,15,277)],.52,6)
# sign on east side near original machine shop threshold
plate((564,-233,185),55,21,11,1)
# central crossing under pipes, armoured power feeds and ceramic stand-offs
for i in range(3):
 pts=[(-192+j*34,-152+3*i,292-8*sin(j*pi/4)**2+i*1.9) for j in range(24)]
 T('Rubber',pts,1.3 if i==0 else .76,8)
for x in range(-190,590,136):T('Bone',[(x,-151,302),(x,-151,291)],2.2,8)
items.append(m.save(root));(root/'layout.json').write_text(json.dumps(items,indent=2)+'\n');print('MODULES',len(items),flush=True)
