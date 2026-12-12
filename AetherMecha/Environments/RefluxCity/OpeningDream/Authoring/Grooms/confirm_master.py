from pathlib import Path
import json,subprocess,hashlib,os
from fractions import Fraction
from publish import original,grade,changed
root=grade.root
def run(*args):
    return subprocess.check_output(args,text=True).strip()
for ext in ('mp4','mov'):
    name='AetherMecha_Opening_Dream'+('_10bit' if ext=='mov' else '')+'.'+ext
    out=root/name
    spec=json.loads(run('ffprobe','-v','error','-show_streams','-of','json',str(out)))['streams']
    v=next(s for s in spec if s['codec_type']=='video')
    a=next(s for s in spec if s['codec_type']=='audio')
    assert (v['width'],v['height'],v['nb_frames'],Fraction(v['avg_frame_rate']))==(3840,1608,'1992',24)
    assert abs(float(a['duration'])-83.)<.03
    pts=run('ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts','-of','csv=p=0',str(out))
    timing=sorted(int(x.split(',')[0]) for x in pts.splitlines() if x.strip())
    assert len(set(timing))==1992 and all(Fraction(y-x)*Fraction(v['time_base'])==Fraction(1,24) for x,y in zip(timing,timing[1:]))
    print(ext,v['codec_name'],v['pix_fmt'],len(timing),'frames',a['codec_name'],a['duration'])
    hash_audio=lambda p:run('ffmpeg','-v','error','-i',str(p),'-map','0:a:0','-c:a',('pcm_s24le' if ext=='mov' else 'copy'),'-f','hash','-hash','sha256','-')
    assert hash_audio(out)==hash_audio(original/name),('soundtrack',ext)
frames=list((root/'Master').glob('*.exr'))
assert len(frames)==1992
for i in range(1992):
    file=Path('Master')/f'{i:06}.exr'
    assert (os.path.samefile(root/file,original/file)) != changed(i), i
print('Approved soundtrack and untouched picture verified. All four character render ranges are new.')
