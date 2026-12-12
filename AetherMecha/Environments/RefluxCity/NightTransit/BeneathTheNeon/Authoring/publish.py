"""Conform the rendered sequence and append it at the current episode's transit chapter."""
import json, itertools, os, shutil, subprocess, sys
from pathlib import Path
import av
import numpy as np
from scipy.io import wavfile

root = Path(__file__).resolve().parents[1]
reflux = root.parents[1]
sys.path.insert(0, str(reflux/'TheRuby/SpyderTunnel/Authoring'))
import border_publish as film
render = Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity')
work = Path('/tmp/beneathneon/publish')
work.mkdir(parents=True, exist_ok=True)
feature = render/'AetherMecha_Continuous_Story.mp4'
new_title = 'Reflux_City_Beneath_the_Neon.mp4'
episode_title = 'AetherMecha_Continuous_Story_Beneath_the_Neon.mp4'
original_chapters = film.chapters(feature)
boundary, title = original_chapters[-1]
assert 'Night Transit' in title
shots = json.loads((root/'Source/edit.json').read_text())
length = shots[-1][1]
assert len(shots)==44 and shots[0][0]==0 and all(l[1]==r[0] for l,r in zip(shots,shots[1:]))
chapters = [(shots[next(i for i,r in enumerate(shots) if r[2].startswith(label+' '))][0],name) for label,name in [
    ('01','Jay and Ryder | The last local'),('14','Reflux City | Beneath the Neon'),
    ('17','The night wards'),('24','The municipal seal'),('28','Cinder Row'),
    ('32','Service and Rewind'),('34','The two bays'),('38','After shift')]]

def start_assembly():
    rate, tail = wavfile.read(root/'Source/FilmMix.wav')
    assert rate==film.RATE and tail.shape==(length*film.SPF,2)
    head=film.samples(feature)[:boundary*film.SPF].copy()
    # Keep the earlier feature mix, only softening its last 4 ms at the edit.
    head[-192:]=(head[-192:]*np.linspace(1,0,192)[:,None]).astype(np.int16)
    pcm=work/'Episode.wav'
    film.wav(pcm,np.vstack([head,tail]))
    film.ff('-i',pcm,'-c:a','aac','-b:a','320k',work/'EpisodeEncoded.m4a')
    # Use the previous movie's encoded packets up to the AAC overlap at the cut.
    path=work/'EpisodeAudio.m4a'
    with av.open(str(feature)) as old, av.open(str(work/'EpisodeEncoded.m4a')) as encoded, av.open(str(path),'w') as out:
        before=old.streams.audio[0];after=encoded.streams.audio[0]
        stream=out.add_stream_from_template(after,opaque=True)
        packets=(p for p in old.demux(before) if p.pts is not None and p.size)
        for packet in encoded.demux(after):
            if packet.pts is None or not packet.size:continue
            if packet.pts<boundary*film.SPF-3072:
                prev=next(packets)
                assert packet.pts==prev.pts and packet.duration==prev.duration
                packet=prev
            packet.stream=stream;out.mux(packet)
    print('Episode audio ready',flush=True)

def conform():
    if not (work/'EpisodeAudio.m4a').exists():
        start_assembly()
    source=work/'frames';source.mkdir(exist_ok=True)
    takes=[('Gate',3084,3218),('GlassIn',0,152),('GlassOut',1276,1397),('Crowd',1922,3839),('Bay',4822,5026)]
    for i in range(length):
        name=next((n for n,a,b in takes if a<=i<b),'Master')
        p=root/'Frames'/name/f'{i:06d}.jpeg';assert p.is_file() and p.stat().st_size>2800,p
        link=source/p.name
        if link.is_symlink() and link.readlink()!=p:link.unlink()
        if not link.exists():link.symlink_to(p)
    encoded=work/'NeonPicture.mp4'
    if encoded.exists() and encoded.stat().st_mtime>max(p.stat().st_mtime for p in source.iterdir()) and film.frames(encoded)==length:
        newpic=(encoded,0,length)
    else:newpic=film.track(work,'NeonPicture',source,0,length)
    # Store the same Rec.709 transfer and primaries in the elementary stream and
    # container. Some NVIDIA encoders otherwise label only the YUV matrix.
    tagged=work/'NeonPicture709.mp4'
    film.ff('-i',newpic[0],'-map','0:v:0','-c:v','copy','-bsf:v',
            'av1_metadata=color_primaries=1:transfer_characteristics=1:matrix_coefficients=1:color_range=tv',
            '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-video_track_timescale','12288',tagged)
    newpic=(tagged,0,length)
    # Carry the partial final AAC packet across the MP4 remux at its exact sample duration.
    sample_end=(boundary+length)*film.SPF
    film.ff('-i',work/'EpisodeAudio.m4a','-map','0:a:0','-c:a','copy','-bsf:a',
            f"setts=duration='min(DURATION,{sample_end}-PTS)':time_base=1/48000",
            '-movie_timescale',48000,work/'FinalAudio.m4a')
    movie=film.mux(work,new_title,[newpic],root/'Source/FilmMix.wav',chapters)
    total=film.mux(work,episode_title,[(feature,0,boundary),newpic],work/'FinalAudio.m4a',original_chapters[:-1]+[(boundary+t,n) for t,n in chapters])
    for p in [movie,total]:
        subprocess.run(['ffmpeg','-nostdin','-hide_banner','-v','error','-xerror','-threads','12','-i',str(p),'-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
    for kind,count in [('video',boundary),('audio',(boundary*film.SPF-3072)//1024)]:
        old=film.payloads(feature,kind);final=film.payloads(total,kind)
        for a,b in itertools.islice(zip(old,final,strict=False),count):assert bytes(a)==bytes(b) and a.pts==b.pts,(kind,a.pts,b.pts)
    assert film.frames(total)==boundary+length
    out=render/'NightTransit';out.mkdir(exist_ok=True)
    film.assign(movie,out/new_title);film.assign(total,render/episode_title)
    print('VERIFIED',len(shots),length,boundary,film.frames(total),flush=True)

if __name__=='__main__':
    if 'audio' in sys.argv:start_assembly()
    else:conform()
