"""Conform the standalone club film and its continuous edit with Breakfast."""
from pathlib import Path
import json
import os
import subprocess
import tempfile

SOURCE = Path(__file__).resolve().parents[1] / 'Source'
OUT = Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/TheRuby/SensualPrime')
BREAKFAST = OUT.parent / 'AlOffice'
FRAMES = OUT / 'HouseMixFrames/%06d.jpeg'
MIX = SOURCE / 'HouseMotion'
RATE = 24
JOIN = 47
MACRO = 72
# These are picture cues on the combined movie clock. Source footage uses the club clock.
BLACKOUT = (106*RATE, 109*RATE+12, 113*RATE, 117*RATE)
COLOR = ['-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']
JPEG_TO_TV = 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p'
FEATURE = 'The_Ruby_Breakfast_into_Sensual_Prime_Chuck_Handoff.mp4'
CLUB = 'The_Ruby_Sensual_Prime_Repair_Cut.mp4'

def ff(*args):
    subprocess.run(['ffmpeg','-hide_banner','-nostdin','-v','error','-y',*map(str,args)],check=True)

def encode(path, *args):
    settings = ['-an','-pix_fmt','yuv420p',*COLOR,'-g','144','-video_track_timescale','12288']
    try:
        ff(*args,*settings,'-c:v','av1_nvenc','-preset','p6','-rc','vbr','-cq','18','-b:v','0',path)
    except subprocess.CalledProcessError:
        ff(*args,*settings,'-c:v','libsvtav1','-preset','8','-crf','19',path)

def native(work,start,end):
    output = work / f'floor-{start}-{end}.mp4'
    if output.exists():return output,end-start
    encode(output,'-framerate',RATE,'-start_number',start,'-i',FRAMES,'-frames:v',end-start,'-vf',JPEG_TO_TV)
    return output,end-start

def tunnel(work,start,end):
    output=work/f'underworks-{start}-{end}.mp4'
    encode(output,'-framerate',RATE,'-start_number',start,'-i',OUT/'UnderworksFrames/%06d.jpeg','-frames:v',end-start,'-vf',JPEG_TO_TV)
    return output,end-start

def breakfast_lead(work):
    output = work / 'handover.mp4'
    office_frames=BREAKFAST/'BreakfastFrames/%06d.jpeg'
    if not all((office_frames.parent/f'{i:06d}.jpeg').is_file() for i in range((JOIN+1)*RATE)):
        render=SOURCE.parents[1]/'AlOffice/Authoring/render_arrival.sh'
        subprocess.run([render,'1080'],check=True,env={**os.environ,'RUBY_FRAMES_ONLY':'1'})
    filtergraph = (f'[0:v]{JPEG_TO_TV},setsar=1,settb=AVTB,setpts=PTS-STARTPTS[a];'
                   f'[1:v]trim=end_frame={MACRO},{JPEG_TO_TV},settb=AVTB,setpts=PTS-STARTPTS[b];'
                   f'[a][b]xfade=transition=fade:duration=1:offset={JOIN},format=yuv420p[v]')
    duration = JOIN*RATE+MACRO
    encode(output,'-filter_complex_threads','4','-framerate',RATE,'-i',office_frames,
           '-framerate',RATE,'-start_number','0','-i',FRAMES,'-filter_complex',filtergraph,'-map','[v]','-frames:v',duration)
    return output,duration

def speech_transition(work, floor):
    start, dark, wake, end=(f-JOIN*RATE for f in BLACKOUT)
    assert start<floor<dark<wake<end
    outgoing=dark-start
    hold=wake-start
    rise=end-wake
    # After his final syllable, retain the last close-up until it disappears. The
    # first visible image after the hold is the moving floor at its original song time.
    fall=f'clip(1-T/{outgoing/RATE:g},0,1)'
    lift=f'clip((T-{hold/RATE:g})/{rise/RATE:g},0,1)'
    opacity=f'({fall})*({fall})*(3-2*({fall}))+({lift})*({lift})*(3-2*({lift}))'
    graph=(f'[0:v]trim=end_frame={floor-start},{JPEG_TO_TV},setsar=1,setpts=PTS-STARTPTS,'
           f'tpad=stop_mode=clone:stop={wake-floor}[last];'
           f'[1:v]trim=end_frame={rise},{JPEG_TO_TV},setsar=1,setpts=PTS-STARTPTS[dancers];'
           f'[last][dancers]concat=n=2:v=1:a=0,fps={RATE}[picture];'
           f'color=black:size=1920x1080:rate={RATE},format=yuv420p[black];'
           f"[picture][black]blend=all_expr='B+(A-B)*({opacity})':shortest=1[v]")
    output=work/'speech-to-song.mp4'
    encode(output,'-framerate',RATE,'-start_number',start,'-i',FRAMES,
           '-framerate',RATE,'-start_number',wake,'-i',FRAMES,'-filter_complex_threads',4,
           '-filter_complex',graph,'-map','[v]','-frames:v',end-start)
    return output,end-start

