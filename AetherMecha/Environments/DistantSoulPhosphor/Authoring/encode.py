"""Join the new performance to the approved chorus at its closed H.264 keyframe."""
import os,sys,subprocess as sp
from concurrent.futures import ThreadPoolExecutor
from collections import deque
import cv2
from phosphor import source,film,media,limit,picture,glass
from songbook import optional_captions
from master import run,packets
def encode_first(path):
    cmd=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-r','24','-s','2560x1080','-i','-','-an','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','fast','-crf','17','-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-force_key_frames','222','-video_track_timescale','12288',str(path)]
    proc=sp.Popen(cmd,stdin=sp.PIPE)
    try:
        with ThreadPoolExecutor(max_workers=4) as pool:
            q=deque(pool.submit(picture,i) for i in range(6))
            for i in range(limit):
                frame=q.popleft().result()
                if i+6<limit:q.append(pool.submit(picture,i+6))
                proc.stdin.write(memoryview(frame))
                if i%600==0:print('Frame',i,'of',limit,flush=True)
        proc.stdin.close()
        if proc.wait():raise RuntimeError('Picture encode failed')
    except BaseException:
        proc.kill();proc.wait();raise
def build():
    cv2.setNumThreads(1)
    work=media/'Edit';work.mkdir(parents=True,exist_ok=True)
    head=work/'performance.mp4';tail=work/'encore.mp4';temp=work/'master.mp4'
    ps=packets(source)
    assert any(round(24*float(p['pts_time']))==limit and 'K' in p['flags'] for p in ps)
    encode_first(head)
    run(['-ss',f'{limit/24+.000004:.6f}','-i',source,'-map','0:v:0','-map_chapters','-1','-map_metadata','-1','-c:v','copy','-video_track_timescale','12288',tail])
    for file,n in [(head,limit),(tail,len(ps)-limit)]:
        ps1=packets(file)
        assert {round(24*float(row['pts_time'])) for row in ps1}==set(range(n)) and len(ps1)==n
    order=work/'order.ffconcat';order.write_text(f"ffconcat version 1.0\nfile 'performance.mp4'\nduration {limit/24:.9f}\nfile 'encore.mp4'\n")
    run(['-f','concat','-safe','0','-i',order,'-i',source,'-f','ffmetadata','-i',glass.voices.approved/'chapters.ffmeta','-map','0:v:0','-map','1:a:0','-map','1:s:0','-map_metadata','2','-map_chapters','2','-c','copy','-tag:v','avc1','-disposition:s:0','0','-metadata:s:s:0','language=eng','-metadata','title=Distant Soul — Phosphor','-metadata','artist=jasonreek','-video_track_timescale','12288','-movflags','+faststart',temp])
    optional_captions(temp);os.replace(temp,film);print('MASTER',film,flush=True)
if __name__=='__main__':build()
