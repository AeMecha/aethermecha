"""Conform the Underworks and the moving pursuit, preserving surrounding shots and mixes."""
import argparse,json,os,shutil,subprocess,sys,wave
from pathlib import Path
from fractions import Fraction
import av
import numpy as np

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'SensualPrime/Authoring'))
from conform_review import encode,ff,JPEG_TO_TV,OUT,FEATURE
from spyder_intercut import HUNT_SOURCE,HUNT_FRAMES
HUNT=HUNT_SOURCE+HUNT_FRAMES
RIDE=972
RATE=48000
SPF=RATE//24
UNDER='Spyder_Underworks.mp4'
RIDE_FILE='Spyder_Pump_Run.mp4'
LOCK='Lock_Nine.mp4'
JOIN='Spyder_Underworks_into_Lock_Nine.mp4'

def info(path):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-of','json',str(path)]))
def chapters(path):
    return [(round(float(x['start_time'])*24),x['tags']['title']) for x in info(path).get('chapters',[])]
def frames(path):
    return int(info(path)['streams'][0]['nb_frames'])
def samples(path):
    data=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(path),'-map','0:a:0','-ar',str(RATE),'-ac','2','-c:a','pcm_s16le','-f','s16le','-'])
    return np.frombuffer(data,'<i2').reshape(-1,2)
def wav(path,pcm):
    with wave.open(str(path),'wb') as f:
        f.setparams((2,2,RATE,0,'NONE','none'));f.writeframes(pcm.astype('<i2',copy=False).tobytes())
def payloads(path,kind):
    with av.open(str(path)) as mov:
        stream=getattr(mov.streams,kind)[0]
        yield from (p for p in mov.demux(stream) if p.pts is not None and p.size)

def picture(work,name,pieces):
    path=work/(name+'.pic.mp4');cursor=0
    with av.open(str(pieces[0][0])) as template,av.open(str(path),'w') as mov:
        stream=mov.add_stream_from_template(template.streams.video[0],opaque=True)
        for src,lo,hi in pieces:
            n=0
            for p in payloads(src,'video'):
                frame=round(p.pts*p.time_base*24)
                if frame<lo:continue
                if frame>=hi:break
                assert frame==lo+n and (n or p.is_keyframe),(src,frame,lo)
                p.pts=p.dts=(cursor+n)*512;p.duration=512;p.time_base=Fraction(1,12288)
                p.stream=stream;mov.mux(p);n+=1
            assert n==hi-lo,(src,lo,hi,n);cursor+=n
    return path,cursor

def track(work,name,folder,start,end):
    path=work/(name+'.mp4')
    encode(path,'-framerate',24,'-start_number',start,'-i',folder/'%06d.jpeg','-frames:v',end-start,'-vf',JPEG_TO_TV)
    assert frames(path)==end-start
    return path,0,end-start
def meta(path,marks,n):
    with path.open('w') as f:
        f.write(';FFMETADATA1\n')
        for (a,title),b in zip(marks,[i for i,_ in marks[1:]]+[n]):
            assert b>a
            f.write(f'[CHAPTER]\nTIMEBASE=1/24\nSTART={a}\nEND={b}\ntitle={title}\n')

def mux(work,name,pieces,audio,marks,original=None):
    v,n=picture(work,name,pieces);out=work/name
    inp=['-i',v,'-i',audio]
    if original:
        inp+=['-i',original];maps=['-map_chapters','2','-map_metadata','2']
    else:
        metadata=work/(name+'.meta');meta(metadata,marks,n)
        inp+=['-f','ffmetadata','-i',metadata];maps=['-map_chapters','2','-metadata','title='+name[:-4].replace('_',' ')]
    codec=['-c:a','copy'] if audio.suffix=='.m4a' else ['-c:a','aac','-b:a','320k']
    ff(*inp,'-map','0:v:0','-map','1:a:0',*maps,'-c:v','copy',*codec,'-movie_timescale',48000,'-video_track_timescale',12288,'-movflags','+faststart',out)
    inf=info(out);assert int(inf['streams'][0]['nb_frames'])==n
    assert abs(float(inf['streams'][1]['duration'])-n/24)<.002,(out,n,inf['streams'][1]['duration'])
    return out
def preserved_mix(work,source,frame,voice,stop_frame=None):
    # Encode against the original sample clock, then substitute only AAC packets near this cue.
    start=frame*SPF;n=frames(source)*SPF
    stem=samples(source)[:n].copy()
    before=5*SPF;after=9*SPF
    if stop_frame is not None:after=min(after,stop_frame*SPF-start-len(voice))
    assert after>0
    a=start-before;b=start+len(voice)+after
    x=np.arange(b-a);g=np.interp(x,[0,before,before+len(voice),len(x)-1],[1.,.49,.49,1.])
    window=stem[a:b].astype(float)*g[:,None];window[before:before+len(voice)]+=voice
    stem[a:b]=np.clip(np.rint(window),-32768,32767).astype('<i2')
    sound=work/(source.stem+'.wav');wav(sound,stem)
    encoded=work/(source.stem+'-enc.m4a');ff('-i',sound,'-c:a','aac','-b:a','320k',encoded)
    path=work/(source.stem+'-splice.m4a')
    with av.open(str(source)) as src,av.open(str(encoded)) as alt,av.open(str(path),'w') as out:
        s=src.streams.audio[0];other=alt.streams.audio[0];st=out.add_stream_from_template(s,opaque=True)
        new=iter(p for p in alt.demux(other) if p.pts is not None and p.size);q=next(new)
        for p in src.demux(s):
            if p.pts is None or not p.size:continue
            if a-4096<=p.pts<b+4096:
                while q.pts<p.pts:q=next(new)
                assert p.pts==q.pts
                q.duration=p.duration;p=q
            p.stream=st;out.mux(p)
    return path

def assign(source,dest):
    stage=dest.with_name('.'+dest.name+'.border-staged');shutil.copy2(source,stage);os.replace(stage,dest)
def run(work,backup):
    sys.path.insert(0,str(here.parents[1]/'SpyderEscape/Authoring'))
    from pump_cab_publish import publish
    publish(work,backup)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('work',type=Path);p.add_argument('backup',type=Path)
    a=p.parse_args();run(a.work,a.backup)

