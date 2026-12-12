"""Burn the editable billing cards into the coastal master. Copy the approved song mix."""
import json, subprocess as sp, os
from geography import ROOT,N,CLIFF,RETURN,FLOAT
from pathlib import Path
here=Path(__file__).parent
# ROOT is .../Environments/Nightwood/Ending
render=ROOT.parents[2]/'Renders/Nightwood'
original=render/'Lhaeira_The_Door_Beneath_the_Night_Stillwater_Final.mp4'
def stamp(t):
 cc=round(t*100);return f'{cc//360000}:{cc//6000%60:02d}:{cc//100%60:02d}.{cc%100:02d}'
def credits(work):
 head='''[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 810
ScaledBorderAndShadow: yes
WrapStyle: 2
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Name,Liberation Serif,45,&H00F4ECEA,&H00FFFFFF,&H99090509,&H9C08070B,0,0,0,0,100,100,3,0,1,0.65,1.4,1,0,0,0,1
Style: Label,Liberation Sans,19,&H00D9D9BC,&H00FFFFFF,&H99090509,&H9C08070B,0,0,0,0,100,100,2.15,0,1,0.55,1,1,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
 for c in json.loads((here/'credits.json').read_text()):
  right=c['side']=='right';x=1815 if right else 105;align=3 if right else 1
  for style,y,text in [('Label',647,c['credit'].upper()),('Name',711,c['caption'])]:
   head+=f'Dialogue: 0,{stamp(c["start"])},{stamp(c["end"])},{style},,0,0,0,,{{\\an{align}\\pos({x},{y})\\fad(950,900)}}{text}\n'
 ass=work/'credits.ass';ass.write_text(head);return ass
def encode(work):
 folder=ROOT/'FramesFinal'
 files=[folder/f'{i:06}.jpeg' for i in range(N)]
 assert all(p.is_file() and p.stat().st_size>2000 for p in files),'Incomplete picture'
 from transitions import composite
 folder=composite(folder,work,N)
 ass=credits(work)
 workfile=render/'.Lhaeira_The_Door_Beneath_the_Night_Ending_Credits.finishing.mp4'
 output=render/'Lhaeira_The_Door_Beneath_the_Night_Ending_Credits_Skyward.mp4'
 chapters=work/'chapters.txt'
 points=[(0,'Nightwood at the shore'),(FLOAT,'Among the cyan tide'),(CLIFF,'Beyond the headland'),(RETURN,'The shattered moon')]
 chapters.write_text(';FFMETADATA1\n'+''.join(f'[CHAPTER]\nTIMEBASE=1/24\nSTART={a}\nEND={b}\ntitle={s}\n' for ((a,s),b) in zip(points,[p[0] for p in points[1:]]+[N])))
 vf=f"scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,ass={ass},fade=t=in:st=0:d=1.15,fade=t=out:st=351.0:d=2.1"
 sp.run(['ffmpeg','-y','-nostdin','-v','warning','-framerate','24','-start_number','0','-i',str(folder/'%06d.jpeg'),'-i',str(original),'-f','ffmetadata','-i',str(chapters),'-map','0:v:0','-map','1:a:0','-map_chapters','2','-vf',vf,'-filter_threads','6','-c:v','libx264','-threads','12','-preset','fast','-crf','16','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-c:a','copy','-metadata','title=The Door Beneath the Night | AetherMecha Ending','-movflags','+faststart',str(workfile)],check=True)
 def probe(p):return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-of','json',str(p)]))
 p=probe(workfile);assert int(p['streams'][0]['nb_frames'])==N and len(p['chapters'])==4
 def soundhash(p):return sp.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a','-c','copy','-f','hash','-hash','sha256','-'])
 assert soundhash(original)==soundhash(workfile)
 sp.run(['ffmpeg','-v','error','-xerror','-i',str(workfile),'-map','0:v','-map','0:a','-f','null','-'],check=True)
 os.replace(workfile,output);print('ENDING VERIFIED',N,output,flush=True)
if __name__=='__main__':
 import sys
 work=Path(sys.argv[1]);work.mkdir(parents=True,exist_ok=True);encode(work)
