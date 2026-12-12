"""Write matched views from the preceding native render, using identical camera frames."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys,subprocess
root=Path(__file__).resolve().parents[1]
out=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/NeonWard')
previous=out.parent/'CityPass01'
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
heading=ImageFont.truetype(font,26);small=ImageFont.truetype(font,20)
bg=(15,19,25);ink=(234,230,218);sub=(179,194,204)
def get(base,f,clean=False):
 return Image.open(base/('FramesCleanTail' if clean and f>=1440 else 'FramesReview')/f'{f:06d}.jpeg').convert('RGB')
def panel(path,keys,region=None):
 width=880;height=round(880*804/1920) if not region else round(880*(region[3]-region[1])/(region[2]-region[0]))
 top=52;label=39;gap=8
 board=Image.new('RGB',(width*2+gap,top+len(keys)*(label+height+gap)),bg);dr=ImageDraw.Draw(board)
 for j,s in enumerate(('Previous opening','Revised opening')):dr.text((16+j*(width+gap),8),s,font=heading,fill=ink)
 for i,(f,text) in enumerate(keys):
  row=top+i*(label+height+gap);dr.text((16,row+2),text,font=small,fill=sub)
  for j,base in enumerate([previous,out]):
   im=get(base,f,True)
   if region:im=im.crop(region)
   im=im.resize((width,height),Image.Resampling.LANCZOS)
   board.paste(im,((width+gap)*j,row+label))
 board.save(out/path,optimize=True)
panel('Reflux_City_Comparison.png',[(1008,'00:42.000   |   Clearing the rock above the Bellows'),(1188,'00:49.500   |   Kiln Gate platform and transfer levels'),(1680,'01:10.000   |   Settled wide, clean plate')])
panel('Jay_Front_Comparison.png',[(450,'00:18.750   |   Crew neck in three-quarter profile'),(1320,'00:55.000   |   Front neckline as Jay looks up')],(525,280,1475,720))
video=out/'Reflux_City_Reveal.mp4'
subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-framerate','24','-start_number','792','-i',str(out/'FramesReview/%06d.jpeg'),'-ss','33','-i',str(root/'Source/OpeningDream_Mix.wav'),'-t','42','-map','0:v:0','-map','1:a:0','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-threads','12','-preset','fast','-crf','16','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','320k','-movflags','+faststart',str(video)],check=True)
subprocess.run(['ffmpeg','-loglevel','error','-xerror','-i',str(video),'-f','null','-'],check=True)

