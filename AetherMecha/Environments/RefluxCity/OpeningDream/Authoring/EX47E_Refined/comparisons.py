import sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
sys.path.insert(0,'/mnt/MECHA/AetherMecha/Environments/RefluxCity/OpeningDream/Authoring/Finish')
import grade
root=grade.root.parent/'EX47E_Refined'
def img(n,f):
 x=grade.graded(root/n/f'{f:06}.exr');return Image.fromarray(np.uint8(np.clip(x,0,1)*255))
names=['Silhouette and proportions','Mechanical construction','Functional details','Materials and light','Final animation review']
if __name__=='__main__':
 idx=int(sys.argv[1]);p=root/f'Pass{idx}';b=Image.new('RGB',(1640,1000),(18,18,20));draw=ImageDraw.Draw(b);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',21)
 ref=Image.open('/home/jasonr/Pictures/AetherMecha/mech.png').crop((0,0,893,1024));ref.thumbnail((610,912));b.paste(ref,(0,85));draw.text((16,22),'EX-47E   /   DESIGN REFERENCE',font=font)
 for k,(f,name) in enumerate([(819,'FRONT'),(825,'THREE-QUARTER'),(831,'SIDE'),(837,'REAR')]):
  im=img(p.name,f);im.thumbnail((507,426))
  x=614+(k%2)*511;y=72+(k//2)*448;b.paste(im,(x,y+30));draw.text((x+12,y),name,font=font,fill=(220,214,199))
 draw.text((627,22),f'PASS  {idx}     {names[idx-1].upper()}',font=font,fill=(239,193,123))
 b.save(root/f'EX47E_Review_{idx}.jpg',quality=95)

