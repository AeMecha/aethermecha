"""Kiln Gate's three dispatch states and the exchange's night-shift canary placard."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
s=Path(__file__).resolve().parents[1]/'Source'
def font(size):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',size)
tiles=Image.new('RGB',(2048,256))
for i,(large,small,tag) in enumerate([('APPROACH','LOWER LOCAL','04'),('BOARDING','PLATFORM OPEN','04'),('DEPARTED','NEXT / WALL LINE','09'),('NIGHT SHIFT','CANARY EXCHANGE','CE')]):
    im=Image.new('RGB',(512,256),(8,17,29));g=ImageDraw.Draw(im);ice=(194,214,232);blue=(84,153,245);copper=(226,151,85)
    g.text((19,13),'KILN GATE  /  TRANSIT' if i<3 else 'BIRD OF THE BELLOWS',font=font(24),fill=ice)
    g.line((19,51,492,51),fill=blue if i<3 else copper,width=3)
    g.text((16,61),tag,font=font(80),fill=blue if i<3 else copper)
    g.text((159,75),large,font=font(42),fill=ice)
    g.text((162,131),small,font=font(23),fill=blue if i<3 else copper)
    pts=[(25,202),(137,202),(173,183),(309,183),(347,202),(485,202)]
    g.line(pts,fill=blue if i<3 else copper,width=5)
    for j,(x,y) in enumerate(pts):
        r=8 if j==(1,2,4,3)[i] else 4;g.ellipse((x-r,y-r,x+r,y+r),fill=ice)
    g.text((20,220),'LOWER WARD    /    NORTH CLIFF' if i<3 else 'WORKERS   /   TOOLS   /   LAMPS',font=font(18),fill=ice)
    tiles.paste(im,(512*i,0))
tiles.save(s/'T_BG_ShiftBoard.png')
