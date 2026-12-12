"""Conform corrected club plates on the master clock and append the pump run after its last black frame."""
from pathlib import Path
import argparse,bisect,hashlib,json,os,shutil,subprocess,sys,wave
import av
from PIL import Image
import numpy as np
home=Path(__file__).resolve().parents[1];S=home/'Source'
sys.path.insert(0,str(home.parent/'SensualPrime/Authoring'))
from conform_review import FEATURE,OUT,encode,ff,JPEG_TO_TV
# Source frame ranges on the original concert clock. The feature adds a 47-second prologue
# and the extended tunnel encounter inserts 964 frames after concert frame 4613.
DANCE=[(1690,2112),(2548,2664),(2968,3133),(3291,4009),(4133,4278),(4614,5184),(6004,6390),(6487,6741),(6817,6842)]
BREAKFAST=1128;HUNT=964;BASE=9322
from pursuit_route import N as CHASE, distance
from relief_story_edit import LENGTH as LINE,STORY_SHOTS as LINE_SHOTS,EDIT,program
RUN=CHASE+LINE
MIX=S/'Relief/EscapeAndExchange.wav'
def packets(c,st):return (p for p in c.demux(st) if p.pts is not None and p.size)
def probe(f):return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-of','json',str(f)]))
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def frames_file(dst,frames,lo,hi):
 last=frames/f'{hi-1:06}.jpeg'
 if not dst.exists() or dst.stat().st_mtime_ns<last.stat().st_mtime_ns:
    assert all((frames/f'{i:06}.jpeg').is_file() for i in range(lo,hi)),(lo,hi)
    grade=JPEG_TO_TV
    if frames.name in ('PumpRunFrames','LockNineFrames'):
        # The edit begins on absolute black even if MRQ's first temporal sample
        # lands before the camera fade is initialized.
        grade+=",drawbox=x=0:y=0:w=iw:h=ih:color=black:t=fill:enable='eq(n,0)'"
    encode(dst,'-framerate',24,'-start_number',lo,'-i',frames/'%06d.jpeg','-frames:v',hi-lo,'-vf',grade)
 assert int(probe(dst)['streams'][0]['nb_frames'])==hi-lo
