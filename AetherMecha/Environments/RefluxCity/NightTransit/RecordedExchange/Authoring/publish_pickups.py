"""Publish recorded dialogue on the original AAC clock, preserving the surrounding soundtrack."""
import itertools
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import av
import numpy as np

from edit import root, speaker_starts, start
sys.path.insert(0,str(root.parents[1]/'TheRuby/SpyderTunnel/Authoring'))
import border_publish as film

renders = root.parents[3]/'Renders/RefluxCity'
def publish(movie, mix_name, chapter, work, *, full_exchange=False):
    mix = film.samples(root/'Source'/mix_name)
    voice_samples = len(film.samples(root/'Source/RecordedExchange.wav'))
    spans = []
    for index in range(0,len(speaker_starts),2):
        a = round(film.RATE*speaker_starts[index])
        b = round(film.RATE*speaker_starts[index+1]) if index+1<len(speaker_starts) else voice_samples
        spans.append(((chapter+start)*film.SPF+a, (chapter+start)*film.SPF+b))
    if full_exchange:
        spans = [(spans[0][0], spans[-1][1])]
    # Include pre-roll on the original packet grid. Keep each neighbor's original
    # bytes in the long spaces between turns, including the rest of the episode.
    origin = max(0, (chapter*film.SPF//1024-6)*1024)
    pre = chapter*film.SPF-origin
    original = film.samples(movie)
    segment = np.concatenate([original[origin:origin+pre],mix])
    wav = work/'replacement.wav'
    encoded = work/'replacement.m4a'
    film.wav(wav,segment)
    film.ff('-i',wav,'-c:a','aac','-b:a','320k','-movie_timescale',48000,encoded)
    should_change = lambda pts: any(a-1024 <= pts < b+1024 for a,b in spans)
    patches = {p.pts+origin:p for p in film.payloads(encoded,'audio') if should_change(p.pts+origin)}
    splice = work/'spliced.m4a'
    with av.open(str(movie)) as before,av.open(str(splice),'w',options={'movie_timescale':'48000'}) as out:
        src=before.streams.audio[0]
        st=out.add_stream_from_template(src,opaque=True)
        for p in before.demux(src):
            if p.pts is None or not p.size:continue
            if should_change(p.pts):
                new=patches.pop(p.pts)
                new.pts,new.dts,new.duration=p.pts,p.dts,p.duration
                p=new
            p.stream=st
            out.mux(p)
    assert not patches
    out=work/movie.name
    film.ff('-i',movie,'-i',splice,'-map','0:v:0','-map','1:a','-map_metadata','0','-map_chapters','0',
            '-c','copy','-bsf:a',f"setts=duration='min(DURATION,{film.frames(movie)*film.SPF}-PTS)':time_base=1/48000",'-movie_timescale',48000,'-video_track_timescale',12288,'-movflags','+faststart',out)
    for kind in ('audio','video'):
        kept=changed=0
        for a,b in itertools.zip_longest(film.payloads(movie,kind),film.payloads(out,kind)):
            assert a and b and (a.pts,a.duration)==(b.pts,b.duration),(kind,a,b)
            if kind=='audio' and should_change(a.pts): changed+=1
            else:
                assert bytes(a)==bytes(b),(kind,a.pts)
                kept+=1
        print(movie.name,kind,'untouched packets',kept,'pickup packets',changed,flush=True)
    assert film.chapters(out)==film.chapters(movie)
    decoded=film.samples(out)
    for a,b in spans:
        ref=mix[a-chapter*film.SPF:b-chapter*film.SPF]
        score=np.corrcoef(decoded[a:b:4].ravel(),ref[::4].ravel())[0,1]
        assert score>.97,(movie,a,score)
    return out

if __name__=='__main__':
    train=renders/'TheRuby/SensualPrime/Jay_Night_Transit.mp4'
    episode=renders/'AetherMecha_Continuous_Story.mp4'
    ending=film.chapters(episode)[-1]
    assert ending[1]=='Jay | Night Transit'
    with TemporaryDirectory(prefix='night-pickups-') as folder:
        work=Path(folder)
        editions=[(publish(train,'TrainMix.wav',0,work),train),
                  (publish(episode,'EpisodeMix.wav',ending[0],work),episode)]
        for source,dest in editions: film.assign(source,dest)
