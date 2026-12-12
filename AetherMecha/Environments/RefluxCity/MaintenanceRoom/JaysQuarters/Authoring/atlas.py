from PIL import Image,ImageDraw,ImageFont,ImageOps
from pathlib import Path
import random,math
random.seed(21)
art=Path('/mnt/MECHA/AetherMecha/Environments/RefluxCity/MaintenanceRoom/JaysQuarters/Surfaces')
im=Image.new('RGB',(2048,1280));w,h=512,320
def font(sz,b=True):return ImageFont.truetype('/usr/share/fonts/truetype/ibm-plex/IBMPlexMono-'+('Bold' if b else 'Medium')+'.ttf',sz)
def txt(x,y,s,z=22,c=None):g.text((x,y),s,fill=c or ink,font=font(z),stroke_width=0)
def line(p,c=None,k=2):g.line(p,fill=c or ink,width=k)
def badge(title,sub,no):
 txt(24,15,'RC  /  SUBLEVEL 09',19);txt(390,15,no,20);line((24,50,487,50));txt(24,77,title,54);txt(25,160,sub,20);line((25,225,486,225));txt(25,246,'REFLUX  MUNICIPAL  WORKS',18)
descs={2:('BERTH 07','MAINTENANCE  /  JAY','Q-07'),3:('WASH','GREYWATER  /  RETURN LINE','W-03'),4:('SPOOL 02','LOCAL  MIRROR  /  SERVICE','S-02'),5:('GALLEY','FILTERED WATER  /  09','G-14'),6:('SPARES','COILS   FUSES   OPTICS','B-11'),12:('INTAKE','NEGATIVE PRESSURE  /  09','V-3'),13:('07 / JAY','SHIFT B  /  PERSONAL KIT','L-07'),14:('RECLAIM','CONDENSATE SYSTEM','R-02'),15:('TOOLS','ISSUED TO  /  JAY','S-7')}
for i in range(16):
 screen=i in (0,1,10);bg=(7,20,20) if screen else ((41,48,43) if i%2 else (79,64,45));ink=(113,213,177) if screen else (212,186,139)
 tile=Image.new('RGB',(w,h),bg);g=ImageDraw.Draw(tile)
 if i in descs:badge(*descs[i])
 elif i==0:
  txt(17,10,'RFX / FIELD DIAGNOSTIC',26);line((18,54,494,54));txt(18,66,'SERVO RETURN   ::   CH 04',17)
  for j in range(7):line((19,119+j*16,488,119+j*16),(28,54,47),1)
  for j in range(14):line((19+j*36,109,19+j*36,216),(28,54,47),1)
  line([(x,164+int(22*math.sin(x*.046)+11*math.sin(x*.12)+17*math.sin(x*.19)**11)) for x in range(21,487)],(127,236,174),3)
  txt(19,236,'RMS 1.24    TEMP 38.1 C',20);txt(19,271,'> PROBE ONLINE  _',17,(220,168,88))
 elif i==1:
  ink=(250,145,57);txt(25,12,'SHIFT TIMER     /    ALARM',23);line((25,55,484,55));txt(20,70,'05:42',134);txt(27,256,'A1   06:00          SET',24)
 elif i==7:
  src=Image.open('/home/jasonr/Pictures/AetherMecha/mining_mech.png').convert('L');src=ImageOps.colorize(ImageOps.fit(src,(478,237)),(26,31,28),(174,158,119));tile.paste(src,(17,14));txt(19,262,'09 / FIELD RIG    CONTACT 03',21)
 elif i==8:
  txt(22,12,'SHIFT  /  LOG',36);line((22,68,486,68)); 
  for j,s in enumerate(['MON  Feed C jammed again','TUE  Check lift relay','WED  Keep spare for Ruby','THU  Swap intake filter','FRI  Pick up coil from DG']):txt(21,87+40*j,s,19)
 elif i==9:
  txt(20,12,'MK IV / PUMP HEAD',25);line((20,53,491,53));cx,cy=234,170
  for r in [72,53,34,17]:g.ellipse((cx-r,cy-r,cx+r,cy+r),outline=ink,width=2)
  for j in range(8):
   a=math.pi*j/4;xx=cx+62*math.cos(a);yy=cy+62*math.sin(a);g.ellipse((xx-4,yy-4,xx+4,yy+4),outline=ink,width=2)
  for j in range(3):line((256,130+23*j,337,85+j*62,435,85+j*62));txt(350,57+62*j,['M12','SEAL','R 04'][j],18)
  txt(18,265,'REBUILD FILE     /   04-B',19)
 elif i==10:
  txt(22,18,'NODE  02',46);line((22,91,491,91)); 
  for j,s in enumerate(['CORE  38 C','LINK  OK','LOAD  63%']):txt(22,115+59*j,s,29)
 elif i==11:
  badge('SERVICE','MACHINE SHOP  /  EAST','D-01')
 if not screen:
  for j in range(2800):
   x=random.randrange(w);y=random.randrange(h);col=tuple(max(0,min(255,v+random.randint(-27,13))) for v in tile.getpixel((x,y)));g.point((x,y),col)
  g.rectangle((4,4,507,315),outline=(107,95,68),width=2)
 else:
  for y in range(0,h,4):g.line((0,y,w,y),fill=tuple(int(v*.66) for v in bg))
 im.paste(tile,(i%4*w,i//4*h))
im.resize((2048,2048),Image.Resampling.LANCZOS).save(art/'T_Q_ServiceGraphics.png')
