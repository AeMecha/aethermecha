"""Municipal wayfinding plates, storefront neon, service warnings and transit diagrams."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.ndimage import gaussian_filter
o=Path(__file__).resolve().parents[1]/'Source'
sans='/usr/share/fonts/truetype/ibm-plex/IBMPlexSansCondensed-Bold.ttf'
thin='/usr/share/fonts/truetype/ibm-plex/IBMPlexSans-Light.ttf'
mono='/usr/share/fonts/truetype/ibm-plex/IBMPlexMono-Medium.ttf'
spec=[
('R','REFLUX CITY','LOWER TRANSIT AUTHORITY','CONCOURSE   /   NIGHT SERVICE','aqu'),
('◆','THE RUBY','AFTER HOURS   •   LOWER WARD','DANCE HALL     /     ENTRANCE  04','pink'),
('07','LAST TRAM','LINE 07    •    NETWORK STATUS','MINE LIFTS     /     DOWNLINE','amb'),
('⊕','COIL & WIRE','REWOUND MOTORS    /    USED PARTS','SERVICE WINDOW     22—06','aqu'),
('↘','LOWER LINE','REFLUX MUNICIPAL RAIL','TRANSFER      /      SECTORS  VI • VII','aqu'),
('24','NIGHT SHIFT','WORKERS’ CANTEEN   /   HOT TEA','TOKEN COUNTER     /     BAY  24','pink'),
('M','LIFT WORKS','MECHANICAL DIVISION','SHAFT ACCESS     /     SHIFT B','amb'),
('ϟ','GRID RELAY','LIVE FEED     /     660 VOLTS','ISOLATE AT LOCAL BOARD','amb'),
('09','PUMP HALL','MUNICIPAL WATER & INTAKE','DRAINAGE      /      SUBLEVEL 09','cold'),
('↘','SUMP ACCESS','UTILITY PASSAGE   /   EAST SPUR','AUTHORISED CREW ONLY','cold'),
('×','LINE CLOSED','TRACK INSPECTOR’S ORDER','OLD BORE     /     NO THROUGH ROUTE','red'),
('03','EXHAUST 03','ATMOSPHERIC PLANT DIVISION','FAN REVERSAL     /     STAND CLEAR','cold'),
('!','DEEP WATER','REFLUX WORKS     /     FLOOD DISTRICT','ABANDONED HEADRACE     /     14','red'),
('14','SUMP  XIV','MUNICIPAL PUMPING STATION','PRESSURE BULKHEAD    /    081','cold'),
('Ø','NO SIGNAL','REPEATER  062    /    CIRCUIT LOST','LAST SYNCHRONISED    — — : — —','red'),
('•','ECHO LINE','SUBTERRANEAN RAILWAY     •     R.C.','BURIED JUNCTION    /    NORTH','amb')]
colors={'aqu':(88,228,225),'pink':(252,74,151),'amb':(248,156,69),'cold':(160,197,192),'red':(231,91,54)}
def font(face,size): return ImageFont.truetype(face,size)
def fit(t,face,size,w):
 while font(face,size).getlength(t)>w: size-=1
 return font(face,size)
atl=Image.new('RGB',(4096,2048)); lights=Image.new('RGB',atl.size)
for i,(glyph,title,header,footer,col) in enumerate(spec):
 rng=np.random.default_rng(232+i); c=colors[col]
 h,w=512,1024
 grain=rng.normal(0,2.7,(h,w)); age=gaussian_filter(rng.normal(0,1,(h,w)),18)*85
 yy,xx=np.indices((h,w)); edge=np.minimum.reduce([xx,w-1-xx,yy,h-1-yy])
 wear=np.exp(-edge/12)*(6+np.maximum(0,rng.normal(0,13,(h,w))))
 bg=np.asarray([16,23,25])+ (grain+age)[:,:,None]+wear[:,:,None]*np.array([1.5,.72,.32])
 im=Image.fromarray(np.uint8(np.clip(bg,0,255))); lit=Image.new('RGB',im.size); d=ImageDraw.Draw(im); e=ImageDraw.Draw(lit)
 def rect(box,color,width=1,glow=.14):
  d.rectangle(box,outline=color,width=width)
  e.rectangle(box,outline=tuple(int(x*glow) for x in color),width=width)
 def line(path,color,width=2,glow=0):
  d.line(path,fill=color,width=width); e.line(path,fill=tuple(int(x*glow) for x in color),width=width)
 def label(xy,t,f,c,g):
  d.text(xy,t,font=f,fill=c,anchor='lm'); e.text(xy,t,font=f,fill=tuple(int(a*g) for a in c),anchor='lm')
 for margin in [12,21]: rect((margin,margin,1023-margin,511-margin),tuple(int(k*.54) for k in c),2)
 label((55,76),header,fit(header,mono,32,885),c,.50 if i<8 else .15)
 line([(50,119),(969,119)],c,4,.54)
 gfont=fit(glyph,mono,122,159)
 label((62,250),glyph,gfont,c,.90 if i<7 else .2)
 line([(211,187),(211,326)],c,4,.5)
 label((240,246),title,fit(title,thin if i<2 else sans,137,738),c,.96 if i<7 else .26)
 label((59,370),footer,fit(footer,mono,30,902),tuple(int(min(255,a*.53+80)) for a in c),.43 if i<7 else .12)
 for j in range(9):
  x=57+j*54; line([(x,440),(x+52,440)],c,3,.32)
  if j in (0,2,3,6,8):
   d.ellipse((x+12,434,x+24,446),fill=c); e.ellipse((x+12,434,x+24,446),fill=tuple(k//2 for k in c))
 label((655,439),'RC / '+str(7140+i*61)+'   •   '+str(i+1).zfill(2),font(mono,19),c,.23)
 for x in (34,990):
  for y in (35,476):
   d.ellipse((x-7,y-7,x+7,y+7),fill=(76,69,58),outline=(105,98,86),width=2)
   d.line((x-3,y+3,x+3,y-3),fill=(17,22,21),width=2)
 for j in range(105 if i<7 else 560):
  x,y=rng.integers(25,994),rng.integers(25,484); length=rng.integers(1,18)
  d.line((x,y,x+length,y-1),fill=(40,36,32)); e.line((x,y,x+length,y-1),fill=(3,4,3))
 pos=(i%4*1024,i//4*512); atl.paste(im,pos);lights.paste(lit,pos)
atl.save(o/'Transit_Enamel.jpg',quality=96);lights.save(o/'Transit_Phosphor.png')
