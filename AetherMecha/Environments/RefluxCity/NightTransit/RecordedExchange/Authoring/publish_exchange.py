"""Update the exchange in the current edits, including the continuous episode's optical cues."""
import itertools
from pathlib import Path
from tempfile import TemporaryDirectory

import publish as original
from edit import root, new
from publish import film
from publish_pickups import publish as dialogue

def assemble(work, movie, mix, offset, plates):
    # Keep the approved windshield lead-in and the entire exterior pullback from the current film.
    a,b = new[2],new[-2]
    audio_dir=work/'audio'
    audio_dir.mkdir(exist_ok=True)
    mixed=dialogue(movie,mix,offset,audio_dir,full_exchange=True)
    sound=work/(movie.stem+'.m4a')
    film.ff('-i',mixed,'-map','0:a:0','-c:a','copy','-movie_timescale',48000,sound)
    pic,_,count=film.track(work,movie.stem+'-carriage',plates,a,b)
    assert count==b-a
    middle=original.tag(pic)
    total=film.frames(movie)
    marks=film.chapters(movie)
    output=film.mux(work,movie.name,[(movie,0,offset+a),(middle,0,count),
                    (movie,offset+b,total)],sound,marks,original=movie)
    assert film.frames(output)==total and film.chapters(output)==marks
    for i,(old,new_packet) in enumerate(itertools.zip_longest(film.payloads(movie,'video'),film.payloads(output,'video'))):
        assert old and new_packet and (old.pts,old.duration)==(new_packet.pts,new_packet.duration)
        if not offset+a<=i<offset+b: assert bytes(old)==bytes(new_packet),(movie.name,i)
    for old,new_packet in itertools.zip_longest(film.payloads(mixed,'audio'),film.payloads(output,'audio')):
        assert old and new_packet and (old.pts,old.duration,bytes(old))==(new_packet.pts,new_packet.duration,bytes(new_packet))
    film.ff('-xerror','-ss',max(0,offset/24-1),'-i',output,'-f','null','-')
    print('Verified camera timing, bookends, chapters and new dialogue:',movie.name,total,flush=True)
    return output

if __name__=='__main__':
    train=original.dest/'TheRuby/SensualPrime'/original.local_name
    episode=original.dest/original.episode_name
    chapter=film.chapters(episode)[-1]
    assert chapter[1]=='Jay | Night Transit'
    with TemporaryDirectory(prefix='night-transit-duet-') as folder:
        work=Path(folder)
        plates=root/'Frames'
        graded=original.episode_pictures(work/'graded',plates)
        edits=[(assemble(work,train,'TrainMix.wav',0,plates),train),
               (assemble(work,episode,'EpisodeMix.wav',chapter[0],graded),episode)]
        for result,dest in edits: film.assign(result,dest)
