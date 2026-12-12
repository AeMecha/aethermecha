"""Deliver same-lens native stills and the continuous 8 s performance comparison."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import subprocess
base=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream')
out=base/'KilnGate';q=out/'Review';old=base/'Cavern'/'FramesReview';new=out/'FramesReview'
fontfile='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
font=ImageFont.truetype(fontfile,34)
for name,folders in [('Jay_City_Comparison',(old,new)),('Jay_Neutral_Comparison',(q/'Before',q/'After'))]:
 canvas=Image.new('RGB',(3840,880),(15,19,25));d=ImageDraw.Draw(canvas)
 for i,(src,label) in enumerate(zip(folders,['Previous','Refined'])):
  img=Image.open(src/'000456.jpeg');assert img.size==(1920,804);canvas.paste(img,(i*1920,76));d.text((i*1920+37,12),label,font=font,fill=(222,229,230))
 canvas.save(out/(name+'.png'),optimize=True)
# Use the same 12–20 s shot on both sides. Keep source sample timing intact in the music excerpt.
seq=['ffmpeg','-hide_banner','-loglevel','error','-y','-nostdin']
for src in (old,new):seq+=['-framerate','24','-start_number','288','-i',str(src/'%06d.jpeg')]
seq+=['-ss','12','-i',str(Path(__file__).resolve().parents[1]/'Source'/'OpeningDream_Mix.wav')]
filters=[]
for i,label in enumerate(['Previous','Refined']):
 filters.append(f"[{i}:v]scale=1280:536:in_range=full:out_range=tv:out_color_matrix=bt709,pad=1280:588:0:52:color=0x0f1319,drawtext=fontfile={fontfile}:text={label}:fontcolor=0xe3e7e6:fontsize=25:x=22:y=9[v{i}]")
filters.append('[v0][v1]hstack=inputs=2,format=yuv420p[v]')
seq+=['-filter_complex',';'.join(filters),'-map','[v]','-map','2:a:0','-t','8','-c:v','libx264','-threads','8','-preset','fast','-crf','16','-c:a','aac','-b:a','256k','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(out/'Jay_Performance_Comparison.mp4')]
subprocess.run(seq,check=True)

