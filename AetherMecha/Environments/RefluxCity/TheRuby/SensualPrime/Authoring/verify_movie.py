"""Validate both final muxes, their fire inserts, dialogue and the entire radio tail."""
from array import array
from pathlib import Path
import json
import math
import statistics
import subprocess

def output(cmd):
    return subprocess.check_output([str(x) for x in cmd])

def samples(path,offset,duration):
    buf = output(['ffmpeg','-nostdin','-v','error','-ss',f'{offset:.9f}','-i',path,'-t',duration,
                  '-map','0:a:0','-vn','-ar',12000,'-ac',1,'-f','f32le','-'])
    pcm = array('f')
    pcm.frombytes(buf)
    return pcm

def correlation(a,b):
    n = min(len(a),len(b))
    ab = sum(x*y for x,y in zip(a,b))
    return ab / math.sqrt(sum(x*x for x in a[:n])*sum(y*y for y in b[:n]))

def verify_release(path,lead,reference_mix=None,reference_audio=None):
    from conform_review import SOURCE,MIX,BREAKFAST,FRAMES,JPEG_TO_TV
    tl = json.loads((SOURCE/'timeline.json').read_text())
    cast = json.loads((MIX/'edit.json').read_text())
    streams = json.loads(output(['ffprobe','-v','error','-show_format','-show_streams','-show_chapters','-of','json',path]))
    v = next(s for s in streams['streams'] if s['codec_type']=='video')
    a = next(s for s in streams['streams'] if s['codec_type']=='audio')
    from spyder_intercut import HUNT_INSERT,HUNT_FRAMES
    def release_frame(f):return f+(HUNT_FRAMES if lead and f>=HUNT_INSERT else 0)
    frames = release_frame(cast['end'])+24*lead
    assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(1920,1080,'24/1',frames),(path,v)
    assert a['channels']==2 and int(a['sample_rate'])==48000 and abs(float(a['duration'])-frames/24)<.001,(path,a)
    assert abs(float(streams['format']['duration'])-frames/24)<.002
    shots = json.loads((SOURCE/'ApprovedFire/shots.json').read_text())
    for shot in shots:
        for fraction in (.18,.55,.84):
            f=shot['start']+round(fraction*(shot['end']-shot['start']))
            # Use the render's Rec.709 conversion on the JPEG before comparing
            # luma. Native JPEG luma gives a different weight to saturated fire.
            reduce='scale=120:68:flags=area,format=gray'
            raw=['-f','rawvideo','-']
            pixels=output(['ffmpeg','-v','error','-i',FRAMES.parent/f'{f:06d}.jpeg','-frames:v',1,'-vf',JPEG_TO_TV+','+reduce,*raw])
            decoded=output(['ffmpeg','-v','error','-ss',f'{lead+release_frame(f)/24:.9f}','-i',path,'-frames:v',1,'-vf',reduce,*raw])
            assert len(pixels)==len(decoded)==120*68
            error=statistics.mean(abs(x-y) for x,y in zip(pixels,decoded))
            assert error<2,(shot['shot'],f,error)
    voice = json.loads((SOURCE/'JayTrace/cue.json').read_text())['voice_start']/24
    check_ranges = [(MIX/'HouseMix.wav',1.35,lead+1.35,1.),(MIX/'HouseMix.wav',8.,lead+8.,2.),(MIX/'HouseMix.wav',voice+2,lead+release_frame((voice+2)*24)/24,2.),
                    (MIX/'RadioShutdown.wav',0,lead+release_frame(tl['outage'])/24,4.48)]
    if lead:
        check_ranges.append((BREAKFAST/'Service_Call_Breakfast_48k.wav',19.,19.,2.))
    scores = [correlation(samples(ref,t,d),samples(path,offset,d)) for ref,t,offset,d in check_ranges]
    assert min(scores)>.97,(path,scores)
    tail = samples(path,frames/24-.17,.15)
    assert max(map(abs,tail))<.002
    power_cut = output(['ffmpeg','-nostdin','-v','error','-ss',lead+release_frame(tl['outage'])/24+.125,'-i',path,'-frames:v',1,
                   '-vf','scale=96:54,format=gray','-f','rawvideo','-'])
    from conform_review import BLACKOUT,JOIN,RATE,OUT,FRAMES,JPEG_TO_TV
    start,dark,wake,stop=BLACKOUT
    local_start=start-JOIN*RATE
    size=48*27
    # Measure the encoded Y plane in TV range, the same domain as the picture dissolve.
    y_plane='format=yuv420p,extractplanes=y,scale=48:27:flags=neighbor:in_range=full:out_range=full'
    def luminance(file, first, count):
        buf=output(['ffmpeg','-v','error','-ss',f'{first/RATE:.9f}','-i',file,'-an','-frames:v',count,
                    '-vf',y_plane,'-f','rawvideo','-'])
        assert len(buf)==size*count
        return [statistics.mean(buf[i:i+size]) for i in range(0,len(buf),size)]
    count=stop-start+2
    current=luminance(path,lead*RATE+local_start,count)
    floor=next(b for b,e,n in json.loads((SOURCE/'camera_edit.json').read_text()) if n=='opening duet')
    spoken=floor-local_start
    raw=output(['ffmpeg','-v','error','-framerate',RATE,'-start_number',local_start,'-i',FRAMES,
                '-frames:v',count,'-vf',JPEG_TO_TV+','+y_plane,'-f','rawvideo','-'])
    assert len(raw)==size*count
    approved=[statistics.mean(raw[i:i+size]) for i in range(0,len(raw),size)]
    if lead:
        def envelope(f):
            t=max(0.,min(1.,(dark-f)/(dark-start)))+max(0.,min(1.,(f-wake)/(stop-wake)))
            return t*t*(3.-2.*t)
        expected=[16+envelope(start+i)*(approved[min(i,floor-local_start-1) if start+i<wake else i]-16) for i in range(count)]
        hold_peak=max(current[dark-start:wake-start+1])
        assert 14.5<=hold_peak<=17.5 and current[0]>22 and current[-1]>22
        rgb=output(['ffmpeg','-v','error','-ss',dark/RATE,'-i',path,'-frames:v',wake-dark+1,'-vf','scale=48:27,format=rgb24','-f','rawvideo','-'])
        assert len(rgb)==3*size*(wake-dark+1) and max(rgb)<4
    else:
        expected=approved
        hold_peak=None
    fade_error=max(abs(v-w) for v,w in zip(expected,current))
    assert fade_error<3.,(path,fade_error)
    # Both edits should now show normal exposure at the former location of the blackout.
    restored=luminance(path,lead*RATE+2628,85)
    assert min(restored)>20.,(path,min(restored))
    def mean_rgb(t):
        raw=output(['ffmpeg','-v','error','-ss',lead+release_frame(t*24)/24,'-i',path,'-frames:v',1,'-vf','scale=48:27','-pix_fmt','rgb24','-f','rawvideo','-'])
        return [statistics.mean(raw[i::3]) for i in range(3)]
    cold=mean_rgb(.12);warm=mean_rgb(2.65);jay=mean_rgb(228.0)
    assert cold[2]>cold[0]*1.1 and warm[0]>1.4*warm[2] and jay[0]>1.8*jay[1],(cold,warm,jay)
    assert len(power_cut)==5184 and statistics.mean(power_cut)<2 and max(power_cut)<12,(statistics.mean(power_cut),max(power_cut))
    subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(path),'-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
    from conform_review import OUT
    photography={}
    reduction=['-frames:v',1,'-vf','scale=96:54,format=gray','-f','rawvideo','-']
    for frame in (1821,2580,2635,2690,2735,2768,2828,3291,3325,3460,4763,4860,5202,5217,5280):
        reference=output(['ffmpeg','-v','error','-i',OUT/'HouseMixFrames'/f'{frame:06}.jpeg',*reduction[:3],JPEG_TO_TV+','+reduction[3],*reduction[4:]])
        actual=output(['ffmpeg','-v','error','-ss',f'{lead+release_frame(frame)/24:.9f}','-i',path,*reduction])
        error=statistics.mean(abs(x-y) for x,y in zip(reference,actual))
        assert len(reference)==len(actual)==5184 and error<6,(frame,error)
        photography[frame]=round(error,2)
    def audio_sha256(file):
        return output(['ffmpeg','-nostdin','-v','error','-i',file,'-map','0:a:0','-c','copy','-f','hash','-hash','sha256','-']).decode().strip()
    soundtrack_hash=audio_sha256(path)
    if reference_mix is not None:
        master_hash=audio_sha256(reference_mix)
        previous=json.loads(output(['ffprobe','-v','error','-show_chapters','-of','json',reference_mix]))
        assert [(x['start_time'],x['end_time'],x.get('tags')) for x in streams['chapters']]==[(x['start_time'],x['end_time'],x.get('tags')) for x in previous['chapters'] if float(x['start_time'])<frames/24-.001]
    else:
        inputs=['-i',MIX/'HouseMix.wav']
        if lead:
            inputs=['-i',BREAKFAST/'Service_Call_Breakfast_48k.wav',*inputs,'-filter_complex',
                    '[0:a][1:a]acrossfade=d=1:c1=qsin:c2=qsin,aformat=sample_fmts=s16[a]','-map','[a]']
        master_hash=output(['ffmpeg','-v','error',*inputs,'-c:a','aac','-b:a','320k','-f','hash','-hash','sha256','-']).decode().strip()
    spyder_verification={}
    if reference_audio is not None:
        master_hash=output(['ffmpeg','-v','error','-i',reference_audio,'-c:a','aac','-b:a','320k','-f','hash','-hash','sha256','-']).decode().strip()
        from spyder_intercut import WINDOWS
        from conform_review import OUT
        for start,stop,offset in [*WINDOWS,(HUNT_INSERT,HUNT_INSERT+HUNT_FRAMES,494)]:
            extra=offset==494
            for fraction in (.18,.64,.87):
                f=start+round((stop-start)*fraction);ref=OUT/'UnderworksFrames'/f'{offset+f-start:06d}.jpeg'
                vf='scale=120:68:flags=area,format=gray';raw=['-f','rawvideo','-']
                native=output(['ffmpeg','-v','error','-i',ref,'-frames:v',1,'-vf',JPEG_TO_TV+','+vf,*raw])
                actual=output(['ffmpeg','-v','error','-ss',f'{lead+(f if extra else release_frame(f))/24:.9f}','-i',path,'-frames:v',1,'-vf',vf,*raw])
                assert len(native)==len(actual)==8160 and statistics.mean(abs(a-b) for a,b in zip(native,actual))<3
        line=lead+(4278+36)/24
        correlation_score=correlation(samples(reference_audio,line,6.45),samples(path,line,6.45))
        assert correlation_score>.985
        spyder_verification={'film_cut_ranges_seconds':[[lead+b/24,lead+(e+(HUNT_FRAMES if e==HUNT_INSERT else 0))/24] for b,e,_ in WINDOWS],
                             'dialogue_start':line,'dialogue_mix_correlation':round(correlation_score,5),'native_frames_compared':9}
    assert soundtrack_hash==master_hash,(soundtrack_hash,master_hash)
    return {'spyder':spyder_verification,'speech_blackout_peak_mean_luma':hold_peak,'maximum_handoff_mean_luma_error':round(fade_error,3),'former_blackout_min_mean_luma':round(min(restored),3),'featured_frame_mean_luma_errors':photography,'audio_stream_sha256':soundtrack_hash,'movie':path.name,'frames':frames,'seconds':frames/24,'fire_shots_verified':len(shots),
            'reference_audio_correlations':[round(x,5) for x in scores],'shutdown_seconds':lead+release_frame(tl['outage'])/24,
            'silence_peak_at_end':max(map(abs,tail)),'chapters':len(streams['chapters']),'decoded_entire_movie':True}

if __name__=='__main__':
    import tempfile
    from conform_review import CLUB,FEATURE,OUT,JOIN,handoff_soundtrack
    with tempfile.TemporaryDirectory(dir=OUT,prefix='.verify-audio-') as scratch:
        reports=[]
        if (OUT/CLUB).is_file():
            reports.append(verify_release(OUT/CLUB,0))
        reports.append(verify_release(OUT/FEATURE,JOIN,reference_audio=handoff_soundtrack(Path(scratch))))
        print(json.dumps(reports,indent=2))
