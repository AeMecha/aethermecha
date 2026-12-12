"""Only recode picture around the new handoffs. Carry the original sound, captions and ending."""
import json,subprocess as sp,sys,os
from pathlib import Path
from collections import deque
from concurrent.futures import ThreadPoolExecutor
import cv2
from reflections import source_frame,passes,approved,movie,voices,splice_frame
from songbook import optional_captions
work=passes/'Edit'
edits=[(139,1610),(3343,3898),(4044,4378),(4659,splice_frame)]
count=7674
def run(args):sp.run(['ffmpeg','-nostdin','-v','error','-y',*map(str,args)],check=True)
def encode(path,a,b):
    args=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pixel_format','bgr24','-video_size','2560x1080','-framerate','24','-i','-','-an','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-crf','17','-preset','fast','-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-video_track_timescale','12288',str(path)]
    proc=sp.Popen(args,stdin=sp.PIPE)
    try:
        with ThreadPoolExecutor(max_workers=4) as pool:
            q=deque(pool.submit(source_frame,i) for i in range(a,min(b,a+5)))
            for i in range(a,b):
                frame=q.popleft().result()
                if i+5<b:q.append(pool.submit(source_frame,i+5))
                proc.stdin.write(memoryview(frame))
                if (i-a)%480==0:print('Picture',i,'of',b,flush=True)
        proc.stdin.close()
        if proc.wait():raise RuntimeError(path)
    except BaseException:
        proc.kill();proc.wait();raise
def packets(path):
    raw=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time,flags','-of','json',path])
    return json.loads(raw)['packets']
def capture(path,a,b):
    run(['-ss',f'{a/24+.000004:.6f}','-i',approved,'-map','0:v:0','-map_chapters','-1','-map_metadata','-1','-frames:v',b-a,'-c:v','copy','-video_track_timescale','12288',path])
def build():
    cv2.setNumThreads(1)
    work.mkdir(parents=True,exist_ok=True)
    source=packets(approved)
    keys={round(float(p['pts_time'])*24) for p in source if 'K' in p['flags']}
    assert len(source)==count
    cuts=[0]+[n for pair in edits for n in pair]+[count]
    assert set(cuts[:-1])<=keys,sorted(set(cuts[:-1])-keys)
    cmd=['ffconcat version 1.0']
    for j,(a,b) in enumerate(zip(cuts,cuts[1:])):
        p=work/f'segment{j:02d}.mp4'
        if (a,b) in edits:encode(p,a,b)
        else:capture(p,a,b)
        stream=packets(p)
        pts={round(float(v['pts_time'])*24) for v in stream}
        assert len(stream)==b-a and pts==set(range(b-a)),(p,len(stream),min(pts),max(pts))
        cmd+= [f"file '{p.name}'",f'duration {(b-a)/24:.9f}']
        print('Segment',a,b,flush=True)
    join=work/'picture.ffconcat';join.write_text('\n'.join(cmd)+'\n')
    temp=work/'complete.mp4'
    meta=voices.approved/'chapters.ffmeta'
    run(['-f','concat','-safe','0','-i',join,'-i',approved,'-f','ffmetadata','-i',meta,'-map','0:v:0','-map','1:a:0','-map','1:s:0','-map_chapters','2','-map_metadata','2','-c','copy','-tag:v','avc1','-disposition:s:0','0','-metadata:s:s:0','language=eng','-metadata','title=Distant Soul — Reflections','-metadata','artist=jasonreek','-video_track_timescale','12288','-movflags','+faststart',temp])
    optional_captions(temp);os.replace(temp,movie)
    print('MASTER',movie,flush=True)
if __name__=='__main__':build()
