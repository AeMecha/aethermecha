"""Conform the bar insert while keeping the surrounding approved picture and mix bit-identical."""
from pathlib import Path
from array import array
import hashlib,json,subprocess,sys,wave,os
import av
import numpy as np
from PIL import Image
from bar_mix import FIRST,LENGTH,dress,mono,stem
from bar_timing import RYDER,KIKI,DUCK,GLIDE,POUR,ICE
here=Path(__file__).resolve().parents[1]
club=here.parent/'SensualPrime'
sys.path.insert(0,str(club/'Authoring'))
from conform_review import encode,ff,JPEG_TO_TV,OUT,FEATURE,JOIN
cut=FIRST+24*JOIN
w=Path(sys.argv[1]);target=OUT/FEATURE
picture_only='--picture-only' in sys.argv[2:]
def wav(path,data):
    with wave.open(str(path),'wb') as f:f.setparams((2,2,48000,0,'NONE','none'));f.writeframes(data.tobytes())
with wave.open(str(club/'Source/HouseMotion/HouseMix.wav'),'rb') as f:
    f.setpos(FIRST*2000);raw=array('h');raw.frombytes(f.readframes(LENGTH*2000))
mix=dress(raw);wav(w/'ordered.wav',mix)
rep=w/'bar-video.mp4'
encode(rep,'-framerate',24,'-start_number',FIRST,'-i',here/'RenderFrames/%06d.jpeg','-frames:v',LENGTH,'-vf',JPEG_TO_TV)
scene=w/'Ryder_Azure_Cloud.mp4'
start=cut*2000;end=(cut+LENGTH)*2000
if picture_only:
    ff('-i',rep,'-i',OUT/scene.name,'-map','0:v:0','-map','1:a:0','-c','copy','-map_metadata',1,'-movflags','+faststart',scene)
else:
    ff('-i',rep,'-i',w/'ordered.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','320k','-movflags','+faststart','-metadata','title=Ryder | Azure Cloud on the Rocks',scene)
    audio=bytearray(subprocess.check_output(['ffmpeg','-v','error','-i',str(target),'-map','0:a:0','-c:a','pcm_s16le','-f','s16le','-']))
    audio[4*start:4*end]=mix.tobytes();(w/'sound.raw').write_bytes(audio)
    ff('-f','s16le','-ar',48000,'-ac',2,'-i',w/'sound.raw','-c:a','aac','-b:a','320k',w/'sound.m4a')
def packets(c,st):return (p for p in c.demux(st) if p.pts is not None and p.size)
def splice(kind,src,patch,outfile):
    with av.open(str(src)) as a,av.open(str(patch)) as b,av.open(str(outfile),'w') as o:
        s=a.streams.video[0] if kind=='video' else a.streams.audio[0]
        repl=b.streams.video[0] if kind=='video' else b.streams.audio[0]
        out=o.add_stream_from_template(s,opaque=True);fresh=iter(packets(b,repl));count=changed=0
        current=None
        for p in packets(a,s):
            if kind=='video':
                fr=round(float(p.pts*s.time_base)*24)
                if fr==cut+LENGTH:assert p.is_keyframe
                use=cut<=fr<cut+LENGTH
                if use:current=next(fresh)
            else:
                sample=round(float(p.pts*s.time_base)*48000)
                use=start-2048<=sample<end+2048
                if use:
                    while current is None or current.pts<sample:current=next(fresh)
                    assert current.pts==sample
            if use:
                q=current;q.pts=p.pts;q.dts=p.dts;q.duration=p.duration;q.time_base=s.time_base;changed+=1
            else:q=p
            q.stream=out;o.mux(q);count+=1
        return count,changed
v,changed=splice('video',target,rep,w/'pic.mp4');assert changed==LENGTH and v==int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',str(target)])),(v,changed)
audio_source=target if picture_only else w/'mixed.m4a'
if not picture_only:splice('audio',target,w/'sound.m4a',audio_source)
new=w/FEATURE
# Preserve the source chapter clock when the chase has already been appended.
probe_scale=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_chapters','-of','json',str(target)]))['chapters'][0]['time_base'].split('/')[1]
ff('-i',w/'pic.mp4','-i',audio_source,'-i',target,'-map','0:v:0','-map','1:a:0','-map_metadata',2,'-map_chapters',2,'-c','copy','-movie_timescale',int(probe_scale),'-video_track_timescale',12288,'-movflags','+faststart',new)
def probe(file):return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_chapters','-show_streams','-of','json',str(file)]))
oldinfo,newinfo=probe(target),probe(new);assert newinfo['chapters']==oldinfo['chapters']
for k in (0,1):
    for prop in ('duration_ts','time_base','nb_frames','codec_name','start_pts'):
        assert oldinfo['streams'][k][prop]==newinfo['streams'][k][prop],(k,prop,oldinfo['streams'][k][prop],newinfo['streams'][k][prop])
