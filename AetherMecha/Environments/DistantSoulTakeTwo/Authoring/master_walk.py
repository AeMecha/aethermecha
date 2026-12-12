"""Render the revised opening and splice directly into the existing 3:42 keyframe."""
import os,sys
from edit import *
import encode as encoder
def build():
    cv2.setNumThreads(1)
    work=media/'Edit';work.mkdir(parents=True,exist_ok=True)
    head=work/'walk.mp4';tail=work/'ending.mp4'
    encoder.picture=picture;encoder.limit=limit
    assert any(round(24*float(p['pts_time']))==limit and 'K' in p['flags'] for p in packets(approved))
    encoder.encode_first(head)
    run(['-ss','222.000004','-i',approved,'-map','0:v:0','-map_chapters','-1','-map_metadata','-1','-c:v','copy','-video_track_timescale','12288',tail])
    for part,n in [(head,limit),(tail,7674-limit)]:
        rows=packets(part);assert len(rows)==n and {round(float(p['pts_time'])*24) for p in rows}==set(range(n))
    join=work/'join.ffconcat';join.write_text("ffconcat version 1.0\nfile 'walk.mp4'\nduration 222.000000\nfile 'ending.mp4'\n")
    temp=work/'master.mp4'
    run(['-f','concat','-safe','0','-i',join,'-i',approved,'-map','0:v:0','-map','1:a:0','-map','1:s:0','-map_chapters','1','-map_metadata','1','-c','copy','-tag:v','avc1','-disposition:s:0','0','-metadata:s:s:0','language=eng','-metadata','title=Distant Soul — The Walk','-movflags','+faststart','-video_track_timescale','12288',temp])
    optional_captions(temp);os.replace(temp,film);print('MASTER',film,flush=True)
if __name__=='__main__':build()
