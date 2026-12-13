"""Publish the restored train and its continuous-story cut using the original windshield plates."""
import itertools, subprocess, sys
from pathlib import Path
import av
import cv2 as cv
import numpy as np
from edit import root, old, new, remap
city=root.parent.parent
sys.path.insert(0,str(city/'TheRuby/SpyderTunnel/Authoring'))
import border_publish as film
dest=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity')
source=dest/'Versions/Before Night Transit KiKi exchange'
work=Path('/tmp/night-original-dialogue')
local_name='Jay_Night_Transit.mp4'
episode_name='AetherMecha_Continuous_Story.mp4'
episode=source/episode_name
def original_chapters():
    marks=film.chapters(episode)
    boundary=marks[-1][0]
    assert marks[-1][1]=='Jay | Night Transit' and film.frames(episode)-boundary==744
    return marks,boundary
def film_audio():
    _,boundary=original_chapters()
    # Cut on the original AAC clock so all preceding episode audio packets are preserved.
    rate=film.RATE
    take=film.samples(root/'Source/EpisodeMix.wav')
    assert len(take)==(new[-1]+24)*film.SPF
    prefix=film.samples(episode)[:boundary*film.SPF]
    merged=work/'Episode.wav';film.wav(merged,np.vstack((prefix,take)))
    enc=work/'episode_encoded.m4a';film.ff('-i',merged,'-c:a','aac','-b:a','320k','-movie_timescale',rate,enc)
    intermediate=work/'episode_splice.m4a'
    with av.open(str(enc)) as template,av.open(str(intermediate),'w',options={'movie_timescale':'48000'}) as out:
        stream=out.add_stream_from_template(template.streams.audio[0],opaque=True)
        before=film.payloads(episode,'audio')
        for p in film.payloads(enc,'audio'):
            if p.pts<boundary*film.SPF-4096:
                original=next(before);assert original.pts==p.pts
                p=original
            p.stream=stream;out.mux(p)
    final=work/'episode_audio.m4a'
    film.ff('-i',intermediate,'-map','0:a:0','-c:a','copy','-bsf:a',f"setts=duration='min(DURATION,{len(prefix)+len(take)}-PTS)':time_base=1/48000",'-movie_timescale',48000,final)
def tag(movie):
    out=movie.with_suffix('.709.mp4')
    film.ff('-i',movie,'-map','0:v:0','-c:v','copy','-bsf:v','av1_metadata=color_primaries=1:transfer_characteristics=1:matrix_coefficients=1:color_range=tv','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-video_track_timescale',12288,out)
    return out
def original_end(movie,first,n,tagname):
    out=work/(tagname+'.mp4')
    from conform_review import encode
    encode(out,'-ss',f'{first/24:.9f}','-i',movie,'-map','0:v:0','-frames:v',n)
    assert film.frames(out)==n
    return tag(out),0,n
def create_ends():
    _,boundary=original_chapters()
    original_end(source/local_name,old[-2],43,'stand_end')
    original_end(episode,boundary+old[-2],67,'ep_end')
def illuminate(im,x,y,rx,ry,bgr,level):
    # Same screen reflections and aperture shaping used on the conformed episode negative.
    h,w=im.shape[:2];x0=max(0,int(w*(x-rx*2.4)));x1=min(w,int(w*(x+rx*2.4))+1)
    y0=max(0,int(h*(y-ry*2.4)));y1=min(h,int(h*(y+ry*2.4))+1)
    ygrid,xgrid=np.ogrid[y0:y1,x0:x1]
    mask=np.exp(-.5*(((xgrid/w-x)/rx)**2+((ygrid/h-y)/ry)**2))
    r=im[y0:y1,x0:x1]
    mask*=np.clip((np.max(r,axis=2).astype('float32')-5)/110,0,1)
    r[:]=np.uint8(np.clip(r+mask[:,:,None]*np.array(bgr)*level,0,255))
def episode_pictures(links=None,frames=None):
    if frames is None: frames=root/'Frames'
    if links is None: links=work/'episode_frames'
    links.mkdir(exist_ok=True)
    for i in range(new[2],new[-2]):
        f=remap(i,new,old)
        src=frames/f'{i:06}.jpeg';target=links/src.name
        if target.exists():continue
        if 326<=f<435 or 595<=f<631:
            im=cv.imread(str(src));assert im is not None
            if f<374:illuminate(im,.48,.48,.19,.32,(8,14,4),.8)
            elif f<435:
                t=(f-374)/61
                illuminate(im,.58-.33*t,.42,.24,.28,(-3,-6,-3),.8)
                illuminate(im,.345-.215*t,.386,.077,.112,(9,24,11),.9)
            else:illuminate(im,.423+.085*(f-595)/35,.463,.050,.014,(7,25,6),np.sin((f-595)/35*np.pi)**2*.7)
            assert cv.imwrite(str(target),im,[cv.IMWRITE_JPEG_QUALITY,98])
        elif 543<=f<545:
            # Original two-frame anticipation of the reverse. Take the equivalent
            # frames from the synchronized close-up rather than the old performance.
            target.symlink_to(frames/f'{new[10]:06}.jpeg')
        else:target.symlink_to(src)
    return links
def publish():
    marks,boundary=original_chapters()
    a,b=new[2],new[-2]
    assert [p.stem for p in sorted((root/'Frames').glob('*.jpeg'))]==[f'{i:06}' for i in range(a,b)]
    pictures=[]
    for label,folder in [('train',root/'Frames'),('episode',episode_pictures())]:
        movie,_,n=film.track(work,label+'_interior',folder,a,b)
        pictures.append((tag(movie),0,n))
    single=film.mux(work,local_name,[(source/local_name,0,a),pictures[0],(work/'stand_end.709.mp4',0,43)],root/'Source/TrainMix.wav',film.chapters(source/local_name))
    full=film.mux(work,episode_name,[(episode,0,boundary+a),pictures[1],(work/'ep_end.709.mp4',0,67)],work/'episode_audio.m4a',marks)
    for p,total in [(single,new[-1]),(full,boundary+new[-1]+24)]:
        assert film.frames(p)==total
        film.ff('-xerror','-threads',12,'-i',p,'-map','0:v:0','-map','0:a:0','-f','null','-')
    for typ,limit in [('video',boundary+a),('audio',(boundary*2000-4096)//1024)]:
        n=0
        for l,r in itertools.islice(zip(film.payloads(episode,typ),film.payloads(full,typ)),limit):
            assert l.pts==r.pts and bytes(l)==bytes(r), (typ,n)
            n+=1
        assert n==limit
    for final,offset,ref in [(single,0,'TrainMix'),(full,boundary,'EpisodeMix')]:
        target=film.samples(root/'Source'/(ref+'.wav'))
        x=film.samples(final)[offset*2000:offset*2000+len(target)]
        corr=np.corrcoef(target[::12].ravel(),x[::12].ravel())[0,1]
        assert corr>.99,corr
        print(final.name,film.frames(final),corr,flush=True)
    assert film.chapters(full)==marks
    film.assign(single, dest/'TheRuby/SensualPrime'/local_name);film.assign(full,dest/episode_name)
if __name__=='__main__':
    if sys.argv[1:] == ['preflight']:create_ends();film_audio()
    else:publish()
