from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
r=Path(__file__).resolve().parents[1]/'Renders'
def font(size):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',size)
def sheet(filename,rows):
 wide=1430;g=10;edge=22
 out=Image.new('RGB',(wide,77+sum(h+38 for h,items in rows)+edge),(26,28,30))
 draw=ImageDraw.Draw(out);draw.text((edge,15),'JAY',font=font(39),fill='#e0dfda')
 draw.text((110,32),'PRE-AETHERMECHA',font=font(18),fill='#aebac0');y=75
 for h,items in rows:
  w=(wide-2*edge-g*(len(items)-1))//len(items)
  for i,(name,label) in enumerate(items):
   p=Image.open(r/(name+'.png')).convert('RGB');tile=Image.new('RGB',(w,h),p.getpixel((1,1)));p.thumbnail((w,h),Image.Resampling.LANCZOS)
   tile.paste(p,((w-p.width)//2,(h-p.height)//2));x=edge+i*(w+g);out.paste(tile,(x,y))
   draw.text((x,y+h+6),label,font=font(17),fill='#deded9')
  y+=h+38
 out.save(r/(filename+'.jpg'),quality=94,subsampling=0)
sheet('Jay_Pre_Character_Sheet',[(615,[('Front','Front'),('Profile','Profile'),('Back','Back')]),(350,[('Face','Face'),('Hair','Uncovered crown'),('Shoes','Canvas slip-ons')])])
sheet('Jay_Pre_Performance',[(400,[('Pose_Blink','Blink'),('Pose_Speaking_A','Speaking / A'),('Pose_Speaking_O','Speaking / O')]),(450,[('Pose_Reach','Reach and twist'),('Pose_Stride','Stride'),('Pose_Seated','Seated')])])
