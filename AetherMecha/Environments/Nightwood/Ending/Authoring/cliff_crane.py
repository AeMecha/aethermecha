"""Crane from her sung phrase above the cliff into the existing profile on 4:19."""
from pathlib import Path
import json,math
import unreal as u
from build_assets import ROOT
from geography import shots
from optics import camera

def smoother(t):
    t=min(1.,max(0.,t))
    return t*t*t*(10.+t*(-15.+6.*t))

def install(seq):
    setup,first,end=253*24,254*24+20,259*24
    side=next(i for i,v in enumerate(shots) if v[1]=='cliffside')
    orig=(shots[side][0],shots[side+1][0])
    tracks=seq.find_tracks_by_type(u.MovieSceneCameraCutTrack)
    cuts=tracks[0]
    sections=cuts.get_sections()
    for s in sections:
        if s.get_start_frame()==first and s.get_end_frame()==end:return
    outgoing=next(s for s in sections if s.get_end_frame()==orig[0])
    profile=next(s for s in sections if s.get_start_frame()==orig[0])
    # Establish her at the ledge before cutting on her shoulder and wrist lift.
    side_id=profile.get_camera_binding_id()
    outgoing.set_end_frame(setup);profile.set_start_frame(end)
    lead=cuts.add_section();lead.set_range(setup,first);lead.set_camera_binding_id(side_id)
    side_binding=next(b for b in seq.get_bindings() if seq.get_binding_id(b).export_text()==side_id.export_text())
    for binding in [side_binding,*side_binding.get_child_possessables()]:
        for track in binding.get_tracks():
            for section in track.get_sections():
                if section.get_start_frame()==orig[0]:
                    section.set_start_frame(setup)
    poses=json.loads((ROOT/'Source/cliff_skyward_pose.json').read_text())
    actors=u.get_editor_subsystem(u.EditorActorSubsystem)
    cam=actors.spawn_actor_from_class(u.CineCameraActor,u.Vector());cam.set_actor_label('Above the shelf | skyward crane');cam.set_folder_path('Coverage');cam.tags=['TidalReach']
    cc=cam.get_cine_camera_component()
    film=cc.filmback;film.sensor_width=36.;film.sensor_height=15.1875;cc.filmback=film
    cc.set_editor_property('constrain_aspect_ratio',False);cc.current_focal_length=32.;cc.current_aperture=7.1
    settings=cc.focus_settings;settings.focus_method=u.CameraFocusMethod.MANUAL;cc.focus_settings=settings
    b=seq.add_possessable(cam);cut=cuts.add_section();cut.set_range(first,end);cut.set_camera_binding_id(seq.get_binding_id(b))
    s=b.add_track(u.MovieScene3DTransformTrack).add_section();s.set_range(first,end)
    ch=s.get_all_channels()
    for c in ch[6:9]:c.set_default(1.)
    cb=seq.add_possessable(cc);cb.set_parent(b)
    ft=cb.add_track(u.MovieSceneFloatTrack);ft.set_property_name_and_path('ManualFocusDistance','FocusSettings.ManualFocusDistance')
    fs=ft.add_section();fs.set_range(first,end);fc=fs.get_all_channels()[0]
    def key(c,f,v):c.add_key(u.FrameNumber(f),float(v),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
    for f in range(first,end):
        t=6.*(f-first)/(end-first);pose=poses[str(f)]
        eyes=u.Vector(*[(x+y)*.5 for x,y in zip(pose[1],pose[2])])
        sidepos,sidetarget,*_=camera('cliffside',max(orig[0],f),orig)
        sp,st=u.Vector(*sidepos),u.Vector(*sidetarget);arm=sp-st
        depart=smoother(t/5.15);arc=smoother((t-2.85)/3.15)
        # Framing starts at her eyes, opens to her upper body, then yields to the
        # original aim, height, distance and velocity at the profile handoff.
        target=eyes+u.Vector(0,0,-2.-17.*depart);target=target*(1-arc)+st*arc
        reveal=smoother(t/3.1)
        bearing=math.radians(-205.+45.*reveal)*(1-arc)+math.atan2(arm.y,arm.x)*arc
        tilt=math.radians(60.+13.*reveal-8.*depart)*(1-arc)+math.atan2(arm.z,math.hypot(arm.x,arm.y))*arc
        r=(99.-12.*reveal+131.*depart)*(1-arc)+arm.length()*arc
        loc=target+u.Vector(r*math.cos(tilt)*math.cos(bearing),r*math.cos(tilt)*math.sin(bearing),r*math.sin(tilt))
        rot=u.MathLibrary.find_look_at_rotation(loc,target)
        for c,v in zip(ch,(*loc.to_tuple(),0,rot.pitch,rot.yaw)):key(c,f,v)
        key(fc,f,r)
        if f==first:
            cam.set_actor_location_and_rotation(loc,rot,False,True)
            settings.manual_focus_distance=r;cc.focus_settings=settings
