"""Typeset the station's broadcast, LED service markings and illuminated street blades."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import math
p=Path(__file__).resolve().parents[1];s=p/'Source'
def font(size,weight='SansCondensed-SemiBold'):
    return ImageFont.truetype('/usr/share/fonts/truetype/ibm-plex/IBMPlex'+weight+'.ttf',size)
def fit(d,text,at,width,size,fill,weight='SansCondensed-SemiBold'):
    while d.textlength(text,font=font(size,weight))>width:size-=1
    d.text(at,text,font=font(size,weight),fill=fill,anchor='lt')
frames=sorted((p/'Frames/Newsroom').glob('*.png'))
assert len(frames)==48
atlas=Image.new('RGB',(4096,3072))
for n,path in enumerate(frames):
    frame=Image.open(path).convert('RGB').resize((512,512),Image.Resampling.LANCZOS)
    atlas.paste(frame,(n%8*512,n//8*512))
atlas.save(s/'T_RCN_AnchorAtlas.png')
bg=(7,20,25);blue=(98,221,217);cream=(212,224,211);amber=(255,151,64)
im=Image.new('RGB',(1600,780),bg);d=ImageDraw.Draw(im)
# Left side will be keyed to the picture of the correspondent.
for y in range(68,628):
    d.line((672,y,1580,y),fill=(11+int((y/630)*10),30,35))
d.rectangle((0,0,1599,68),fill=(16,52,59));d.rectangle((0,0,142,68),fill=(173,69,33))
fit(d,'RCN', (22,9),108,51,(255,237,201))
fit(d,'REFLUX CITY NETWORK', (170,14),720,40,cream)
fit(d,'LOWER WARD  /  LIVE', (1100,20),474,32,blue,'Mono-Medium')
fit(d,'TRANSIT BULLETIN', (721,123),808,44,blue,'Mono-Medium')
d.line((724,192,1526,192),fill=(61,118,123),width=4)
fit(d,'LOCK NINE', (708,215),817,139,cream,'SansCondensed-Bold')
fit(d,'ACCESS SEALED', (719,371),801,97,amber,'SansCondensed-Bold')
d.line((724,490,1524,490),fill=(61,118,123),width=3)
fit(d,'Power outages city wide', (721,516),795,66,cream,'SansCondensed-SemiBold')
d.rectangle((0,635,1599,764),fill=(9,34,38));d.line((0,638,1599,638),fill=blue,width=6)
im.save(s/'T_RCN_Layout.png')
# A single full-length strip keeps the text, punctuation and spaces in reading order.
message='Lock Nine remains sealed following an undisclosed incident. Investigations under way. Transit diversions remain in effect indefinitely.'
tick=Image.new('RGB',(4096,112),(9,29,20))
d=ImageDraw.Draw(tick)
fit(d,message,(12,17),4046,89,cream)
tick.save(s/'T_RCN_Crawl.png')
# Dealer plate below the turntable; paint, restripes and stencil marks on the local.
for name,title,small,color in [('Dealer','EX-47E','KILN MOTOR WORKS    /    SALES + LEASE',blue),('Stock','AZURE   /   LOWER LINE','MUNICIPAL RAIL     047-9',cream),('Ferry','NIGHT FERRY','LOWER WARD      •      03', (104,224,235)),('Hotel','BATHS','SALT   /   STEAM   /   ROOMS',(246,105,131)),('Exchange','COIL EXCHANGE','NIGHT MARKET      /      EAST',(234,163,74))]:
    im=Image.new('RGB',(1536,384),(9,19,25) if name!='Stock' else (27,35,42));d=ImageDraw.Draw(im)
    d.rounded_rectangle((9,9,1525,374),radius=22,outline=color,width=5)
    fit(d,title,(45,28),1435,214,color,'SansCondensed-Bold')
    fit(d,small,(55,272),1420,64,(167,195,192),'Mono-Medium')
    im.save(s/('T_Night'+name+'.png'))

