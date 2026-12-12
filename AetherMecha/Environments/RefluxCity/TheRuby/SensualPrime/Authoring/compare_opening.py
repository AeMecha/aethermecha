"""Play the same fifteen seconds in sync, with the released cut and new photography side by side."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile
from conform_review import OUT, MIX, ff

base=OUT/'The_Ruby_Sensual_Prime_House_Mix.mp4'
frames=Path(sys.argv[1]) if len(sys.argv)>1 else OUT/'HouseMixFrames'
start=1516
duration=15
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
common='scale=960:540,setsar=1'
graph=(f'[0:v]{common},setpts=PTS-STARTPTS[prev];'
       f'[1:v]scale=960:540:in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1,setpts=PTS-STARTPTS[new];'
       f'[prev][new]hstack=inputs=2,pad=1920:586:0:0:color=0x111013,'
       f'drawtext=fontfile={font}:text=Previous cut:fontsize=21:fontcolor=white:x=20:y=551,'
       f'drawtext=fontfile={font}:text=After Dark:fontsize=21:fontcolor=white:x=980:y=551[v]')
with tempfile.TemporaryDirectory(dir=OUT,prefix='.duet-review-') as work:
    dest=Path(work)/'Sensual_Prime_After_Dark_Comparison.mp4'
    ff('-ss',f'{start/24:.9f}','-i',base,'-framerate',24,'-start_number',start,'-i',frames/'%06d.jpeg',
       '-ss',f'{start/24:.9f}','-i',MIX/'HouseMix.wav','-filter_complex_threads',3,'-filter_complex',graph,
       '-map','[v]','-map','2:a:0','-map_chapters','-1','-t',duration,'-pix_fmt','yuv420p','-c:v','libx264','-crf',18,'-preset','fast',
       '-c:a','aac','-b:a','256k','-movflags','+faststart',dest)
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(dest)]))
    assert int(info['streams'][0]['nb_frames'])==360 and abs(float(info['streams'][1]['duration'])-15)<.001
    dest.replace(OUT/dest.name)
