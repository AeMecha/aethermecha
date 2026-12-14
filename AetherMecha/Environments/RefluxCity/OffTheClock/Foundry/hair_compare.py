from review import *
from PIL import ImageFont
w=485; h=495
board=Image.new('RGB',(w*3+80,h*4+100),'#0a1018')
pen=ImageDraw.Draw(board)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
pen.text((20,14),'OFF THE CLOCK    /    JAY      •      SHAPE STUDY     /     MATCHED PIGMENT AND LIGHT',font=font,fill='#91b9cb')
for c,(job,title) in enumerate([('Dream','Opening Dream   /   Cloud Layers'),('Previous','Previous    /    6d613897'),('Neutral','Off duty    /    Swept')]):
 x=c*w+24
 pen.text((x,57),title,font=font,fill='#deddd9')
 for i in range(4):
  if not (raw/(job+"Test")/f"{i:06}.exr").exists():continue
  img=Image.fromarray(develop((job+'Test',i))).crop((238,20,718,510))
  board.paste(img,(x,89+h*i))
board.save(out/'Jay.png')
board.resize((960,1278)).save(raw/'study.jpg',quality=94)
