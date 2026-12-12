"""Update the moving walker in the approved cuts, retaining their separate Lock Nine edits."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse
import sys

import av
import numpy as np

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'SpyderTunnel/Authoring'))
from border_publish import (assign,chapters,ff,frames,HUNT,JOIN,LOCK,mux,OUT,payloads,
                            preserved_mix,RIDE,RIDE_FILE,samples,SPF,track,UNDER,wav,FEATURE)
VOICE=817
SIGN=798

def original_audio(work,source):
    sound=work/(source.stem+'-original.m4a')
    ff('-i',source,'-map','0:a:0','-map_chapters',-1,'-c:a','copy','-movie_timescale',48000,sound)
    return sound

def splice_audio(work,original,edited,start,end):
    result=work/'feature-audio.m4a'
    with av.open(str(original)) as src,av.open(str(result),'w',options={'movie_timescale':'48000'}) as out:
        st=out.add_stream_from_template(src.streams.audio[0],opaque=True)
        for p,q in zip(payloads(original,'audio'),payloads(edited,'audio'),strict=True):
            assert p.pts==q.pts and p.duration==q.duration,(p.pts,q.pts,p.duration,q.duration)
            packet=q if start<=p.pts<end else p
            packet.stream=st;out.mux(packet)
    return result

def original_tail(work,identifier,source,start,end):
    # Replacement shots can finish between IDRs. Bridge to the next original keyframe
    # using lossless YUV so every subsequent approved frame still decodes identically.
    movie=work/(identifier+'-tail.mp4')
    ff('-ss',f'{start/24:.10f}','-i',source,'-map','0:v:0','-frames:v',end-start,'-an','-sn','-dn',
       '-map_chapters',-1,'-c:v','libaom-av1','-usage','realtime','-cpu-used',8,'-row-mt',1,'-threads',8,
       '-crf',0,'-b:v',0,'-lag-in-frames',0,'-g',144,'-pix_fmt','yuv420p','-color_range','tv',
       '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale',12288,movie)
    assert frames(movie)==end-start
    return movie,0,end-start

def shot(work,label,folder,s0,s1,src,offset,bridge):
    insert=track(work,label,folder,s0,s1)
    return [(src,offset,offset+s0),insert,bridge,(src,offset+144,frames(src))]

def publish(work,backup):
    work.mkdir(parents=True,exist_ok=True)
    clean=OUT/'Versions/Before Underworks border check and Ryder order'
    under_src=backup/UNDER;pump_src=backup/RIDE_FILE;lock_src=backup/LOCK;full_src=backup/FEATURE
    dry=samples(here.parents[1]/'SpyderTunnel/Source/Spyder_BorderVoice.wav').astype(float)
    feature_marks=chapters(full_src)
    begin=next(f for f,t in feature_marks if t=='Spyder | Pump Run')
    exchange=next(f for f,t in feature_marks if t=='Lock Nine | The Pump Exchange')
    assert exchange-begin==RIDE
    first_foot=chapters(clean/UNDER)
    assert frames(clean/UNDER)==HUNT
    under=mux(work,UNDER,[(under_src,0,HUNT)],original_audio(work,clean/UNDER),first_foot)

    pump_folder=OUT/'PumpRunFrames';market=here.parent/'MarketRunnerFrames';crossing=here.parent/'CrossingRunnerFrames'
    with ThreadPoolExecutor(max_workers=3) as pool:
        pursuit=pool.submit(track,work,'pump-native',pump_folder,0,RIDE)
        market_tail=pool.submit(original_tail,work,'market',lock_src,110,144)
        crossing_tail=pool.submit(original_tail,work,'exchange',pump_src,RIDE+102,RIDE+144)
        chase=pursuit.result();market_tail=market_tail.result();crossing_tail=crossing_tail.result()
    stand=shot(work,'market-ride',market,40,110,lock_src,0,market_tail)
    lock=mux(work,LOCK,stand,original_audio(work,lock_src),[],original=lock_src)
    crossing_cut=shot(work,'long-ride',crossing,82,102,pump_src,RIDE,crossing_tail)
    # The feature and pump-plus-battle edit share the longer original Lock Nine shot.
    # Use each one's approved original packets on both sides of the pickup.
    _,insert,bridge,_=crossing_cut
    mix=preserved_mix(work,clean/RIDE_FILE,VOICE,dry,stop_frame=RIDE)
    pump=mux(work,RIDE_FILE,[chase,*crossing_cut],mix,[],original=pump_src)
    mix=preserved_mix(work,clean/FEATURE,begin+VOICE,dry,stop_frame=exchange)
    mix=splice_audio(work,full_src,mix,(begin+785)*SPF-4096,exchange*SPF+4096)
    feature=mux(work,FEATURE,[(full_src,0,begin),chase,(full_src,exchange,exchange+82),
                              insert,bridge,(full_src,exchange+144,frames(full_src))],mix,[],original=full_src)
    sound=work/'joined.wav'
    joined_pcm=np.concatenate([samples(under)[:HUNT*SPF],samples(pump)[:RIDE*SPF],samples(lock)[:frames(lock)*SPF]])
    wav(sound,joined_pcm)
    joined=mux(work,JOIN,[(under,0,HUNT),chase,(lock,0,frames(lock))],sound,
               first_foot+[(HUNT,'Spyder | Pump Run'),(HUNT+SIGN,'Reflux City border check'),
                           (HUNT+RIDE,'Lock Nine | The Pump Exchange')])
    outputs=(under,pump,lock,joined,feature)
    for item in outputs:
        ff('-xerror','-threads',8,'-i',item,'-map','0:v:0','-map','0:a:0','-f','null','-')
    def same(a,b,kind,lo=0,hi=None):
        from itertools import islice
        for p,q in zip(islice(payloads(a,kind),lo,hi),islice(payloads(b,kind),lo,hi),strict=True):
            assert bytes(p)==bytes(q),(a,b,kind,p.pts)
    same(lock,lock_src,'audio');same(lock,lock_src,'video',144);same(under,under_src,'video',0,HUNT)
    same(feature,full_src,'video',0,begin);same(feature,full_src,'video',exchange+144)
    a=VOICE*SPF
    check=samples(pump)[a:a+len(dry)].astype(float)-.49*samples(clean/RIDE_FILE)[a:a+len(dry)]
    cor=float(np.corrcoef(check.ravel(),dry.ravel())[0,1])
    assert cor>.97,cor
    for f in outputs:assign(f,OUT/f.name)
    print('PUBLISHED',[(f.name,frames(f)) for f in outputs],'dialogue correlation',cor,flush=True)
if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument('work',type=Path);cli.add_argument('backup',type=Path)
    args=cli.parse_args();publish(args.work,args.backup)

