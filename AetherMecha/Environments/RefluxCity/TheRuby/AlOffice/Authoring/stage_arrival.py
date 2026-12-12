"""The service call, built in a copy of the dressed Al office and the connected Ruby floor."""
import json,math,sys
from pathlib import Path
import unreal as u
sys.path.insert(0,str(Path(__file__).resolve().parent))
from office_picture_edit import OUT_FRAME, IN_FRAME, edit_frame, retained_spans, sound_name
from service_club import stage_room,stage_dancing
S=Path(__file__).resolve().parents[1]/'Source/Arrival'
B='/Game/AetherMecha/Cinematics/RefluxCity/AlOffice'
M=B+'/L_TheRuby_ServiceCall';Q=B+'/Edit/LS_TheRuby_ServiceCall'
V=u.Vector;R=u.Rotator;E=u.EditorAssetLibrary;tools=u.AssetToolsHelpers.get_asset_tools()
ed=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem);UE=u.get_editor_subsystem(u.UnrealEditorSubsystem)
def load(p):
    a=E.load_asset(p);assert a,p;return a
if not E.does_asset_exist(M):
    assert ed.load_level(B+'/L_TheRuby_AlOffice')
    assert u.EditorLoadingAndSavingUtils.save_map(UE.get_editor_world(),M)
assert ed.load_level(M)
for a in A.get_all_level_actors():
    if str(a.get_folder_path()).startswith('Service Call/'):A.destroy_actor(a)
found={a.get_actor_label():a for a in A.get_all_level_actors()}
if E.does_asset_exist(Q):
    seq=load(Q)
    for tr in list(seq.get_tracks()):seq.remove_track(tr)
    for b in list(seq.get_bindings()):b.remove()
else:seq=tools.create_asset(Q.split('/')[-1],B+'/Edit',u.LevelSequence,u.LevelSequenceFactoryNew())
for a in found.values():
    if isinstance(a,u.LevelSequenceActor):
        p=a.playback_settings;p.auto_play=False;a.set_editor_property('playback_settings',p)
def spawn(cls,n,pos,folder):
    a=A.spawn_actor_from_class(cls,V(*pos),R());a.set_actor_label(n);a.set_folder_path('Service Call/'+folder);return a
def point(n,src,dst,power,color,radius,spread,shadows=False):
    a=spawn(u.SpotLight,n,src,'Lighting');a.set_actor_rotation(u.MathLibrary.find_look_at_rotation(V(*src),V(*dst)),False)
    c=a.light_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_editor_property('intensity_units',u.LightUnits.CANDELAS);c.set_intensity(power)
    c.set_light_color(u.LinearColor(*color,1));c.set_editor_property('attenuation_radius',radius);c.set_editor_property('inner_cone_angle',spread*.57);c.set_editor_property('outer_cone_angle',spread);c.set_editor_property('source_radius',9.);c.set_cast_shadows(shadows);return a
def place(a,xyz,yaw):
    a.set_actor_location_and_rotation(V(*xyz),R(yaw=yaw),False,True)
def sec(tr,lo,hi):
    s=tr.add_section();s.set_range(edit_frame(lo),edit_frame(hi));return s
binds={}
def bind(a):
    if a not in binds:binds[a]=seq.add_possessable(a)
    return binds[a]
def key(channel,frame,val):
    if frame<OUT_FRAME or frame>=IN_FRAME:
        channel.add_key(u.FrameNumber(edit_frame(frame)),val,interpolation=u.MovieSceneKeyInterpolation.LINEAR)
def position_track(a,start,end,samples):
    channels=sec(bind(a).add_track(u.MovieScene3DTransformTrack),start,end).get_all_channels()
    for c,val in zip(channels[6:],a.get_actor_scale3d().to_tuple()):c.set_default(val)
    for f,vals in samples:
        for c,val in zip(channels,vals):key(c,f,val)
def take(a,anim,lo,hi):
    tr=bind(a).add_track(u.MovieSceneSkeletalAnimationTrack)
    for first,last in retained_spans(lo,hi):
        s=sec(tr,first,last);p=s.params;p.animation=anim
        p.start_frame_offset=u.FrameNumber((first-lo)*2000)
        s.params=p
