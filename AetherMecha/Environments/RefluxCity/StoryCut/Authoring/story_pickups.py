"""Build camera pickups in separate sequences. Original levels and performances are read-only."""
import json
import math
from pathlib import Path
import unreal as u

CITY = "/Game/AetherMecha/Cinematics/RefluxCity"
DEST = CITY + "/StoryCut"
ROOT = Path(__file__).resolve().parents[1]
E = u.EditorAssetLibrary
T = u.AssetToolsHelpers.get_asset_tools()
L = u.get_editor_subsystem(u.LevelEditorSubsystem)
A = u.get_editor_subsystem(u.EditorActorSubsystem)
V = u.Vector

# Name, native in/out, camera start/end, point of interest start/end, focal length.
club = [
 ("mic_breath",60,72,(5422,171,347),(5423,171,348),(5581,116,351),(5581,116,351),53),
 ("chuck_phrase",715,1021,(5454,146,360),(5461,149,360),(5583,116,354),(5583,116,355),58),
 ("bar_eyeline",2112,2156,(3996,1096,159),(3990,1097,160),(3907,984,150),(3907,986,151),42),
 ("bar_rim",2428,2452,(3950,1061,153),(3946,1058,151),(3894,1031,137),(3894,1031,137),45),
 ("hover",2781,2837,(2766,663,160),(2770,660,155),(2795,631,131),(2795,631,131),38),
 ("wet_floor",3535,3631,(2695,339,66),(2712,348,51),(2884,522,10),(2892,530,8),32),
 ("pair_turn",4652,4810,(4933,-599,141),(4962,-569,139),(4811,-411,110),(4810,-409,109),32),
 ("hand_stops",5780,5846,(2767,653,162),(2769,652,160),(2796,628,131),(2796,628,131),39),
 ("among_dancers",6096,6292,(3463,604,151),(3217,565,146),(2789,609,151),(2787,609,153),33),
 ("last_reflection",6943,6977,(2760,403,56),(2768,410,49),(2884,519,11),(2892,528,9),35),
]
office = [("al_listens",561,573,(1571,185,136),(1572,185,136),(1555,269,122),(1555,269,122),36)]
chase = [("wall_lamp",185,264,(-267,1120,72),(-258,1123,70),(113,1119,124),(94,1060,139),24)]
sets = [
 ("Club","SensualPrime/L_TheRuby_SensualPrime","SensualPrime/Edit/LS_SensualPrime","SensualPrime/Edit/MRQ_SensualPrime1080",club),
 ("Office","AlOffice/L_TheRuby_ServiceCall","AlOffice/Edit/LS_TheRuby_ServiceCall","AlOffice/Edit/MRQ_ServiceCall1080",office),
 ("Pursuit","SpyderEscape/L_Ruby_PumpRun","SpyderEscape/Edit/LS_Spyder_PumpRun","SpyderEscape/Edit/MRQ_PumpRun1080",chase),
]

def clone(src, path):
    return E.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(src,path)

