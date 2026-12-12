"""Linear masks for the lettering, projector brackets and ruby emblem."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont

def draw_badge():
    w,h=896,320
    masks=[Image.new('L',(w,h)) for _ in range(3)]
    type_,frame,gem=[ImageDraw.Draw(m) for m in masks]
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',226)
    type_.text((531,149),'KiKi',font=font,anchor='mm',fill=255)
    for x,sx in [(20,1),(w-20,-1)]:
        for y,sy in [(19,1),(h-19,-1)]:
            frame.line([(x+sx*70,y),(x,y),(x,y+sy*43)],fill=245,width=15)
    frame.line([(180,277),(750,277)],fill=133,width=7)
    diamond=[(55,150),(108,76),(161,150),(108,229),(55,150)]
    gem.line(diamond,fill=255,width=12,joint='curve')
    gem.line([(55,150),(161,150),(109,222),(93,147),(108,83)],fill=188,width=6)
    Image.merge('RGB',masks).save(Path(__file__).resolve().parents[1]/'Textures/Nameplate.png')
if __name__=='__main__':draw_badge()
