from pathlib import Path
import random,math
from PIL import Image, ImageDraw,ImageFont
S=Path(__file__).resolve().parents[1]/'Source';fonts=Path('/usr/share/fonts/truetype/ibm-plex')
def f(sz,b=False):return ImageFont.truetype(str(fonts/('IBMPlexMono-SemiBold.ttf' if b else 'IBMPlexMono-Regular.ttf')),sz)
for side in ('Bus','Plant'):
 atlas=Image.new('RGB',(2048,1024))
 for i in range(4):
  im=Image.new('RGB',(1024,512),'#0c1e24');d=ImageDraw.Draw(im);p='#91d0ce';q='#527f85';w='#d2e0d5';amber='#e6ad70'
  def txt(x,y,s,size=18,c=w):d.text((x,y),s,font=f(size),fill=c)
  d.rectangle((0,0,1024,72),fill='#203840');txt(24,13,'REFLUX  /  THE RUBY',30);txt(660,22,'MAINTENANCE  ·  02',22,p)
  if side=='Bus':
   txt(27,96,'OPTICAL DISTRIBUTION',33);txt(710,109,'LIVE CAPTURE',21,p);txt(28,163,'UNIT      SERVICE               CLOCK        LINK',22,q)
   for j,(name,state) in enumerate([('North gallery','LOCK'),('West floor','LOCK'),('Stage return','LOCK'),('Floor projector','RETRY')]):
    y=208+j*48;d.rectangle((24,y-1,998,y+38),fill='#182d33' if j!=3 else '#48372b');txt(37,y+1,f'0{j+1}        {name}',22);txt(607,y+1,f'48.0{(j+i)%4} kHz',22,p);txt(842,y+1,state,22,amber if j==3 else p)
   txt(30,438,'UNIT 04   /   last acknowledge '+str(27+i)+' ms',23,amber)
  else:
   txt(22,94,'HOUSE POWER',33);txt(720,105,'FEED B   /   LIVE',21,p)
   for x in range(38,990,50):d.line((x,168,x,366),fill='#254149')
   for y in range(170,370,34):d.line((36,y,982,y),fill='#254149')
   for k,c in enumerate((p,amber)):
    pts=[(x,238+65*k+18*math.sin(x*.016+i*.5+k)+8*math.sin(x*.058+i*.7)+5*math.sin(x*.14)) for x in range(37,984,3)];d.line(pts,fill=c,width=4)
   txt(28,400,'01   LIGHT BUS',23,p);txt(456,400,'02   PROJECTION',23,amber);txt(28,453,'Panel 3    /    thermal margin '+str(31+i)+' C',20)
  atlas.paste(im,((i%2)*1024,(i//2)*512))
 atlas.save(S/('T_'+side+'.png'))
random.seed(644)
for n,bg,lines in [('Workslip',(178,160,114),['SHIFT   /   14-B','replace return fuse','check feed  04','J.  before doors']),('Parcel',(206,186,142),['R / C   STORES','OPTICAL SPARES','LOT  27-04','RETURN TO RUBY']),('TofuLabel',(172,134,77),['LATE SHIFT','T O F U','BEAN CURD  /  08'])]:
 im=Image.new('RGB',(512,288),bg);d=ImageDraw.Draw(im)
 for j in range(4400):
  x=random.randrange(512);y=random.randrange(288);v=random.randint(-20,12);d.point((x,y),fill=tuple(k+v for k in bg))
 for j,line in enumerate(lines):
  y=17+j*63;d.text((20,y),line,font=f(30 if j else 32,j==0),fill='#3c372e');d.line((20,y+47,493,y+47),fill='#928568')
 if n=='Workslip':
  d.line([(261,241),(291,225),(276,250),(314,232),(342,239),(366,225)],fill='#453c36',width=4)
 im.save(S/('T_'+n+'.png'))

for k,title,lines in [('CircuitNote','PROJECTOR / PINOUT',['UNIT 04  •  return bus','scope after doors','replace the driver?']),('ShiftNote','NIGHT SHIFT',['AL - call stores','feed B spikes at 03:12','two boards left']),('StoresNote','MATERIAL REQUISITION',['four power relays','spare line isolator','deliver to bench 02'])]:
 im=Image.new('RGB',(600,416),(181,171,143));d=ImageDraw.Draw(im)
 d.rectangle((17,12,581,399),outline='#716d5d',width=2);d.text((30,21),title,font=f(28,True),fill='#3e4944')
 for j,line in enumerate(lines):
  yy=104+j*66;d.line((32,yy+39,567,yy+39),fill='#a29475');d.text((32,yy),line,font=f(22),fill='#3b4854')
 if k=='CircuitNote':
  for j in range(8):d.line((300+j*24,331,306+j*24,307,321+j*24,307,321+j*24,331),fill='#384752',width=2)
 else:d.line([(312,336),(337,309),(327,345),(358,321),(372,340),(409,316),(458,330)],fill='#465569',width=4)
 im.save(S/('T_'+k+'.png'))

im=Image.new('RGB',(512,128),(176,166,140));d=ImageDraw.Draw(im);r=random.Random(70202)
for y in range(128):
 v=r.uniform(-19,15)
 if y%11==0:v-=28
 d.line((0,y,511,y),fill=tuple(round(c+v) for c in (176,166,140)))
for k in range(80):
 x=r.randrange(500);y=r.randrange(128);d.line((x,y,x+r.randrange(4,42),y),fill=(140,130,110))
im.save(S/'T_FolioEdges.png')
