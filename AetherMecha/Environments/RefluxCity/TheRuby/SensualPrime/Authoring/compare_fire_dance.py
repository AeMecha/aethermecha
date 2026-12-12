"""A continuous club passage against the approved forest footage, matched by animation phase."""
from bisect import bisect_right
from pathlib import Path
import json,os,subprocess,tempfile
from conform_review import OUT,SOURCE,MIX,ff
from verify_movie import samples,correlation

start=1518
count=360
source=SOURCE/'ApprovedFire'
timeline=json.loads((SOURCE/'timeline.json').read_text())
song=timeline['song']
bounds=([song]+[f for f in timeline['beats'] if f>song])[::16]+[timeline['outage']]
shots={s['shot']:s for s in json.loads((source/'shots.json').read_text())}
def phase(frame):
    j=max(0,bisect_right(bounds,frame)-1)
    return ((frame-bounds[j])/(bounds[j+1]-bounds[j]))%1
def separation(a,b):return abs((a-b+.5)%1-.5)
def main():
    with tempfile.TemporaryDirectory(dir=OUT,prefix='.fire-study-') as tmp:
        work=Path(tmp)
        for name in ('firewide','fireveil','fireeyes'):
            ff('-i',source/(name+'.mp4'),'-vf','scale=960:540','-q:v','2','-start_number',shots[name]['start'],work/(name+'-%06d.jpg'))
        worst=0.
        for i in range(count):
            p=phase(start+i)
            name='firewide' if p<.405 or p>=.884 else 'fireveil' if p<.74 else 'fireeyes'
            shot=shots[name]
            f=min(range(shot['start'],shot['end']),key=lambda f:separation(phase(f),p))
            worst=max(worst,separation(p,phase(f))*192)
            os.link(work/(name+f'-{f:06}.jpg'),work/f'ref-{i:06}.jpg')
        assert worst<1.,worst
        font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
        graph=('[0:v]scale=960:540:in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1[a];'
               '[1:v]scale=960:540:in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1[b];'
               '[a][b]hstack=inputs=2,pad=1920:586:0:0:color=0x111013,'
               f'drawtext=fontfile={font}:text=Lhaeira in the forest:fontsize=21:fontcolor=white:x=20:y=551,'
               f'drawtext=fontfile={font}:text=The Ruby dance floor:fontsize=21:fontcolor=white:x=980:y=551[v]')
        dest=work/'Sensual_Prime_Lhaeira_Dance_Comparison.mp4'
        ff('-framerate',24,'-i',work/'ref-%06d.jpg','-framerate',24,'-start_number',start,'-i',OUT/'HouseMixFrames/%06d.jpeg',
           '-ss',f'{start/24:.9f}','-i',MIX/'HouseMix.wav','-filter_complex_threads',3,'-filter_complex',graph,
           '-map','[v]','-map','2:a:0','-map_chapters','-1','-t','15','-pix_fmt','yuv420p','-c:v','libx264','-preset','fast','-crf','18','-c:a','aac','-b:a','256k','-movflags','+faststart',dest)
        streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(dest)]))['streams']
        assert int(streams[0]['nb_frames'])==count and float(streams[1]['duration'])==15.
        assert correlation(samples(dest,.8,10),samples(MIX/'HouseMix.wav',start/24+.8,10))>.97
        dest.replace(OUT/dest.name)
        print('Published 15-second source comparison. Worst reference offset in source frames:',round(worst,3))
if __name__=='__main__':main()
