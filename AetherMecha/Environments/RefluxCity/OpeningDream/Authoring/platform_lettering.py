"""Paint the transit authority's distance-readable enamel, route blinds and LED states."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
source=Path(__file__).resolve().parents[1]/'Source'
fonts='/usr/share/fonts/truetype/dejavu/DejaVuSans'
ink=(225,230,216); ice=(109,183,224); amber=(243,160,86); jade=(118,216,184)
def letters(draw,area,word,col,regular=False):
    l,t,r,b=area
    path=fonts+('' if regular else '-Bold')+'.ttf'
    lo,hi=1,b-t+150
    while lo<hi:
        s=(lo+hi+1)//2; f=ImageFont.truetype(path,s);x,y,X,Y=f.getbbox(word)
        if X-x<=r-l and Y-y<=b-t:lo=s
        else:hi=s-1
    f=ImageFont.truetype(path,lo);x,y,X,Y=f.getbbox(word)
    draw.text((l-x,(t+b-Y-y)/2),word,font=f,fill=col)
def panel(num,top,bottom,col):
    im=Image.new('RGB',(1024,512),(8,18,24));g=ImageDraw.Draw(im)
    letters(g,(38,30,970,85),'REFLUX TRANSIT' if num!='CE' else 'THE BELLOWS',ink)
    g.rectangle((38,104,986,114),fill=col)
    letters(g,(26,145,345,396),num,col)
    letters(g,(375,132,990,287),top,ink);letters(g,(381,300,990,389),bottom,col)
    for a,b in zip([(41,443),(358,443),(414,414),(761,414)],[(358,443),(414,414),(761,414),(825,443)]):g.line([a,b],fill=col,width=7)
    g.line([(825,443),(977,443)],fill=col,width=7)
    for x,y in [(48,443),(358,443),(601,414),(966,443)]:g.ellipse((x-10,y-10,x+10,y+10),fill=ink)
    return im
def atlas(name,states):
    strip=Image.new('RGB',(len(states)*1024,512))
    for i,p in enumerate(states):strip.paste(panel(*p),(1024*i,0))
    strip.save(source/('T_Hero_'+name+'.png'))
atlas('Dispatch',[('04','LOCAL','INBOUND',ice),('04','BOARD','NOW',ice),('09','NEXT','OUTER RING',jade),('CE','NIGHT','EXCHANGE',amber)])
atlas('Line',[('04','KILN','GATE',ice),('09','OUTER','RING',jade)])
atlas('Heat',[('72','HEAT','BAR',amber),('76','HEAT','BAR',amber)])
for name,top,big,route,col in [('KilnGate','LOWER TRANSIT','KILN GATE','04',ice),('Bellows','DISTRICT HEAT','THE BELLOWS','16',amber),('OuterRing','EAST TRANSFER','OUTER RING','09',jade)]:
    im=Image.new('RGB',(2048,512),(11,23,28));g=ImageDraw.Draw(im)
    g.rounded_rectangle((9,9,2038,502),radius=29,outline=(80,95,98),width=7)
    g.rectangle((34,38,54,473),fill=col)
    letters(g,(92,43,1410,137),top,col)
    letters(g,(80,160,1620,455),big,ink)
    g.rounded_rectangle((1683,122,1989,450),radius=25,outline=col,width=11)
    letters(g,(1700,150,1972,420),route,col)
    im.save(source/('T_Hero_'+name+'.png'))
im=Image.new('RGB',(1024,256),(10,15,16));g=ImageDraw.Draw(im)
letters(g,(20,20,1003,237),'04  /  KILN',amber);im.save(source/'T_Hero_Blind.png')

for name,word,col in [('BranchBlind','N  /  CLIFF',ice),('ExpressBlind','09  /  RING',jade)]:
    im=Image.new('RGB',(1024,256),(10,15,16));g=ImageDraw.Draw(im)
    letters(g,(20,20,1003,237),word,col);im.save(source/('T_Hero_'+name+'.png'))
