"""Append the train coda to a selected feature edit and keep the original picture packets."""
from pathlib import Path
import argparse,itertools,os,sys
import av
import numpy as np
from scipy.io.wavfile import read
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'TheRuby/SpyderTunnel/Authoring'))
from border_publish import OUT,FEATURE,frames,samples,track,wav,ff,mux,chapters,payloads,assign
def release(work,source):
    work.mkdir(parents=True,exist_ok=True)
    if any('Night Transit' in label for _,label in chapters(source)):raise ValueError('Select the feature before the train chapter')
    prefix_frames=frames(source);folder=here.parent/'Frames/Master'
    assert [p.stem for p in sorted(folder.glob('*.jpeg'))]==[f'{i:06d}' for i in range(720)]
    motion=track(work,'train-picture',folder,0,720)
    song=here.parent/'Source/NightTransit_FinalMix.wav'
    local=mux(work,'Jay_Night_Transit.mp4',[motion],song,[(0,'Jay | Night Transit')])
    # Re-encode only the boundary AAC packets. Otherwise the original dialogue,
    # music and location mix stay sample-timed and keep their original encoded bytes.
    rate,tail=read(song);assert rate==48000
    prefix_length=prefix_frames*2000
    before=samples(source)[:prefix_length]
    assert len(before)==prefix_length
    full=np.concatenate([before,tail])
    joined_wave=work/'feature.wav';wav(joined_wave,full)
    alt=work/'append-encoded.m4a';ff('-i',joined_wave,'-c:a','aac','-b:a','320k','-movie_timescale',48000,alt)
    joined_audio=work/'append.m4a'
    with av.open(str(source)) as orig,av.open(str(joined_audio),'w',options={'movie_timescale':'48000'}) as dst:
        stream=dst.add_stream_from_template(orig.streams.audio[0],opaque=True)
        boundary=prefix_length-4096;next_timestamp=None
        for pkt in payloads(source,'audio'):
            if pkt.pts>=boundary:
                next_timestamp=pkt.pts;break
            pkt.stream=stream;dst.mux(pkt)
        assert next_timestamp is not None
        for pkt in payloads(alt,'audio'):
            if pkt.pts<next_timestamp:continue
            pkt.stream=stream;dst.mux(pkt)
    out=mux(work,FEATURE,[(source,0,prefix_frames),motion],joined_audio,chapters(source)+[(prefix_frames,'Jay | Night Transit')])
    assert frames(out)==prefix_frames+720
    assert chapters(out)[:-1]==chapters(source)
    assert chapters(out)[-1]==(prefix_frames,'Jay | Night Transit')
    for old,new in zip(payloads(source,'video'),itertools.islice(payloads(out,'video'),prefix_frames),strict=True):
        assert old.pts==new.pts and bytes(old)==bytes(new)
    for a,b in zip(payloads(source,'audio'),payloads(out,'audio')):
        if a.pts>=boundary:break
        assert a.pts==b.pts and bytes(a)==bytes(b)
    for movie in (local,out):
        ff('-nostats','-xerror','-threads',8,'-i',movie,'-map','0:v:0','-map','0:a:0','-f','null','-')
    actual=samples(out)[prefix_length:prefix_length+len(tail)]
    corr=np.corrcoef(actual[::11].ravel(),tail[::11].ravel())[0,1];assert corr>.98,corr
    for movie in (local,out):assign(movie,OUT/movie.name)
    print('PUBLISHED',local.name,out.name,'cut at',prefix_frames/24,'mix correlation',corr,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('work',type=Path)
    args=p.parse_args();release(args.work,args.source)