def verify_stream(kind):
    with av.open(str(target)) as a,av.open(str(new)) as b:
        sa=getattr(a.streams,kind)[0];sb=getattr(b.streams,kind)[0];same=inside=0
        for p,q in zip(packets(a,sa),packets(b,sb),strict=True):
            assert (p.pts,p.dts,p.duration)==(q.pts,q.dts,q.duration)
            if kind=='video':inner=cut<=round(p.pts/512)<cut+LENGTH
            else:inner=not picture_only and start-2048<=p.pts<end+2048
            if not inner:assert bytes(p)==bytes(q);same+=1
            else:inside+=1
        return same,inside
stats={k:verify_stream(k) for k in ('video','audio')}
ff('-xerror','-threads','10','-i',new,'-map','0:v:0','-map','0:a:0','-f','null','-')
ff('-xerror','-i',scene,'-f','null','-')
# Compare the actual decoded feature to the approved 1080p shot frames and the PCM mix.
def audio_samples(file):
    samp=subprocess.check_output(['ffmpeg','-v','error','-i',str(file),'-map','0:a:0','-af',f'atrim=start_sample={start}:end_sample={end}','-f','s16le','-'])
    return np.frombuffer(samp,'<i2')
cor=float(np.corrcoef(audio_samples(new),np.asarray(mix))[0,1]);assert cor>.995,cor
# Isolate KiKi in the decoded release by subtracting the original, gain-matched music.
pair=audio_samples(new).reshape(-1,2).astype(float)
voice=np.asarray(mono('KiKi_Reply'),dtype=float)
ofs=KIKI*2000;knots=np.asarray(DUCK,dtype=float)
env=np.interp((ofs+np.arange(len(voice)))/2000,knots[:,0],knots[:,1])
isolated=pair[ofs:ofs+len(voice),0]-np.asarray(raw,dtype=float).reshape(-1,2)[ofs:ofs+len(voice),0]*env
for wave,cue,gain in [('Glass_on_rail',GLIDE,.85),('Cordial_over_ice',POUR,.83)]:
    clip=np.asarray(mono(wave),dtype=float);start_clip=cue*2000-ofs
    a=max(0,start_clip);b=min(len(voice),start_clip+len(clip))
    if a<b:isolated[a:b]-=gain*clip[a-start_clip:b-start_clip]
reply_correlation=float(np.corrcoef(isolated,voice)[0,1]);assert reply_correlation>.993,reply_correlation
# Check both channels of the printed room perspective before KiKi starts pouring.
speech=np.asarray(stem('Ryder_AtTheBar',2),dtype=float).reshape(-1,2)
offset=RYDER*2000;count=120*2000
bed=np.asarray(raw,dtype=float).reshape(-1,2)[offset:offset+count]
gain=np.interp((offset+np.arange(count))/2000,knots[:,0],knots[:,1])
direct=pair[offset:offset+count]-bed*gain[:,None]
ryder_match=[float(np.corrcoef(direct[:,i],speech[:count,i])[0,1]) for i in (0,1)]
assert min(ryder_match)>.99,ryder_match
checks={}
with av.open(str(new)) as mov:
    stream=mov.streams.video[0]
    mov.seek((cut-1)*512,stream=stream)
    for frame in mov.decode(stream):
        relative=round(frame.pts/512)-cut
        if relative>=LENGTH:break
        if relative not in (2,24,42,72,114,136,139,143,150,181,226,260,281,303,318):continue
        actual=frame.to_ndarray(format='rgb24').astype(np.int16);source=np.asarray(Image.open(here/'RenderFrames'/f'{FIRST+relative:06}.jpeg').convert('RGB')).astype(np.int16)
        checks[relative]=round(float(np.abs(actual-source).mean()),3)
assert len(checks)==15 and max(checks.values())<7,checks
report={'feature_frames':[cut,cut+LENGTH],'native_frames':[FIRST,FIRST+LENGTH],'frames':LENGTH,'dialogue_cue_frame':RYDER,'dialogue_duration':len(speech)/48000,'ryder_stereo_correlation':ryder_match,'pour_starts':POUR,'slide_starts':GLIDE,'catch_frame':ICE,'seated_patrons':['Harlan / smoking','Ivo / beer'],'kiki_reply_frame':KIKI,'kiki_reply_duration':len(voice)/48000,'kiki_reply_correlation':round(reply_correlation,7),'audio_correlation':round(cor,7),'unchanged_picture_packets':stats['video'][0],'unchanged_audio_packets':stats['audio'][0],'frame_rgb_errors':checks}
ledger=club/'Source/HouseMotion/handoff_validation.json';notes=json.loads(ledger.read_text());notes['ryder_bar']=report
notes['audio_stream_sha256']=subprocess.check_output(['ffmpeg','-v','error','-i',str(new),'-map','0:a:0','-c','copy','-f','hash','-hash','sha256','-'],text=True).strip()
with new.open('rb') as movie:
    notes['movie_sha256']=hashlib.file_digest(movie,'sha256').hexdigest()
# Stage on the destination filesystem and publish via atomic rename after all checks.
import shutil
for source,dest in [(scene,OUT/scene.name),(new,target)]:
    tmp=dest.with_name('.'+dest.name+'.ryder-staged');shutil.copy2(source,tmp);os.replace(tmp,dest)
ledger.write_text(json.dumps(notes,indent=2)+'\n');print('PUBLISHED',report,flush=True)
