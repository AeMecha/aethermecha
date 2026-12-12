"""Retain the original Level Sequence bindings and optical cues. Conform their clocks to the dialogue."""
import bisect, gzip, json, math, struct, sys
from pathlib import Path
import unreal as u
sys.path.insert(0,str(Path(__file__).resolve().parent))
from edit import root, start, new, old, remap
sys.path.insert(0,str(root.parent/'Authoring'))
from assets import B,E,load,save,tools
dest=B+'/RecordedExchange'
E.make_directory(dest)
seq=load(B+'/LS_Jay_NightTransit')
assert seq.get_playback_end()==720
mouth=json.loads((root/'Source/Visemes.json').read_text())
def create_take(who):
    source_name='A_'+who+'_TrainExchange'
    name=dest+'/'+source_name+'_Recorded'
    anim=load(name) if E.does_asset_exist(name) else E.duplicate_asset(B+'/'+source_name,name)
    c=anim.controller
    c.open_bracket('Original carriage performance with recorded dialogue', False)
    c.set_number_of_frames(u.FrameNumber(new[-1]),False)
    times=[remap(i,new,old) for i in range(new[-1]+1)]
    with gzip.open(root.parent/'Source'/(who+'_TrainExchange.motion.gz'),'rb') as fp:
        h=json.loads(fp.read(struct.unpack('<I',fp.read(4))[0]))
        for bone in h['bones']:
            keys=list(struct.iter_unpack('<7f',fp.read(28*h['frames'])))
            position=[];rotation=[]
            for t in times:
                k=int(t);a=keys[k];b=keys[min(len(keys)-1,k+1)];w=t-k
                position.append(u.Vector(*(a[i]+w*(b[i]-a[i]) for i in range(3))))
                sign=-1 if sum(x*y for x,y in zip(a[3:],b[3:]))<0 else 1
                q=[a[i]+w*(sign*b[i]-a[i]) for i in range(3,7)];norm=math.sqrt(sum(v*v for v in q))
                rotation.append(u.Quat(*(v/norm for v in q)))
            assert c.set_bone_track_keys(bone,position,rotation,[u.Vector(1,1,1)]*len(times),False)
    mesh=load('/Game/AetherMecha/Characters/Ryder/SK_Ryder' if who=='Ryder' else '/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/HandoffCast/SK_Jay_FlightBomber')
    for suffix,values in [('Fcl_MTH_'+v,[(f/24,row[j]) for f,row in enumerate(mouth[who])]) for j,v in enumerate('AIUEO')]+[('Fcl_EYE_Close',[(remap(t*24)/24,v) for t,v in h['curves']['Blink']]),('Fcl_BRW_Sorrow',[(remap(t*24)/24,v) for t,v in h['curves']['Sorrow']])]:
        name=next((str(n) for n in mesh.get_all_morph_target_names() if str(n).endswith(suffix)),None)
        if name is None:continue
        ident=u.AnimationCurveIdentifier();ident.set_curve_identifier(name,u.RawCurveTrackTypes.RCT_FLOAT)
        c.set_curve_keys(ident,[u.RichCurveKey(time=t,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for t,v in values],False)
    c.close_bracket(False);save(anim)
    return anim
takes={who:create_take(who) for who in mouth}
def import_wave(name):
    path=root/'Source'/(name+'.wav')
    task=u.AssetImportTask();task.filename=str(path);task.destination_path=dest;task.destination_name='SW_'+name;task.automated=task.save=task.replace_existing=True
    tools.import_asset_tasks([task]);asset=load(dest+'/SW_'+name)
    asset.set_sound_asset_compression_type(u.SoundAssetCompressionType.PCM)
    asset.set_editor_property('loading_behavior',u.SoundWaveLoadingBehavior.FORCE_INLINE);save(asset)
    return asset
def conform(track):
    for s in track.get_sections():
        lo=s.get_start_frame() if s.has_start_frame() else None
        hi=s.get_end_frame() if s.has_end_frame() else None
        if hi is not None:s.set_end_frame(round(remap(hi)))
        if lo is not None:s.set_start_frame(round(remap(lo)))
        if isinstance(track,u.MovieSceneSkeletalAnimationTrack):
            p=s.params
            for who,take in takes.items():
                if p.animation.get_name()=='A_'+who+'_TrainExchange':
                    p.animation=take;s.params=p
        for ch in s.get_all_channels():
            if not isinstance(ch,(u.MovieSceneScriptingFloatChannel,u.MovieSceneScriptingDoubleChannel)):continue
            unit=u.MovieSceneTimeUnit.TICK_RESOLUTION
            items=sorted([(k.get_time(time_unit=unit).frame_number.value,k) for k in ch.get_keys()],key=lambda item:item[0])
            if len(items)<1:continue
            # Insert knots in sparsely keyed channels (notably the carriage material clock).
            ticks=[t for t,k in items];vals=[k.get_value() for t,k in items];extra=[]
            for boundary in old[1:-1]:
                t=boundary*1000;j=bisect.bisect_left(ticks,t)
                if j==0 or j>=len(ticks) or ticks[j]==t:continue
                a=j-1;v=vals[a]+(vals[j]-vals[a])*(t-ticks[a])/(ticks[j]-ticks[a])
                extra.append((boundary,v))
            # Park keys first so compressing one take cannot overwrite a neighboring key.
            for t,k in reversed(items):k.set_time(u.FrameNumber(3000000+t),time_unit=unit)
            for t,k in items:k.set_time(u.FrameNumber(round(remap(t/1000)*1000)),time_unit=unit)
            for boundary,v in extra:ch.add_key(u.FrameNumber(round(remap(boundary))),v,interpolation=u.MovieSceneKeyInterpolation.LINEAR)
marks=[(m.frame_number.value,m.label) for m in seq.get_marked_frames()]
seq.delete_marked_frames();seq.set_playback_end(new[-1])
for f,label in marks:
    m=u.MovieSceneMarkedFrame();m.frame_number=u.FrameNumber(round(remap(f)));m.label=label;seq.add_marked_frame(m)
for tr in list(seq.get_tracks()):
    if isinstance(tr,u.MovieSceneAudioTrack):seq.remove_track(tr)
    else:conform(tr)
for b in seq.get_bindings():
    for tr in b.get_tracks():conform(tr)
for name,label,onset in [('RecordedBed','X-999 / under dialogue',0),('RecordedExchange','Jay and Ryder / KiKi exchange',start)]:
    wave=import_wave(name);tr=seq.add_track(u.MovieSceneAudioTrack);tr.set_display_name(label)
    s=tr.add_section();s.set_sound(wave);s.set_range(onset,min(new[-1],onset+math.ceil(wave.duration*24)))
    if onset:s.get_all_channels()[0].set_default(1.0)
cuts=seq.find_tracks_by_type(u.MovieSceneCameraCutTrack)[0].get_sections()
assert [(s.get_start_frame(),s.get_end_frame()) for s in cuts]==list(zip(new,new[1:]))
save(seq)
cfgpath=dest+'/MRQ_RecordedExchange'
cfg=load(cfgpath) if E.does_asset_exist(cfgpath) else E.duplicate_asset(B+'/MRQ_NightTransit_Master',cfgpath)
o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting);o.output_directory=u.DirectoryPath(str(root/'Frames'));o.use_custom_playback_range=True;o.custom_start_frame=116;o.custom_end_frame=new[-2];save(cfg)
print('ORIGINAL CUT VERIFIED',len(cuts),len(seq.get_bindings()),seq.get_playback_end(),marks)
