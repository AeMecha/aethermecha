from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter
from pathlib import Path
import random
D=Path(__file__).resolve().parents[1]/'Source';pic=Path.home()/'Pictures/AetherMecha'
sans='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';mono='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
def f(n,face=sans):return ImageFont.truetype(face,n)
cards={'Cook':('HALF SHIFT','BROTH COUNTER','HAND PULLED   /   HOT FROM 19.00','FFB76B'),'Club':('VESPER','AFTERHOURS','RESIDENTS   /   FLOOR B     23 — 05','ED75AD'),'Parts':('COIL EXCHANGE','REWINDS  /  SALVAGE','TESTED UNDER LOAD    •    EST. 0841','8DD4C8'),'Alley':('NIGHT INTAKE','PRIVATE GOODS','COLLECTION  /  SIDE DOOR','BA675B'),'Prosper':('A BETTER LEVEL','BEGINS WITH YOU','UPPER WARD HOUSING   /   ORISON MUTUAL','E7C78D'),'Family':('COMMON TABLE','EVENING CANTEEN','FREE REPAIRS  /  SATURDAYS','F2C98F'),'Gate':('LOWER WORKS','ACCESS RESTRICTED','MUNICIPAL SEAL  ///  ESCORT REQUIRED','9BCC99'),'Station':('CINDER ROW','RESIDENTIAL LOCAL','PLATFORM 03    /    HOMES & WORKSHOPS','8CD8E3'),'Loft':('J + R','SERVICE & REWIND','BAY 07    /    AFTER SHIFT','E1B47D'),'Cal':('AXIS CONTROL','AUTO  /  CALIBRATE','FEEDBACK   •   NOMINAL     [3/3]','84DCCA')}
for n,(a,b,c,col) in cards.items():
 color='#'+col;im=Image.new('RGB',(1024,352),'#101a21');d=ImageDraw.Draw(im);d.rectangle((10,10,1013,341),outline=color,width=3)
 d.rectangle((26,27,141,44),fill=color);d.text((159,21),'REFLUX  /  BASIN DISTRICT     06',font=f(18,mono),fill=color)
 d.text((26,58),a,font=f(76),fill=color);d.text((29,159),b,font=f(43),fill='#C4CDCA');d.line((29,248,994,248),fill=color,width=2);d.text((29,272),c,font=f(24,mono),fill=color)
 for i in range(30):d.line((840+i*5,32,840+i*5,45+i%4*2),fill=color,width=1+i%3)
 im.save(D/('T_'+n+'.png'))
rng=random.Random(726);im=Image.new('RGB',(1200,700),'#302823')
for i in range(27):
 w=rng.randint(170,235);h=rng.randint(235,320);value=rng.randint(96,177);p=Image.new('RGB',(w,h),(value,int(value*.9),int(value*.73)));d=ImageDraw.Draw(p)
 d.text((9,7),'MISSING',font=f(w//5),fill='#352C28')
 src=Image.open(pic/('inhabitants/jay_1_face.png' if i%3==0 else 'Lhaeria_avatar.png' if i%3==1 else 'Chuck_avatar.png'))
 portrait=ImageOps.fit(ImageOps.grayscale(src),(w-32,int(h*.42)));p.paste(ImageOps.colorize(portrait,'#292726',(value,int(value*.86),int(value*.65))),(16,59))
 d.text((8,h-71),['LAST SEEN / CANAL','TRANSFER  04','STILL LOOKING'][i%3],font=f(12,mono),fill='#312a25')
 for j in range(5):d.line((9,h-48+j*7,w-rng.randint(10,45),h-48+j*7),fill='#574b41')
 p=p.rotate(rng.uniform(-9,9),expand=True,fillcolor='#332a24');im.paste(p,(rng.randrange(-80,1100),rng.randrange(-140,530)))
im.paste(Image.open(D/'T_Prosper.png').resize((425,147)),(678,292));im.save(D/'T_Notices.png')
