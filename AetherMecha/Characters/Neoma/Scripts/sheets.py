from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
root=Path(__file__).resolve().parents[1]
r=root/'Renders'
def font(size):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',size)
def sheet(name,rows):
 w=1536; margin=24; gap=10
 im=Image.new('RGB',(w,86+sum(h+40 for h,n in rows)+margin),(28,28,33))
 draw=ImageDraw.Draw(im); draw.text((margin,18),'NEOMA',font=font(40),fill=(243,225,191))
 draw.text((206,36),'AETHERMECHA',font=font(17),fill=(202,197,190))
 y=81
 for height,items in rows:
  width=(w-2*margin-(len(items)-1)*gap)//len(items)
  for i,(stem,title) in enumerate(items):
   x=margin+i*(width+gap)
   photo=Image.open(r/(stem+'.png')).convert('RGB')
   tile=Image.new('RGB',(width,height),photo.getpixel((1,1)))
   photo.thumbnail((width,height),Image.Resampling.LANCZOS)
   tile.paste(photo,((width-photo.width)//2,(height-photo.height)//2));im.paste(tile,(x,y))
   draw.text((x+2,y+height+5),title,font=font(17),fill=(215,213,212))
  y+=height+40
 im.save(r/(name+'.jpg'),quality=93,subsampling=0,optimize=True)
sheet('Neoma_Character_Sheet',[(660,[('Front','Front'),('Profile','Profile'),('Back','Back')]),(362,[('Face','Face'),('Dress','Crochet and linen'),('Sandals','Sandals')])])
sheet('Neoma_Performance',[(430,[('Pose_reach','Arm raise / reach'),('Pose_walk','Walking'),('Pose_seated','Seated')]),(310,[('Blink','Blink'),('Vowel','Open vowel'),('Dim_light','Low light')])])
