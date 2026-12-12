from pathlib import Path
import json,gzip,struct,wave,unreal as u
S=Path(__file__).resolve().parents[1]/'Source/Arrival'
B='/Game/AetherMecha/Cinematics/RefluxCity/AlOffice'
E=u.EditorAssetLibrary;tools=u.AssetToolsHelpers.get_asset_tools()
for n in ('RackFans_DoorEdit','RubyBeyondDoor_DoorEdit','CheckIn'):
    task=u.AssetImportTask();task.filename=str((S.parent if n=='CheckIn' else S)/(n+'.wav'));task.destination_path=B+'/Audio';task.destination_name='SW_'+n;task.replace_existing=task.automated=task.save=True
    tools.import_asset_tasks([task]);w=E.load_asset(task.destination_path+'/'+task.destination_name);
    with wave.open(task.filename,'rb') as source:
        assert abs(w.duration-source.getnframes()/source.getframerate())<1./source.getframerate()
    w.set_editor_property('loading_behavior',u.SoundWaveLoadingBehavior.FORCE_INLINE);w.set_sound_asset_compression_type(u.SoundAssetCompressionType.PCM);assert E.save_loaded_asset(w,False)
mesh=E.load_asset('/Game/AetherMecha/Characters/Jay/ReferenceEdition/SK_Jay_Reference')
path=B+'/Performance/A_Jay_ServiceCall';fac=u.AnimSequenceFactory();fac.target_skeleton=mesh.skeleton
take=E.load_asset(path) if E.does_asset_exist(path) else tools.create_asset('A_Jay_ServiceCall',B+'/Performance',u.AnimSequence,fac)
c=take.controller;c.open_bracket('Fit gait and replies to the service call',False)
with gzip.open(S/'Arrival.motion.gz','rb') as fd:
    h=json.loads(fd.read(struct.unpack('<I',fd.read(4))[0]));N=h['frames']
    c.remove_all_bone_tracks(False);c.set_frame_rate(u.FrameRate(120,1),False);c.set_number_of_frames(u.FrameNumber(120),False);c.set_frame_rate(u.FrameRate(24,1),False);c.set_number_of_frames(u.FrameNumber(N-1),False)
    for bone in h['bones']:
        vals=list(struct.iter_unpack('<7f',fd.read(28*N)));c.add_bone_curve(bone,False)
        assert c.set_bone_track_keys(bone,[u.Vector(*r[:3]) for r in vals],[u.Quat(*r[3:]) for r in vals],[u.Vector(1,1,1)]*len(vals),False)
for suffix,keys in h['curves'].items():
    name=next(n for n in mesh.get_all_morph_target_names() if n.endswith(suffix))
    ident=u.AnimationCurveIdentifier();ident.set_curve_identifier(name,u.RawCurveTrackTypes.RCT_FLOAT)
    if not u.AnimationLibrary.does_curve_exist(take,name,u.RawCurveTrackTypes.RCT_FLOAT):c.add_curve(ident,4,False)
    assert c.set_curve_keys(ident,[u.RichCurveKey(time=t,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for t,v in keys],False)
c.close_bracket(False);assert E.save_loaded_asset(take,False)
print('SERVICE_CALL_PERFORMANCE',N,len(h['bones']),len(h['curves']))