def assemble(work,name,entries,audio,chapters,copy_mix=False):
    playlist = work / (name+'.ffconcat')
    playlist.write_text('ffconcat version 1.0\n'+''.join(f"file '{p}'\nduration {n/RATE:.9f}\n" for p,n in entries))
    if copy_mix:
        ff('-f','concat','-safe','0','-i',playlist,'-i',audio,'-map','0:v:0','-map','1:a:0',
           '-map_chapters','1','-map_metadata','1','-c','copy','-movflags','+faststart',
           '-video_track_timescale','12288',work/name)
        return
    end = sum(n for _,n in entries)
    meta = work / (name+'.ffmeta')
    bounds = [f for f,_ in chapters]+[end]
    meta.write_text(';FFMETADATA1\n'+''.join(
        f'[CHAPTER]\nTIMEBASE=1/24\nSTART={b}\nEND={e}\ntitle={title}\n'
        for ((b,title),e) in zip(chapters,bounds[1:])))
    ff('-f','concat','-safe','0','-i',playlist,'-i',audio,'-f','ffmetadata','-i',meta,
       '-map','0:v:0','-map','1:a:0','-map_chapters','2','-c:v','copy','-c:a','aac','-b:a','320k',
       '-movflags','+faststart','-video_track_timescale','12288','-metadata','title='+name[:-4].replace('_',' '),work/name)

def bar_soundtrack(work,source,join=0):
    from spyder_intercut import pcm,save_wav
    import sys
    sys.path.insert(0,str(SOURCE.parents[1]/'RyderBar/Authoring'))
    import bar_mix as bar
    out=work/('bar-mix-%d.wav'%join)
    save_wav(out,bar.apply_at(pcm(source),bar.FIRST+join*RATE))
    return out

def handoff_soundtrack(work):
    from spyder_intercut import mix_feature
    joined=work/'joined.wav'
    ff('-i',BREAKFAST/'Service_Call_Breakfast_48k.wav','-i',MIX/'HouseMix.wav','-filter_complex',
       '[0:a][1:a]acrossfade=d=1:c1=qsin:c2=qsin','-c:a','pcm_s16le',joined)
    return bar_soundtrack(work,mix_feature(work,joined,SOURCE.parents[1]/'SpyderTunnel/Source',JOIN),JOIN)

def underworks_only():
    from spyder_intercut import HUNT_SOURCE,HUNT_FRAMES,pcm,save_wav,hunt_pcm
    root=SOURCE.parents[1]/'SpyderTunnel'
    stems=root/'Source';length=HUNT_SOURCE+HUNT_FRAMES
    if not all((OUT/'UnderworksFrames'/f'{f:06}.jpeg').is_file() for f in range(length)):
        subprocess.run([root/'Authoring/render.sh'],check=True)
    with tempfile.TemporaryDirectory(dir=OUT,prefix='.underworks-conform-') as scratch:
        work=Path(scratch);scene=tunnel(work,0,length)
        air=pcm(stems/'Underworks_Ambience.wav')
        for start,clip in [(0,pcm(stems/'Sump_DialoguePerspective.wav')),(452,pcm(stems/'Sump_PipeTick.wav')),(463,pcm(stems/'Hunt_Dread.wav')[:31*4000])]:
            for i,v in enumerate(clip):air[start*4000+i]+=v
        audio=work/'underworks.wav';save_wav(audio,air+hunt_pcm(stems))
        name='Spyder_Underworks.mp4'
        assemble(work,name,[scene],audio,[(0,'Flooded underworks'),(452,'The east main'),(494,'The Crimstalker')])
        ff('-xerror','-i',work/name,'-map','0:v','-map','0:a','-f','null','-')
        os.replace(work/name,OUT/name)

