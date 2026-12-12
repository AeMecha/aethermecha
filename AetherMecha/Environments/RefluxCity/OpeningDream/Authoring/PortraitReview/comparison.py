from pathlib import Path
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageCms
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Finish'))
import grade
ROOT=grade.root.parent/'SkinEyeReview'
fonts=Path('/usr/share/fonts/truetype/dejavu')
def font(size,bold=False):
    return ImageFont.truetype(str(fonts/('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')),size)
profile=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
def display_image(path):
    # The film's output is display-referred Rec.709 / BT.1886. Convert its
    # display light to the sRGB transfer function for a colour-managed still.
    code=np.clip(grade.graded(path),0,1)
    light=code**2.4
    srgb=np.where(light<=.0031308,12.92*light,1.055*light**(1/2.4)-.055)
    return Image.fromarray(np.uint8(np.clip(srgb,0,1)*255+.5))
def fitcrop(im,rect,w,h):
    return im.crop(rect).resize((w,h),Image.Resampling.LANCZOS)
def make(who,i,main,eye):
    W=1080;gutter=8;pad=28;header=74
    main_h=round(W*(main[3]-main[1])/(main[2]-main[0]))
    eye_h=round(W*(eye[3]-eye[1])/(eye[2]-eye[0]))
    eyebrow=40
    board=Image.new('RGB',(2*W+gutter,header+main_h+eyebrow+eye_h),(18,21,26))
    draw=ImageDraw.Draw(board)
    for col,state in enumerate(('Before','After')):
        im=display_image(ROOT/'Frames'/(who+state)/f'{i:06}.exr')
        x=col*(W+gutter)
        draw.text((x+pad,12),state,fill=(245,243,238),font=font(26,True))
        desc=(who+'  /  groomed film') if col==0 else 'Subsurface Profile skin  +  Eye shading'
        draw.text((x+pad,47),desc,fill=(185,190,196),font=font(16))
        board.paste(fitcrop(im,main,W,main_h),(x,header))
        draw.text((x+pad,header+main_h+10),'Eye detail',fill=(211,213,216),font=font(16))
        board.paste(fitcrop(im,eye,W,eye_h),(x,header+main_h+eyebrow))
    board.save(ROOT/(who+'_Skin_and_Eyes.png'),icc_profile=profile)
    return board
if __name__=='__main__':
    for who,i,main,eye in [('Jay',390,(1000,260,2650,1410),(1485,707,2241,957)),('Lhaeira',1934,(618,370,2708,1545),(1250,797,2192,1027))]:
        if len(sys.argv)>1 and who!=sys.argv[1]:continue
        board=make(who,i,main,eye)
        board.thumbnail((1000,800),Image.Resampling.LANCZOS)
        board.save('/tmp/ruby-portrait-review/'+who+'_check.jpg',quality=94)
