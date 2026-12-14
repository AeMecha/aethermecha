from review import *
from PIL import ImageFont
w=720
e=Image.new('RGB',(w*3,4*(405+44)),(11,18,26))
pen=ImageDraw.Draw(e)
def tag(x,y,s):
    pen.text((x+13,y+8),s,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20),fill=(188,221,234))
for j,(n,part,f) in enumerate([("Pad","Delivery",306),("Dial","Workshop",230),("Test","Workshop",529),("Keys","Workshop",136)]):
    movie=cv2.VideoCapture(str(out.parent/'Foundry'/(part+'.mp4')))
    movie.set(cv2.CAP_PROP_POS_FRAMES,f)
    still=movie.read()[1][:,:,::-1]
    movie.release()
    for i,label in enumerate(['Foundry   ·   6cd4ab19','Meridian   ·   neutral','Meridian   ·   scene']):
        im=Image.fromarray(still if not i else develop((('Lab' if i==1 else 'Film')+n,f)))
        x,y=i*w,j*(405+44)
        tag(x,y,label+'     /     '+part+' %03d'%f)
        e.paste(im.resize((w,405),Image.Resampling.LANCZOS),(x,y+44))
e.save(out/'Controls.png')
e.resize((1254,1043)).save(raw/'panels.jpg',quality=96)