def main(handoff_only=False):
    edit = json.loads((MIX/'edit.json').read_text())
    timeline = json.loads((SOURCE/'timeline.json').read_text())
    shots = json.loads((SOURCE/'camera_edit.json').read_text())
    fire = json.loads((SOURCE/'ApprovedFire/shots.json').read_text())
    end = edit['end']
    floor = next(b for b,_,shot in shots if shot=='opening duet')
    assert shots[0]==[0,MACRO,'house speaker'] and (OUT/'HouseMixFrames'/f'{end-1:06}.jpeg').is_file()
    from spyder_intercut import WINDOWS,HUNT_INSERT,HUNT_FRAMES,HUNT_SOURCE
    source_end=HUNT_SOURCE+HUNT_FRAMES
    frames=OUT/'UnderworksFrames'
    if not all((frames/f'{i:06}.jpeg').is_file() for i in range(source_end)):
        subprocess.run([SOURCE.parents[1]/'SpyderTunnel/Authoring/render.sh'],check=True)
    with tempfile.TemporaryDirectory(dir=OUT,prefix='.house-conform-') as scratch:
        work = Path(scratch)
        macro = native(work,0,MACRO)
        joined = breakfast_lead(work)
        fall,_,_,rise=(f-JOIN*RATE for f in BLACKOUT)
        talk=native(work,MACRO,fall)
        club_open=[] if handoff_only else [macro,talk,native(work,fall,floor),native(work,floor,rise)]
        feature_open=[joined,talk,speech_transition(work,floor)]
        assert handoff_only or sum(n for _,n in club_open)==rise
        assert sum(n for _,n in feature_open)==rise+JOIN*RATE
        from spyder_intercut import make_body
        feature_body=make_body(work,rise,end,fire,shots,native,tunnel)
        edited_audio=handoff_soundtrack(work)
        if handoff_only:
            feature=OUT/FEATURE;picture=FEATURE+'.ffconcat'
            items=[*feature_open,*feature_body]
            playlist=work/picture
            playlist.write_text('ffconcat version 1.0\n'+''.join(f"file '{p}'\nduration {n/RATE:.9f}\n" for p,n in items))
            reference_chapters=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_chapters','-of','json',str(feature)]))['chapters']
            last=sum(count for _,count in items)/RATE
            marks=work/'concert-chapters.ffmeta'
            marks.write_text(';FFMETADATA1\n'+''.join(f"[CHAPTER]\nTIMEBASE={c['time_base']}\nSTART={c['start']}\nEND={c['end']}\ntitle={c['tags']['title']}\n" for c in reference_chapters if float(c['start_time'])<last-.001))
            ff('-f','concat','-safe','0','-i',playlist,'-i',edited_audio,'-i',feature,'-f','ffmetadata','-i',marks,'-map','0:v:0','-map','1:a:0','-map_chapters','3','-map_metadata','2',
               '-c:v','copy','-c:a','aac','-b:a','320k','-movflags','+faststart','-video_track_timescale','12288',work/FEATURE)
            from verify_movie import verify_release
            report=verify_release(work/FEATURE,JOIN,reference_mix=feature,reference_audio=edited_audio)
            os.replace(work/FEATURE,feature)
            (MIX/'handoff_validation.json').write_text(json.dumps(report,indent=2)+'\n')
            print('PUBLISHED',feature,flush=True)
            return
        body=[];start=rise
        for row in fire:
            b,e,name=row['start'],row['end'],row['shot']
            body.extend([native(work,start,b),native(work,b,e)]);start=e
        body.append(native(work,start,end))
        chapters=[(0,'House speaker'),(timeline['speech'],'Chuck on the mic'),(timeline['song'],'Sensual Prime'),
                  (timeline['song']+round(72.89*RATE),'Kick break'),
                  (next(b for b,_,shot in shots if shot=='signal fault'),'Jay at Unit 04'),
                  (timeline['outage'],'Power loss')]
        assemble(work,CLUB,[*club_open,*body],bar_soundtrack(work,MIX/'HouseMix.wav'),chapters)
        assemble(work,FEATURE,[*feature_open,*feature_body],edited_audio,sorted([(0,'Service Call / Breakfast'),(JOIN*RATE+HUNT_INSERT,'The Crimstalker'),*[(JOIN*RATE+b+(HUNT_FRAMES if b>=HUNT_INSERT else 0),title) for b,title in chapters]]))
        from verify_movie import verify_release
        results = [verify_release(work/CLUB,0),verify_release(work/FEATURE,JOIN,reference_audio=edited_audio)]
        for name in (CLUB,FEATURE):
            os.replace(work/name,OUT/name)
        (MIX/'movie_validation.json').write_text(json.dumps(results,indent=2)+'\n')
        print('PUBLISHED',OUT/FEATURE,OUT/CLUB,flush=True)

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--handoff-only',action='store_true')
    parser.add_argument('--underworks-only',action='store_true')
    args=parser.parse_args()
    if args.underworks_only:underworks_only()
    else:
        main(args.handoff_only)
        tail=OUT/'Spyder_Pump_Run.mp4'
        if tail.is_file():
            # The review edit above verifies the original concert through the outage.
            # Append the approved escape after that exact frame on fresh rebuilds.
            tool=SOURCE.parents[1]/'SpyderEscape/Authoring/publish.py'
            import sys,importlib.util
            venv=Path('/home/jasonr/development/ComfyUI/.venv/bin/python')
            py=sys.executable if importlib.util.find_spec('av') else str(venv)
            with tempfile.TemporaryDirectory(dir=OUT,prefix='.pump-run-conform-') as finish:
                subprocess.run([py,str(tool),finish],check=True)