def mix(x,y,a):return x+(y-x)*a
route=json.loads((S/'route.json').read_text())['rows'];end=1248;on=312
al=found['Al | maintenance chief'];jay=found['Jay - projector technician'];pig=found['Al | spring pig and balanced marker']
jm=jay.skeletal_mesh_component;reference=load('/Game/AetherMecha/Characters/Jay/ReferenceEdition/SK_Jay_Reference')
if jm.skeletal_mesh_asset!=reference:jm.set_skeletal_mesh_asset(reference);jm.empty_override_materials()
jay.set_actor_scale3d(V(1,1,1));jm.set_mobility(u.ComponentMobility.MOVABLE)
jm.set_editor_property('visibility_based_anim_tick_option',u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
place(jay,(2785,610,4),-12)
# The existing station stays available from the playable handoff.
for a in found.values():
    if isinstance(a,u.PlayerStart):place(a,(2560,453,98),17.)
for n,src,dst,power,color,radius,spread in [
    ('Rack diagnostics | cool front bounce',(948,-161,174),(852,-231,150),47,(.50,.75,.87),240,56),
    ('Rack ventilation | blue edge',(829,-314,216),(870,-220,132),52,(.22,.50,.85),265,54),
    ('Bus B | side return',(1134,-290,177),(1097,-189,135),68,(.32,.74,.72),335,63),
    ('Service aisle | caged sodium',(1360,-98,242),(1301,-131,104),55,(1,.50,.29),366,43),
    ('Office threshold | warm return',(1545,237,170),(1589,209,145),.95,(.92,.62,.44),118,39),
    ('Office threshold | blue edge',(1650,143,192),(1593,203,139),3.8,(.32,.60,.92),210,52),
    ('Aisle exit | reflected blue',(1508,66,193),(1440,-43,142),47,(.39,.61,.73),280,61),
    ('Open hall | grazing the aisle',(1938,106,188),(1848,21,144),66,(.42,.30,.86),247,34),
    ('Sound lock | service strip',(2040,-145,228),(2003,8,146),90,(.55,.38,.65),312,60),
    ('Hall door | crimson spill',(2274,121,259),(2260,43,145),115,(.86,.14,.27),343,59),
    ('Dance floor | violet sidelight',(2530,31,248),(2505,198,140),137,(.44,.34,.85),415,61),
    ('Unit 04 | image return',(2846,629,194),(2784,589,151),22,(.38,.72,.96),178,59)]:
    point(n,src,dst,power,color,radius,spread)
if 'Server aisle' in found:found['Server aisle'].light_component.set_intensity(found['Server aisle'].light_component.intensity if E.does_asset_exist(Q) else 60.)
seq.set_clock_source(u.UpdateClockSource.AUDIO);seq.set_tick_resolution_directly(u.FrameRate(48000,1));seq.set_display_rate(u.FrameRate(48000,1))
waves={n:load(B+'/Audio/SW_'+sound_name(n)) for n in ['CheckIn','Al','Yeah','Check','RackFans','RubyBeyondDoor']}
alstart=edit_frame(on)*2000;aldur=round(waves['Al'].duration*48000)
audio=[]
for name,start,a,gain in [
    ('CheckIn',120000,jay,.98),('Al',alstart,found['Voice | Al at desk'],1.),('Yeah',alstart+288000,found['Voice | Jay in doorway'],.89),('Check',alstart+aldur,found['Voice | Jay in doorway'],.95),
    ('RackFans',0,None,1.),('RubyBeyondDoor',0,None,.9)]:
    tr=bind(a).add_track(u.MovieSceneAudioTrack) if a else seq.add_track(u.MovieSceneAudioTrack)
    tr.set_display_name(name);stop=start+round(waves[name].duration*48000);s=tr.add_section();s.set_sound(waves[name]);s.set_range(start,stop)
    if a:s.set_override_attenuation(True);s.set_attenuation_settings(load(B+'/Audio/ATT_OfficeVoices'))
    s.get_all_channels()[0].set_default(gain);audio.append([name,start,stop,gain])
seq.set_display_rate(u.FrameRate(24,1));seq.set_playback_start(-18);seq.set_playback_end(edit_frame(end));seq.set_work_range_start(-.75);seq.set_work_range_end(edit_frame(end)/24);seq.set_view_range_start(0);seq.set_view_range_end(edit_frame(end)/24)
stage_room((spawn,load,point,found))
# Flag off the lamp at the far edge of the workbench. The monitors supply a
# softer side key and catchlights for Jay when he reaches the door.
found['Amber | gooseneck desk practical'].light_component.set_editor_property('attenuation_radius',165.)
found['Club corridor | filtered spill'].light_component.set_intensity(4.)
eye_key=point('Office monitors | eyes in doorway',(1548,242,160),(1585,215,156),1.05,(.26,.65,.90),95,23,True)
eye_key.light_component.set_lighting_channels(False,False,True)
eye_key.light_component.set_editor_property('source_radius',2.5)
# Grazing light from a practical behind five swept cast-metal blades. Offset
# the hub from Jay's face so the blade tips travel across his cheek and eyes.
rotor_pos=(1247,-118,291)
rotor=spawn(u.StaticMeshActor,'Rack row | overhead extraction fan',rotor_pos,'Server aisle')
rotor.static_mesh_component.set_mobility(u.ComponentMobility.MOVABLE)
rotor.static_mesh_component.set_static_mesh(load('/Game/AetherMecha/Environments/RefluxCity/DreamsTunnel/Meshes/SM_DT_ServiceRotor'))
rotor.static_mesh_component.set_cast_shadow(True)
rotor.set_actor_enable_collision(False)
rotor.set_actor_scale3d(V(.76,.76,.76))
shaft=u.MathLibrary.find_look_at_rotation(V(1265,-41,345),V(1106,-229,150))
rotor.set_actor_rotation(R(pitch=shaft.pitch,yaw=shaft.yaw,roll=35.),False)
position_track(rotor,0,end,[(f,[*rotor_pos,35.+f*21./24,shaft.pitch,shaft.yaw]) for f in sorted({*range(0,end,24),OUT_FRAME-1,end-1})])
blade_light=point('Intake | moving blade shadow',(1265,-41,345),(1106,-229,145),800.,(.68,.82,1.),460.,28.,True)
blade_light.light_component.set_editor_property('source_radius',8.)
fill=point('Rack glass | soft face return',(1191,-171,156),(1118,-224,151),20.,(.48,.65,.83),155.,26.)
fill.light_component.set_lighting_channels(False,False,True)
cast=stage_dancing((found,spawn,load,bind,sec),route,end)
take(al,load(B+'/Performance/A_Al_Office'),on,on+480)
take(jay,load(B+'/Performance/A_Jay_ServiceCall'),0,end)
position_track(jay,0,end,[(f,[x,y,z,0.,0.,yaw]) for f,(x,y,z,yaw,*_) in enumerate(route[:-1])])
wobble=sec(bind(pig).add_track(u.MovieScene3DTransformTrack),on,on+470).get_all_channels()
for c,v in zip(wobble,[0.,0.,7.7,0.,0.,0.,1.,1.,1.]):c.set_default(v)
for f in range(on,on+470,2):
    d=max(0.,(f-on)/24-6.19);key(wobble[4],f,1.05*math.exp(-2.2*d)*math.sin(13*d))
# A relay falters twice, cuts out, then latches. The reflected light follows the image.
holo=found['Hologram - Unit 04']
failure=[(0,True),(1159,False),(1163,True),(1167,False),(1170,True),(1172,False),(1190,True)]
vis=sec(bind(holo).add_track(u.MovieSceneVisibilityTrack),0,end).get_all_channels()[0]
vis.set_default(True)
for f,v in failure:vis.add_key(u.FrameNumber(f),v)
def light_curve(actor,values):
    component=actor.light_component
    binding=bind(component);binding.set_parent(bind(actor))
    tr=binding.add_track(u.MovieSceneFloatTrack)
    tr.set_property_name_and_path('Intensity','Intensity')
    channel=sec(tr,0,end).get_all_channels()[0]
    # Carry the evaluated level across both sides of the editorial splice.
    for frame in (OUT_FRAME-1,IN_FRAME):
        for (a,va),(b,vb) in zip(values,values[1:]):
            if a<frame<b:
                key(channel,frame,mix(va,vb,(frame-a)/(b-a)))
                break
    for f,val in values:key(channel,f,val)
# Keep the ambient bounce low in the intake close-up. Restore it as he
# passes into the original lighting, then extinguish the off-camera fan key.
bus=next(a for a in A.get_all_level_actors() if a.get_actor_label()=='Bus B | side return')
# Feather the short blue highlight as Jay crosses the lamp's axis at the door.
aisle_bounce=next(a for a in A.get_all_level_actors() if a.get_actor_label()=='Aisle exit | reflected blue')
light_curve(aisle_bounce,[(0,47.),(143,47.),(240,19.),(248,12.),(256,7.),(264,13.),(279,30.),(295,47.),(1247,47.)])
rack=found['Server aisle'];level=rack.light_component.intensity
light_curve(rack,[(0,level),(143,level),(240,.71*level),(254,.56*level),(273,.75*level),(295,level),(1247,level)])
# Catch the browned edges of the tofu and its folded paper under the desk lamp.
tray_bounce=point('Breakfast | desk lamp return',(1542,242,118),(1559,262,82),
                 0.,(1.,.68,.40),79.,21.,True)
tray_bounce.light_component.set_editor_property('source_radius',4.)
light_curve(tray_bounce,[(0,0.),(391,0.),(392,7.),(454,7.),(455,0.),(end-1,0.)])
light_curve(fill,[(0,20.),(170,20.),(205,0.),(1247,0.)])
light_curve(bus,[(0,12.),(164,12.),(205,68.),(1247,68.)])
light_curve(blade_light,[(0,800.),(167,800.),(202,70.),(219,0.),(1247,0.)])
for name in ('Service lamp - warm softbox','Service lamp - screen return','Service lamp - violet rim',
             'Unit 04 - workbench bounce','Unit 04 - inspection lamp'):
    lamp=found[name];level=lamp.light_component.intensity
    light_curve(lamp,[(0,level),(1100,level),(1158,.16*level),(1172,.055*level),(1247,.055*level)])
jm.set_lighting_channels(True,False,True)
reaction=point('Unit 04 | blue across Jay',(2855,633,168),(2789,595,156.3),0,(.055,.36,1.),190,30)
reaction.light_component.set_lighting_channels(False,False,True)
reaction.light_component.set_editor_property('source_radius',3.5)
# The defective image blinks; its soft bounce tapers continuously across Jay.
from threshold_portrait import FACE, RETURN, configure_light
configure_light(reaction)
light_curve(reaction,FACE)
image_lamp=next(a for a in A.get_all_level_actors() if a.get_actor_label()=='Unit 04 | image return')
light_curve(image_lamp,RETURN)
cuts=seq.add_track(u.MovieSceneCameraCutTrack)
# Opening transform, glass, stop and exposure for each shot. The server-room angles stay locked.
shots=[
    ('Above the intake',0,45,29,5.6,-1.48,(1126,1,350),(1085,-261,104),-5),
    ('Beside rack three',45,84,36,3.5,-1.56,(1177,-296,125),(1112,-224,149),2),
    ('Under the fan',84,OUT_FRAME,50,3.5,-1.66,(1220,-158,151),(1108,-225,148),0),
    ('The warm doorway',240,312,31,3.5,-2.08,(1532,271,155),(1589,196,153),0),
    ('Breakfast across the desk',312,392,34,6.3,-1.88,(1754,365,151),(1556,271,127),0),
    ('Tofu on the workbench',392,455,36,1.5,-1.94,(1563,191,129),(1555,269,90),0),
    ('Jay hears the joke',455,510,42,4.5,-2.04,(1604,309,155),(1581,213,149),0),
    ('Al asks for the reboot',510,657,32,5.0,-1.89,(1602,194,161),(1538,323,122),0),
    ('Jay takes the call',657,780,40,4.5,-2.09,(1623,326,149),(1583,211,144),0),
    ('From the office into the hall',780,854,29,5.0,-1.45,(1876,-110,126),(1692,100,118),0),
    ('The open sound lock',854,960,28,5.0,-1.44,(1760,100,150),(2180,1,127),0),
    ('Unit 01 in blue',960,1005,34,4.0,-1.80,(2768,-777,287),(2994,-616,279),0),
    ('From the projector through the house',1005,1088,30.5,4.5,-1.65,(2933,-723,256),(3100,-639,241),-1),
    ('Through the dancers to Unit 04',1088,1124,32,4.0,-1.50,(2538,220,158),(2746,456,162),0),
    ('Jay catches the fault',1124,1175,49,3.2,-1.70,(3102,536,191),(2812,617,151),0),
    ('The blue comes back',1175,end,56,3.5,-1.72,(2906,561,161),(2788,595,154.7),0)]
# Each move is on a world-space rail. Optical zoom and focus have their own
# keys, so the focus does not drift to the dancers as Jay nears the workbench.
rails={
    'Unit 01 in blue':((2929,-724,258),(3091,-638,247),31.,278.,155.),
    'From the projector through the house':((3302,-780,636),(4060,94,106),21.5,185.,1280.),
    'Through the dancers to Unit 04':((2637,345,159),(2815,550,165),35.,280.,245.),
    'Jay catches the fault':((3061,564,187),(2798,611,154),63.,346.,277.),
    'The blue comes back':((2882,569,158),(2788,595,154.8),62.,125.,98.)
}
# World-space lens, focus and roll follow the same beat markers as the
# camera. Position and eyeline are separate so the frame can anticipate a turn.
camera_moves={
    'Unit 01 in blue':[
        (960,(2768,-777,287),(2994,-616,279),34,278,0),
        (973,(2785,-784,286),(2993,-616,280),34.7,270,-.3),
        (988,(2825,-777,284),(2994,-616,281),33.5,238,-.8),
        (998,(2883,-746,275),(3020,-617,279),32,182,-1.4),
        (1004,(2929,-724,258),(3091,-638,247),31,155,-1.)],
    'From the projector through the house':[
        (1005,(2933,-723,256),(3100,-639,241),30.5,185,-1.),
        (1014,(3001,-719,217),(3240,-647,179),28,262,-2.1),
        (1025,(3108,-683,148),(3380,-602,159),24.5,318,-2.4),
        (1035,(3200,-675,165),(3460,-548,170),25,357,-1.5),
        (1048,(3280,-669,265),(3660,-423,163),23,532,-.45),
        (1062,(3318,-706,441),(3960,-116,140),21,939,.4),
        (1077,(3306,-755,592),(4017,46,125),20.5,1150,.25),
        (1087,(3302,-780,636),(4060,94,106),21.5,1280,0)]
}
def sample_camera_move(name):
    import numpy as np
    from scipy.interpolate import PchipInterpolator
    knots=camera_moves[name]
    times=[r[0] for r in knots]
    values=[[*xyz,*aim,lens,focus,roll] for _,xyz,aim,lens,focus,roll in knots]
    curve=PchipInterpolator(times,np.asarray(values),axis=0)
    return [(f,curve(f)) for f in range(times[0],times[-1]+1)]
def camera_channel(camera,component,prop,path,lo,hi):
    binding=bind(component);binding.set_parent(bind(camera));track=binding.add_track(u.MovieSceneFloatTrack)
    track.set_property_name_and_path(prop,path)
    return sec(track,lo,hi).get_all_channels()[0]
for i,(n,lo,hi,lens,ap,exposure,xyz,target,roll) in enumerate(shots):
    pos=V(*xyz);aim=V(*target);r=u.MathLibrary.find_look_at_rotation(pos,aim);r.roll=roll
    cam=spawn(u.CineCameraActor,n,xyz,'Cameras');cam.set_actor_rotation(r,False)
    c=cam.get_cine_camera_component();film=c.filmback;film.sensor_width=36.;film.sensor_height=20.25;c.filmback=film
    c.current_focal_length=lens;c.current_aperture=ap
    if n in ('Breakfast across the desk','Al asks for the reboot'):
        # The wide angle looks through the off-camera partition. The close
        # reverse looks past Jay's near shoulder at Al and the desk.
        c.set_editor_property('override_custom_near_clipping_plane',True)
        c.set_editor_property('custom_near_clipping_plane',129. if lo==312 else 50.)
    fs=c.focus_settings;fs.focus_method=u.CameraFocusMethod.MANUAL
    fs.manual_focus_distance=rails[n][3] if n in rails else (aim-pos).length();c.focus_settings=fs
    post=c.post_process_settings
    for prop,val in [('auto_exposure_bias',exposure),('vignette_intensity',.24),('motion_blur_amount',.12)]:
        post.set_editor_property('override_'+prop,True);post.set_editor_property(prop,val)
    if 312<=lo<769:
        post.set_editor_property('override_color_gain',True);post.set_editor_property('color_gain',u.Vector4(.83,.83,.91,1.0))
    c.post_process_settings=post;c.post_process_blend_weight=1
    if n=='Tofu on the workbench':
        # Look over the front rim of the carton, then tilt toward Al. Measure
        # each subject along the optical axis for its end of the pull.
        forward=cam.get_actor_forward_vector()
        near=(V(1559,262,82)-pos).dot(forward)
        finish_rotation=u.MathLibrary.find_look_at_rotation(pos,V(1534,320,112))
        far=(V(1529.7,334.,118.2)-pos).dot(u.MathLibrary.get_forward_vector(finish_rotation))
        settings=c.focus_settings;settings.manual_focus_distance=near
        settings.smooth_focus_changes=False;c.focus_settings=settings
        focus=camera_channel(cam,c,'ManualFocusDistance','FocusSettings.ManualFocusDistance',lo,hi)
        # Al lands “tofu” at 14.07s. Pull in optical power so the change of
        # sharpness reads evenly and settles on his eyes before Jay answers.
        tilt_rows=[]
        for frame in range(lo,hi):
            tilt=max(0.,min(1.,(frame-416)/33.))
            tilt=tilt**3*(tilt*(6*tilt-15)+10)
            tilt_rows.append((frame,[*xyz,0.,mix(r.pitch,finish_rotation.pitch,tilt),mix(r.yaw,finish_rotation.yaw,tilt)]))
            t=max(0.,min(1.,(frame-423)/24.))
            eased=t*t*t*(t*(6*t-15)+10)
            key(focus,frame,1./((1.-eased)/near+eased/far))
        position_track(cam,lo,hi,tilt_rows)
    if n in rails:
        finish,look_end,end_lens,near,far=rails[n]
        zoom=camera_channel(cam,c,'CurrentFocalLength','CurrentFocalLength',lo,hi)
        focus=camera_channel(cam,c,'ManualFocusDistance','FocusSettings.ManualFocusDistance',lo,hi)
        rows=[]
        if n in camera_moves:
            sys.path.insert(0,'/mnt/MECHA/UnrealCache/AetherMecha/ProjectionPython')
            for f,pose in sample_camera_move(n):
                facing=u.MathLibrary.find_look_at_rotation(V(*pose[:3]),V(*pose[3:6]))
                rows.append((f,[*pose[:3],pose[8],facing.pitch,facing.yaw]))
                key(zoom,f,pose[6]);key(focus,f,pose[7])
        else:
            for f in sorted({hi-1,*range(lo,hi,2)}):
                t=(f-lo)/(hi-1-lo)
                eased=t*t*(3-2*t)
                # Keep some velocity across the cut into Jay's walk.
                travel=.65*t+.35*eased if n=='Through the dancers to Unit 04' else eased
                at=pos+(V(*finish)-pos)*travel;to=aim+(V(*look_end)-aim)*travel
                facing=u.MathLibrary.find_look_at_rotation(at,to)
                rows.append((f,[at.x,at.y,at.z,0.,facing.pitch,facing.yaw]))
                key(zoom,f,mix(lens,end_lens,eased));key(focus,f,mix(near,far,travel))
        position_track(cam,lo,hi,rows)
    sec(cuts,lo if i else -18,hi).set_camera_binding_id(seq.get_binding_id(bind(cam)))
    if i==0:UE.set_level_viewport_camera_info(pos,r)
fade=sec(seq.add_track(u.MovieSceneFadeTrack),-18,end).get_all_channels()[0]
# Fade down on the end of the line and straight back up on the doorway.
# The later dips cover his office turn and the first full-band kick at the club.
fade_keys=[(-18,1.),(0,1.),(10,0.),(117,0.),(122,.07),(128,.34),(133,.64),(138,.865),(142,.973),(143,.989),
           (240,1.),(241,.990),(244,.951),(248,.808),(253,.591),(260,.27),(266,.06),(271,0.),(756,0.),(760,.06),(766,.47),(770,.87),(773,1.),
           (780,1.),(784,.83),(791,.30),(797,0.),(953,0.),(955,.08),(957,.43),
           (960,1.),(961,.83),(963,.26),(965,0.),(1238,0.),(1247,1.)]
for f,v in fade_keys:key(fade,f,v)
player=spawn(u.LevelSequenceActor,'Service call | autoplay',(0,0,0),'Edit');player.set_sequence(seq)
p=player.playback_settings;p.auto_play=True;p.hide_player=True;p.hide_hud=True;p.disable_movement_input=True;p.disable_look_at_input=True;player.set_editor_property('playback_settings',p)
assert E.save_loaded_asset(seq,False);assert ed.save_current_level()
(S/'cues.json').write_text(json.dumps(dict(end_frame=edit_frame(end),tracks=audio,shots=[[n,edit_frame(lo),edit_frame(hi),*params] for n,lo,hi,*params in shots],rails=rails,dancers=cast),indent=2))
from threshold_portrait import apply as fit_threshold
fit_threshold(seq,{a.get_actor_label():a for a in A.get_all_level_actors()})
assert E.save_loaded_asset(seq,False);assert ed.save_current_level()
print('SERVICE_CALL_STAGED',len(shots),audio)

# Rebuilders retain the cast fitted for the feature, including their hair tracks.
if E.does_asset_exist('/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/HandoffCast/SK_Al_Handoff'):
    import sys
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'SensualPrime/Authoring'))
    from handoff_cast import update_scene
    update_scene('office')
