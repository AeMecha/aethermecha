"""Dip to black on the split-screen reveal. Keep the existing audio and edit timing."""
import json
import math
import os
from pathlib import Path
import subprocess as sp
import sys
import tempfile

import numpy as np

renders = Path('/mnt/MECHA/AetherMecha/Renders/DistantSoul')
source = renders / 'Distant_Soul_The_Walk.mp4'
destination = renders / 'Distant_Soul_The_Walk_Fade.mp4'
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'DistantSoulUndergrowth/Authoring'))
from songbook import optional_captions

fps = 24
start, black, return_start, finish = (second * fps for second in (220, 222, 225, 229))
ffmpeg = ['ffmpeg', '-nostdin', '-hide_banner', '-v', 'error', '-y']


def packets(path):
    cmd = ['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time,flags','-of','json',path]
    return [(round(float(p['pts_time'])*fps),p['flags']) for p in json.loads(sp.check_output(cmd))['packets']]


def gain(frame):
    if frame < black:
        u = (black - frame) / (black - start)
    elif frame <= return_start:
        return 0.
    else:
        u = (frame - return_start) / (finish - return_start)
    return .5 - .5 * math.cos(math.pi * min(1.,max(0.,u)))


def build():
    timeline = packets(source)
    # The 3:40 frame ends a complete group of reordered pictures. The next
    # independent picture following the fade is the splice back to the master.
    first = start + 1
    assert {p for p,_ in timeline[:first]} == set(range(first))
    stop = next(p for p,flags in timeline if p>=finish and 'K' in flags)
    assert stop-finish <= 12
    width,height = 2560,1080
    luma_size = width*height
    frame_size = luma_size*3//2
    levels = np.arange(256,dtype=np.float64)
    with tempfile.TemporaryDirectory(dir=renders/'TakeTwo/Edit',prefix='reveal-') as tmp:
        work = Path(tmp)
        prefix, effect, suffix = [work / (name+'.mp4') for name in ('before','fade','after')]
        track = ['-map','0:v:0','-map_metadata','-1','-map_chapters','-1']
        timescale = ['-video_track_timescale','12288']
        sp.run([*ffmpeg,'-i',source,*track,'-frames:v',str(first),'-c:v','copy',*timescale,prefix],check=True)
        sp.run([*ffmpeg,'-ss',f'{stop/fps+.000004:.6f}','-i',source,*track,'-c:v','copy',*timescale,suffix],check=True)
        with sp.Popen([*ffmpeg,'-ss',f'{first/fps:.9f}','-i',source,*track,'-frames:v',str(stop-first),'-pix_fmt','yuv420p','-f','rawvideo','-'],stdout=sp.PIPE) as decoder, \
             sp.Popen([*ffmpeg,'-f','rawvideo','-pix_fmt','yuv420p','-s',f'{width}x{height}','-r',str(fps),'-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-i','-','-an','-c:v','libx264','-preset','slow','-crf','11','-force_key_frames',f'expr:eq(n,{black-first})+eq(n,{return_start-first})','-profile:v','high','-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',*timescale,effect],stdin=sp.PIPE) as encoder:
            for i in range(first,stop):
                raw=decoder.stdout.read(frame_size)
                if len(raw)!=frame_size:raise RuntimeError(f'Incomplete source frame {i}')
                factor=gain(i)
                if factor<1.:
                    frame=np.frombuffer(raw,dtype=np.uint8)
                    for plane,neutral in ((frame[:luma_size],16),(frame[luma_size:],128)):
                        lut=np.rint(neutral+(levels-neutral)*factor).astype(np.uint8)
                        encoder.stdin.write(lut[plane].tobytes())
                else:
                    encoder.stdin.write(raw)
            encoder.stdin.close()
            if decoder.wait() or encoder.wait():raise RuntimeError('Picture pipeline failed')
        order = work/'order.ffconcat'
        cuts=[(prefix,first),(effect,stop-first),(suffix,len(timeline)-stop)]
        for path,count in cuts:
            ts=packets(path)
            assert len(ts)==count and {p for p,_ in ts}==set(range(count)),path
        order.write_text('ffconcat version 1.0\n'+''.join(f"file '{p.name}'\nduration {n/fps:.9f}\n" for p,n in cuts))
        temp=work/'master.mp4'
        sp.run([*ffmpeg,'-f','concat','-safe','0','-i',order,'-i',source,'-map','0:v:0','-map','1:a:0','-map','1:s:0','-map_metadata','1','-map_chapters','1','-c','copy','-tag:v','avc1','-disposition:s:0','0','-metadata:s:s:0','language=eng','-movflags','+faststart',*timescale,temp],check=True)
        optional_captions(temp)
        os.replace(temp,destination)
    print(destination)

if __name__=='__main__':
    build()
