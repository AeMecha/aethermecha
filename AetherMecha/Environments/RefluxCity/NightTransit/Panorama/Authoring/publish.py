"""Insert only the exterior. Keep the existing AV1 and AAC packet prefix of each edit."""
from pathlib import Path
import itertools
import sys
import av
import numpy as np

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parents[1]/'TheRuby/SpyderTunnel/Authoring'))
import border_publish as film
work=Path('/tmp/tram-panorama')
renders=root.parents[3]/'Renders/RefluxCity'
review=renders/'NightTransit/UpperLine'
review.mkdir(parents=True,exist_ok=True)
frames=504
cut=1176
plates=work/'Final'
first_name='Jay_Night_Transit.mp4'
episode_name='AetherMecha_Continuous_Story.mp4'
destinations=[renders/'TheRuby/SensualPrime'/first_name,renders/episode_name]

def splice_audio(source,start,stem):
    n=start*film.SPF
    prefix=film.samples(source)[:n]
    tail=film.samples(root/'Source'/stem)
    assert len(tail)==frames*film.SPF
    joined=work/(source.stem+'-mix.wav');film.wav(joined,np.vstack((prefix,tail)))
    enc=work/(source.stem+'-encoded.m4a')
    film.ff('-i',joined,'-c:a','aac','-b:a','320k','-movie_timescale',48000,enc)
    splice=work/(source.stem+'-mux.m4a')
    with av.open(str(enc)) as template,av.open(str(splice),'w',options={'movie_timescale':'48000'}) as out:
        stream=out.add_stream_from_template(template.streams.audio[0],opaque=True)
        before=film.payloads(source,'audio')
        for p in film.payloads(enc,'audio'):
            if p.pts<n-1024:
                old=next(before);assert old.pts==p.pts
                p=old
            p.stream=stream;out.mux(p)
    final=work/(source.stem+'-audio.m4a')
    film.ff('-i',splice,'-map','0:a:0','-c:a','copy','-bsf:a',f"setts=duration='min(DURATION,{n+len(tail)}-PTS)':time_base=1/48000",'-movie_timescale',48000,final)
    return final

def assert_prefix(prior,output,kind,count):
    seen=0
    for a,b in itertools.islice(zip(film.payloads(prior,kind),film.payloads(output,kind)),count):
        assert a.pts==b.pts and bytes(a)==bytes(b),(kind,seen)
        seen+=1
    assert seen==count

if __name__=='__main__':
    assert [p.stem for p in sorted(plates.glob('*.jpeg'))]==[f'{f:06d}' for f in range(frames)]
    encoded,_,n=film.track(work,'UpperLine',plates,0,frames)
    picture=work/'UpperLine.709.mp4'
    film.ff('-i',encoded,'-map','0:v:0','-c:v','copy','-bsf:v','av1_metadata=color_primaries=1:transfer_characteristics=1:matrix_coefficients=1:color_range=tv','-video_track_timescale',12288,picture)
    shot=film.mux(work,'Night_Transit_Upper_Line.mp4',[(picture,0,n)],root/'Source/UpperLine.wav',[])
    film.ff('-xerror','-i',shot,'-f','null','-')
    editions=[]
    for j,dest in enumerate(destinations):
        marks=film.chapters(dest);start=cut
        if j:
            assert marks[-1][1]=='Jay | Night Transit';start+=marks[-1][0]
        prior_length=film.frames(dest)
        if prior_length==start+n:
            audio=work/(dest.stem+'-approved.m4a')
            film.ff('-i',dest,'-map','0:a:0','-c:a','copy','-movie_timescale',48000,audio)
        else:
            audio=splice_audio(dest,start,('UpperLine.wav','EpisodeUpperLine.wav')[j])
        output=film.mux(work,dest.name,[(dest,0,start),(picture,0,n)],audio,marks)
        assert film.frames(output)==start+n and film.chapters(output)==marks
        assert_prefix(dest,output,'video',start)
        if prior_length==start+n:
            for old,new in itertools.zip_longest(film.payloads(dest,'audio'),film.payloads(output,'audio')):
                assert old and new and old.pts==new.pts and old.duration==new.duration and bytes(old)==bytes(new)
        else:
            assert_prefix(dest,output,'audio',(start*film.SPF)//1024-1)
        film.ff('-xerror','-ss',max(0,start/24-2),'-i',output,'-f','null','-')
        editions.append((output,dest))
        print('Verified packet continuity',dest.name,start,'frames and',round(start/24,3),'seconds before exterior',flush=True)
    for f,name in [(24,'01_Tracking'),(192,'02_Condenser'),(408,'03_Panorama')]:
        film.ff('-i',plates/f'{f:06d}.jpeg','-frames:v',1,review/(name+'.png'))
    film.assign(shot,review/shot.name)
    for source,dest in editions:film.assign(source,dest)