def scene(work,keep_pursuit=False):
 out=work/'Spyder_Pump_Run.mp4'
 pursuit=OUT/'Spyder_Pump_Run.mp4' if keep_pursuit else work/'runner-picture.mp4'
 if not keep_pursuit:frames_file(pursuit,OUT/'PumpRunFrames',0,CHASE)
 line=work/'lock-nine-picture.mp4'
 if (OUT/'LockNineFrames'/f'{LINE-1:06}.jpeg').exists():frames_file(line,OUT/'LockNineFrames',0,LINE)
 else:
    # The review film has its own shorter cut. Reuse the original full-length
    # exchange already embedded in the pursuit master when plates are offline.
    previous=OUT/'Spyder_Pump_Run.mp4'
    if previous.exists() and int(probe(previous)['streams'][0]['nb_frames'])==RUN:
        ff('-ss',f'{CHASE/24:.9f}','-i',previous,'-map','0:v:0','-an','-c:v','copy','-frames:v',LINE,line)
    else:
        line=OUT/'Lock_Nine.mp4'
    assert int(probe(line)['streams'][0]['nb_frames'])==LINE
 video=work/'escape-and-exchange.mp4'
 with av.open(str(pursuit)) as first,av.open(str(line)) as second,av.open(str(video),'w',options={'video_track_timescale':'12288'}) as dest:
    st=first.streams.video[0];tr=dest.add_stream_from_template(st,opaque=True);count=0
    for c,n in [(first,CHASE),(second,LINE)]:
        stream=c.streams.video[0];ps=packets(c,stream)
        for j in range(n):
            pkt=next(ps);assert j or pkt.is_keyframe
            pkt.time_base=st.time_base;pkt.pts=pkt.dts=count*512;pkt.duration=512;pkt.stream=tr;dest.mux(pkt);count+=1
 assert count==RUN
 ff('-i',video,'-i',MIX,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','320k','-movflags','+faststart','-metadata','title=Spyder | Pump Run and Lock Nine',out)
 return video,out
def bridges(work,base,keys,plates):
 windows=[]
 for lo,hi in DANCE:
    insert=HUNT if lo>=4614 else 0
    a,b=lo+BREAKFAST+insert,hi+BREAKFAST+insert
    dst=work/f'dance-{a}-{b}.mp4';frames_file(dst,plates,lo+insert,hi+insert);windows.append((a,b,dst))
    resume=keys[bisect.bisect_left(keys,b)]
    if resume>b:
        # A new independently decodable first frame bridges to the next original GOP.
        guard=work/f'guard-{b}-{resume}.mp4'
        if not guard.exists():encode(guard,'-ss',f'{b/24:.9f}','-i',base,'-map','0:v:0','-frames:v',resume-b)
        windows.append((b,resume,guard))
 return windows
def picture(work,source,windows,hold):
 with av.open(str(source)) as a,av.open(str(work/'picture.mp4'),'w') as out:
    stream=a.streams.video[0];target=out.add_stream_from_template(stream,opaque=True)
    by_start={lo:(hi,file) for lo,hi,file in [*windows,(BASE,BASE+RUN,hold)]}
    source_frames=iter(packets(a,stream));fresh=reader=None;count=0;end=-1
    for i in range(BASE+RUN):
        old=next(source_frames) if i<BASE else None
        if old is not None:assert round(old.pts*stream.time_base*24)==i,(i,old.pts)
        if i in by_start:
            if reader:reader.close()
            end,path=by_start[i];reader=av.open(str(path));fresh=iter(packets(reader,reader.streams.video[0]))
        pkt=next(fresh) if i<end else old
        if i in by_start or i==end:assert pkt.is_keyframe,i
        pkt.time_base=stream.time_base;pkt.dts=pkt.pts=i*512;pkt.duration=512;pkt.stream=target;out.mux(pkt);count+=1
    if reader:reader.close()
    assert count==BASE+RUN
def sound(work,base,keep_pursuit=False):
 full=work/'audio-full.m4a'
 ff('-i',base,'-i',MIX,'-filter_complex',f'[0:a]apad=whole_len={BASE*2000},atrim=end_sample={BASE*2000},asetpts=N/SR/TB[a];[a][1:a]concat=n=2:v=0:a=1[x]','-map','[x]','-c:a','aac','-b:a','320k','-movie_timescale',48000,full)
 # Preserve the original compressed dialogue and club mix through the blackout.
 cutoff=(((BASE+(CHASE-48 if keep_pursuit else 0))*2000-4096)//1024)*1024
 with av.open(str(base)) as a,av.open(str(full)) as b,av.open(str(work/'sound.m4a'),'w',options={'movie_timescale':'48000'}) as dest:
    left=a.streams.audio[0];right=b.streams.audio[0];tr=dest.add_stream_from_template(left,opaque=True)
    for c,st,orig in [(a,left,True),(b,right,False)]:
        for pkt in packets(c,st):
            if orig and pkt.pts>=cutoff:break
            if not orig and pkt.pts<cutoff:continue
            assert st.time_base==left.time_base;pkt.stream=tr;dest.mux(pkt)
 return cutoff
def publish(work,plates,base,render_runner=False,extend_runner=False):
 work.mkdir(exist_ok=True,parents=True);inf=probe(base);assert inf['streams'][0]['codec_name']=='av1'
 assert BASE<=int(inf['streams'][0]['nb_frames'])<=BASE+RUN
 with av.open(str(base)) as c:
    s=c.streams.video[0];keys=[round(p.pts*s.time_base*24) for p in packets(c,s) if p.is_keyframe]
 if plates is None and (render_runner or extend_runner):
    windows=[];runner,standalone=scene(work,keep_pursuit=extend_runner)
 elif plates is None:
    # A full concert rebuild already includes the tailored costumes and the bar.
    windows=[];standalone=OUT/'Spyder_Pump_Run.mp4';runner=standalone
    assert int(probe(runner)['streams'][0]['nb_frames'])==RUN
 else:
    windows=bridges(work,base,keys,plates);runner,standalone=scene(work)
 picture(work,base,windows,runner);cutoff=sound(work,base,extend_runner)
 old=[ch for ch in inf['chapters'] if float(ch['start_time'])<BASE/24-.001]
 text=';FFMETADATA1\n'+''.join(f"[CHAPTER]\nTIMEBASE={ch['time_base']}\nSTART={ch['start']}\nEND={ch['end']}\ntitle={ch['tags']['title']}\n" for ch in old)
 text+=f'[CHAPTER]\nTIMEBASE=1/24\nSTART={BASE}\nEND={BASE+CHASE}\ntitle=Spyder | Pump Run\n[CHAPTER]\nTIMEBASE=1/24\nSTART={BASE+CHASE}\nEND={BASE+RUN}\ntitle=Lock Nine | The Pump Exchange\n';meta=work/'chapters.ffmeta';meta.write_text(text)
 full=work/FEATURE
 ff('-i',work/'picture.mp4','-i',work/'sound.m4a','-i',base,'-f','ffmetadata','-i',meta,'-map','0:v:0','-map','1:a:0','-map_chapters',3,'-map_metadata',2,'-c','copy','-video_track_timescale',12288,'-movie_timescale',48000,'-movflags','+faststart',full)
 info=probe(full);v,a=info['streams'][:2];assert int(v['nb_frames'])==BASE+RUN and abs(float(a['duration'])-(BASE+RUN)/24)<.001
 assert len(info['chapters'])==len(old)+2
 for film in (full,standalone):ff('-xerror','-threads','12','-i',film,'-map','0:v:0','-map','0:a:0','-f','null','-')
 verified={}
 with av.open(str(base)) as a,av.open(str(full)) as b:
    tracks=[(0,lambda n:not any(lo<=n<hi for lo,hi,_ in windows)),(1,lambda n:n<cutoff)]
    for group,test in tracks:
        sa=a.streams[group];sb=b.streams[group];a.seek(0);b.seek(0);same=0
        for l,r in zip(packets(a,sa),packets(b,sb)):
            assert l.pts==r.pts
            if group==0 and l.pts>=BASE*512:break
            if test(round(l.pts/512) if group==0 else l.pts):assert bytes(l)==bytes(r);same+=1
        verified[('video','audio')[group]]=same
 def match(c,frame,img):
    st=c.streams.video[0];c.seek(frame*512,stream=st)
    fr=next(v for v in c.decode(st) if v.pts==frame*512);a=fr.to_ndarray(format='rgb24').astype('int16');b=np.array(Image.open(img).convert('RGB'),dtype='int16');return float(np.abs(a-b).mean())
 results={}
 with av.open(str(full)) as c:
    for f in ((1855,2590,3000,3360,3952,4190,4700,4900,5100,6100,6600,6825) if plates is not None else ()):
        native=f+(HUNT if f>=4614 else 0);results[str(native+BREAKFAST)]=round(match(c,native+BREAKFAST,plates/f'{native:06}.jpeg'),2)
    for f in ((24,147,219,281,350,430,499,542,646,725,774,830,915) if plates is not None or render_runner else ()):results[str(BASE+f)]=round(match(c,BASE+f,OUT/'PumpRunFrames'/f'{f:06}.jpeg'),2)
    for f in (38,107,178,259,336,405,430,469,498,529,548,621,685,735,792,862,875,891,918,981,1060):
        plate=OUT/'LockNineFrames'/f'{f:06}.jpeg'
        if plate.exists():results[str(BASE+CHASE+f)]=round(match(c,BASE+CHASE+f,plate),2)
 assert max(results.values(),default=0)<7.,results
 # Compare the printed escape soundtrack with the approved PCM, including the last fade.
 samples=subprocess.check_output(['ffmpeg','-v','error','-i',str(full),'-map','0:a:0','-af',f'atrim=start_sample={BASE*2000}:end_sample={(BASE+RUN)*2000}','-f','s16le','-'])
 with wave.open(str(MIX),'rb') as f:raw=f.readframes(f.getnframes())
 corr=np.corrcoef(np.frombuffer(raw,'<i2'),np.frombuffer(samples,'<i2'))[0,1];assert corr>.995,corr
 # The compact standalone has its own picture edit, sound mix and publisher.
 for source,dest in [(standalone,OUT/standalone.name),(full,OUT/FEATURE)]:
    if source==dest:continue
    tmp=dest.with_name('.'+dest.name+'.walker');shutil.copy2(source,tmp);os.replace(tmp,dest)
 ledger=home.parent/'SensualPrime/Source/HouseMotion/handoff_validation.json';record=json.loads(ledger.read_text());record['frames']=BASE+RUN;record['movie_sha256']=sha(full);record['audio_stream_sha256']=subprocess.check_output(['ffmpeg','-v','error','-i',str(full),'-map','0:a:0','-c','copy','-f','hash','-hash','sha256','-'],text=True).strip()
 ride=json.loads((S/'Ride.json').read_text())
 planted_drift=max(np.linalg.norm(np.subtract(a['feet'][side]['ankle'],b['feet'][side]['ankle'])) for a,b in zip(ride,ride[1:]) for side in ('Port','Starboard') if a['feet'][side]['swing']==b['feet'][side]['swing']==0)
 assert planted_drift<.001
 record['pump_run']={'course_meters':round((distance(CHASE/24)-distance(0))/100,3),'max_drift_during_plant_cm':float(planted_drift),'native_master_range':[8194,8194+CHASE],'frame_range':[BASE,BASE+CHASE],'feet_clearance_checked':True,'soundtrack':'Alien World FX, bass pickup into the 5.42-second reveal','horde_recording':'Horde_Approach.mp3','soundtrack_correlation':round(corr,6),'unchanged_packets':verified,'source_picture_mean_errors':results}
 contacts={k:sum(a['feet'][k]['swing']>0 and b['feet'][k]['swing']==0 for a,b in zip(ride,ride[1:RUN])) for k in ('Port','Starboard')}
 from pursuit_stage import PACK,SHOTS
 from pursuit_route import junctions
 record['pump_run'].update({'mech_foot_contacts':contacts,'aboms':len(PACK),'long_probe_carriers':[1,2,3,7],'pipe_contact_frame':547,'junctions':len(junctions),'camera_cuts':len(SHOTS)})
 record['dance_costume_repairs']={'club_native':DANCE,'removed_neckbands':['Flint','Calder','Kestrel','Vale'],'undershirt':'Bound to the actual front V on the wardrobe texture atlas.'}
 from relief_traffic import GROUND,WALL
 from relief_crowd_roles import cast_mesh
 from relief_cues import CASUALTIES, LAST_COVER
 from relief_sweep_contacts import contacts as beam_contacts
 from relief_blocking import path_table
 struck=beam_contacts(path_table())[0]
 warning=json.loads((S/'Relief/WarningPaths.json').read_text())
 record['lock_nine']={'range':[BASE+CHASE,BASE+RUN],'native_master_range':[8194+CHASE,8194+RUN],'residents':22,'rescue_troops':6,'gray_EX47E':2,'creatures':GROUND+WALL,'civilian_overruns':CASUALTIES,'overhead_scrape_s':.695,'shots':len(LINE_SHOTS),'charge_start_frame':328,'discharge_start_frame':445,'wall_crawlers':10,'plasma_hits':sorted(struck.values()),'plasma_hit_actors':struck,'civilian_elbow_contact':[137,141],'guiding_hand_retracted_frame':157,'departure_first_step_frame':159,'night_shift_costumes':len({cast_mesh(j) for j in range(22)}),'reactor_wall_crawlers':8,'fallen_thermal_poses':6,'reactor_floor_cut_frame':880,'shutter_seal_s':27.23,'interior_click_s':28.96,'watch_contact_frames':[277,571],'overrun_frames':[274,298],'return_to_line_frames':[517,562],'mech_swarm_floor_runners':len(warning['size']),'floor_min_clearance_cm':round(warning['min_clearance_cm'],2),'mech_braced_attackers':5,'burst_mains':4,'visor_lunge_frame':612,'cover_at_gate_frames':[LAST_COVER[0],LAST_COVER[-1]+1],'canopy_fracture_frames':[783,784,787,801],'canopy_puncture_frame':801,'pilot_contact_frame':809,'pilot_cry_s':809/24,'final_radio_call':False,'pilot_second_contact_frame':813,'cab_perspective_frames':[805,817],'glass_chip_frame':815,'shutter_ripple_arrival_frame':918,'refuge_light_failure_frame':920,'reactor_volume_frames':32,'shelter_return_frame':902,'score_start_s':0.0,'sound_stems':['exchange','pack','panic','fire','rotary','charge','discharge','radio','distress','score','overheat','reactor'],'score':'Subterranean Warfare','score_source_accent_s':200.94,'pilot_recording':'VOXScrm-A_man_shouting_in_pa-Elevenlabs.mp3','score_exit_s':1014/24,'quiet_room_tone_frame':1014,'service_exit_frames':[1080,EDIT[-1][2]],'offered_hand_frame':1245,'child_accepts_frame':1264,'ceiling_travel_frames':[1409,1463],'keeper_report_frames':[209,212,216,225,229,232],'waterline_frames':[377,427],'interrupted_charge_frames':[485,517],'window_hesitation_frame':1140,'continuous_cockpit_score':True,'sleeve_contact_frame':1016,'survivor_pickups':7,'keeper_supine_frame':588,'mech_shoulder_throws':[727,747],'pilot_cry_source_end_s':.975,'overheat_cue':700,'reactor_cue':868,'refuge_impact':902,'tin_release_frame':107,'tin_stop_frame':136,'shutter_hand_settles':687,'rotary_closeup_frames':[298,328],'visor_breath_frames':[236,246,262],'rail_ignition_frames':[447,475],'impact_refraction':[445,482],'detached_thermal_wakes':3,'distant_arcade_cry_s':4.14,'wet_reverse_frame':264}
 # Keep the original action marks in source-frame space for editing. Store the
 # conform alongside them so a program frame can always be traced to the take.
 record['lock_nine']['source_frame_map']=[dict(source=s,in_frame=a,out_frame=z,program_frame=p) for s,a,z,p in EDIT]
 record['lock_nine']['ceiling_in_program']=program(1409)
 ledger.write_text(json.dumps(record,indent=2)+'\n');print('PUBLISHED',info['chapters'][-1],verified,round(corr,6),flush=True)
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('work',type=Path);parser.add_argument('plates',type=Path,nargs='?',help='Rendered club-master frames. Omit after a full concert rebuild.');parser.add_argument('--base',type=Path,default=OUT/FEATURE);parser.add_argument('--runner-only',action='store_true');parser.add_argument('--extend-runner',action='store_true');args=parser.parse_args();publish(args.work,args.plates,args.base,args.runner_only,args.extend_runner)