def add_camera(seq, cuts, row):
    name, first, end, p, q, a, b, lens = row
    cam=A.spawn_actor_from_class(u.CineCameraActor,V(*p))
    cam.set_actor_label(name)
    cc=cam.get_cine_camera_component()
    film=cc.filmback
    film.sensor_width=36
    film.sensor_height=20.25
    cc.filmback=film
    cc.current_focal_length=lens
    cc.current_aperture=6.3 if name in ("among_dancers","wet_floor","wall_lamp","pair_turn") else 5.0
    fs=cc.focus_settings
    fs.focus_method=u.CameraFocusMethod.MANUAL
    fs.manual_focus_distance=math.dist(p,a)
    cc.focus_settings=fs
    if name=="wall_lamp":
        pp=cc.post_process_settings
        for key,value in [("auto_exposure_min_brightness",2.15),("auto_exposure_max_brightness",2.15),("auto_exposure_bias",.15),("motion_blur_amount",.29),("bloom_intensity",.35)]:
            pp.set_editor_property("override_"+key,True)
            pp.set_editor_property(key,value)
        cc.post_process_settings=pp
    bind=seq.add_spawnable_from_instance(cam)
    bind.set_display_name(name)
    A.destroy_actor(cam)
    section=bind.add_track(u.MovieScene3DTransformTrack).add_section()
    section.set_range(first-12,end+1)
    channels=section.get_all_channels()
    for c in channels[6:]:
        c.set_default(1.)
    for f in sorted({first-12,first,end-1,*range(first,end,5)}):
        t=max(0,min(1,(f-first)/(end-first-1)))
        t=t*t*(3-2*t)
        eye=V(*[x+(y-x)*t for x,y in zip(p,q)])
        at=V(*[x+(y-x)*t for x,y in zip(a,b)])
        rot=u.MathLibrary.find_look_at_rotation(eye,at)
        for c,v in zip(channels,(eye.x,eye.y,eye.z,0.,rot.pitch,rot.yaw)):
            c.add_key(u.FrameNumber(f),float(v),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
    s=cuts.add_section()
    s.set_range(first-5,end)
    s.set_camera_binding_id(seq.get_binding_id(bind))

def set_reflections(seq):
    bind={str(b.get_display_name()):b for b in seq.get_bindings()}
    for unit in ("01","02","03","04"):
        source=bind["Hologram - Unit "+unit]
        reflection=bind["Wet floor | Unit "+unit]
        tr=reflection.find_tracks_by_type(u.MovieSceneVisibilityTrack)[0]
        ch=tr.get_sections()[0].get_all_channels()[0]
        for first,end in [(3535,3631),(6943,6977)]:
            for f,on in [(first-5,True),(end,False)]:
                ch.add_key(u.FrameNumber(f),on)
            if unit=="04":
                for f,on in ([(first+42,False),(first+46,True),(first+48,False),(first+52,True)] if first==3535 else [(end-11,False),(end-5,True)]):
                    ch.add_key(u.FrameNumber(f),on)
            dest=reflection.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0]
            for ss in source.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0].get_sections():
                lo=max(first-5,ss.get_start_frame());hi=min(end,ss.get_end_frame())
                if hi>lo:
                    section=dest.add_section()
                    section.set_range(ss.get_start_frame(),ss.get_end_frame())
                    section.params=ss.params
                    break

def build():
    E.make_directory(DEST)
    manifest={}
    for name,level,scene,preset,rows in sets:
        assert L.load_level(CITY+"/"+level)
        seq=clone(CITY+"/"+scene,DEST+"/LS_"+name+"Angles")
        for tr in seq.find_tracks_by_type(u.MovieSceneCameraCutTrack):
            seq.remove_track(tr)
        for b in list(seq.get_spawnables()):
            if str(b.get_display_name()) in {r[0] for r in rows}:
                b.remove()
        cuts=seq.add_track(u.MovieSceneCameraCutTrack)
        for row in rows:
            add_camera(seq,cuts,row)
        if name=="Club":
            set_reflections(seq)
        assert E.save_loaded_asset(seq,False)
        path=DEST+"/LS_"+name+"Pickups"
        master=E.load_asset(path) if E.does_asset_exist(path) else T.create_asset("LS_"+name+"Pickups",DEST,u.LevelSequence,u.LevelSequenceFactoryNew())
        for tr in master.get_tracks(): master.remove_track(tr)
        master.set_display_rate(u.FrameRate(24,1))
        tr=master.add_track(u.MovieSceneCinematicShotTrack)
        n=0
        for row in rows:
            tag,first,end=row[:3]
            s=tr.add_section();s.set_sequence(seq);s.set_range(n,n+end-first)
            params=s.parameters;params.start_frame_offset=u.FrameNumber(first*1000);s.parameters=params
            s.set_shot_display_name(tag)
            manifest[tag]=[name,n,n+end-first,first,end]
            n+=end-first
        master.set_playback_start(0);master.set_playback_end(n);master.set_work_range_end(n/24)
        assert E.save_loaded_asset(master,False)
        cfg=clone(CITY+"/"+preset,DEST+"/MRQ_"+name+"Pickups")
        o=cfg.find_or_add_setting_by_class(u.MoviePipelineOutputSetting)
        o.output_directory=u.DirectoryPath(str(ROOT/"Pickups"/name))
        o.output_resolution=u.IntPoint(1920,1080)
        o.file_name_format="{frame_number}";o.zero_pad_frame_numbers=6
        o.use_custom_playback_range=True;o.custom_start_frame=0;o.custom_end_frame=n;o.output_frame_step=1
        assert E.save_loaded_asset(cfg,False)
    (ROOT/"Authoring"/"pickup_frames.json").write_text(json.dumps(manifest,indent=2))
    print("STORY PICKUPS READY")
build()
