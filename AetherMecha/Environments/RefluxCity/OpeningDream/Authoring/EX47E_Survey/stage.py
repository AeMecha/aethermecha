"""Integrate the survey package into a new map and deterministic Sequencer edit."""
import sys,math,unreal as u
from pathlib import Path
d=Path(__file__).resolve().parent;sys.path.insert(0,str(d))
from design import *
base='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/EX47E_'
old=base+'Industrial';folder=base+'Survey';movie='LS_OpeningDream_EX47E_Survey'
out=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/EX47E_Survey')
L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem);E=u.EditorAssetLibrary
editor=u.LevelSequenceEditorBlueprintLibrary;world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world
V=u.Vector;R=u.Rotator;F=u.FrameNumber
def save(x):assert E.save_loaded_asset(x,False)
def duplicate(source,target):return u.load_asset(target) if E.does_asset_exist(target) else E.duplicate_asset(source,target)
def mesh(n):return u.load_asset(folder+'/Modules/SM_EX47E_'+n)
def mat(n):return u.load_asset(folder+'/Materials/M_EX47E_'+n)
def cuts(s):return next(tr for tr in s.get_tracks() if isinstance(tr,u.MovieSceneCameraCutTrack)).get_sections()
assert L.load_level(old+'/L_OpeningDream_EX47E_Industrial')
original=u.load_asset(old+'/LS_OpeningDream_EX47E_Industrial')
original_ids={}
for b in original.get_bindings():
    if b.get_parent().is_valid():continue
    resolved=original.locate_bound_objects(b,world())
    if len(resolved)==1:original_ids[b.get_id().export_text()]=resolved[0].get_name()
level=folder+'/L_OpeningDream_EX47E_Survey'
if not E.does_asset_exist(level):assert u.EditorLoadingAndSavingUtils.save_map(world(),level)
assert L.load_level(level);w=world()
actors={a.get_actor_label():a for a in A.get_all_level_actors()};ids={a.get_name():a for a in actors.values()}
seq=duplicate(original.get_path_name(),folder+'/'+movie)
for b in list(seq.get_bindings()):
    if b.get_parent().is_valid() or seq.locate_bound_objects(b,w):continue
    target=seq.add_possessable(ids[original_ids[b.get_id().export_text()]])
    affected=[c for c in cuts(seq) if c.get_camera_binding_id().export_text()==seq.get_binding_id(b).export_text()]
    b.move_binding_contents(target)
    for c in affected:c.set_camera_binding_id(seq.get_binding_id(target))
    b.remove()
actors['Opening Dream | master sequence'].set_sequence(seq)
def bound(a):
    return next((b for b in seq.get_bindings() if a in seq.locate_bound_objects(b,w)),None) or seq.add_possessable(a)
def track(b,cls):
    t=next((t for t in b.get_tracks() if isinstance(t,cls)),None) or b.add_track(cls)
    for sc in list(t.get_sections()):t.remove_section(sc)
    sc=t.add_section();sc.set_range(0,1944);return t,sc
def transform(b,p,angles=(0,0,0)):
    t,sc=track(b,u.MovieScene3DTransformTrack);cs=sc.get_all_channels()
    for ch,v in zip(cs,(*p,*angles,1,1,1)):ch.set_default(float(v))
    return cs
def key(ch,f,v):ch.add_key(F(int(f)),float(v),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
def component_binding(a,c):
    b=bound(a)
    sub=next((x for x in b.get_child_possessables() if c in seq.locate_bound_objects(x,w)),None)
    if not sub:sub=seq.add_possessable(c);sub.set_parent(b)
    return sub
def child(label,cls,parent,cm,rot=None):
    full='EX-47E | '+label;a=actors.get(full)
    if not a:
        a=A.spawn_actor_from_class(cls,parent.get_actor_location());a.set_actor_label(full);a.set_folder_path('Lantern tenements / EX-47E / Survey')
    a.root_component.set_mobility(u.ComponentMobility.MOVABLE)
    snap=u.AttachmentRule.SNAP_TO_TARGET;a.attach_to_actor(parent,'',snap,snap,snap,False)
    a.root_component.set_relative_location(V(*cm),False,False);a.root_component.set_relative_rotation(rot or R(),False,False)
    actors[full]=a;return a
def hardware(label,name,parent,p,rot=None):
    a=child(label,u.StaticMeshActor,parent,[v*100. for v in p],rot);c=a.static_mesh_component;c.set_static_mesh(mesh(name));assert c.static_mesh
    c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);return a
cab=actors['Lantern loader | Carriage']
for name in ('Carriage','GauntletPort','GauntletStarboard'):
    c=actors['Lantern loader | '+name].static_mesh_component
    c.set_editor_property('override_materials',[]);c.set_static_mesh(mesh(name));assert c.static_mesh
canopy=actors['Lantern loader | Canopy'].static_mesh_component
for name in ('Windshield','GlassInner'):
    idx=canopy.get_material_index(name);assert idx>=0
    canopy.set_material(idx,mat(name))
for idx,side in enumerate(('Port','Starboard')):
    p=((2*idx-1)*OUTLET[0],*OUTLET[1:])
    duct=hardware(side+' extractor housing','ExhaustDuct',cab,p,R(roll=DUCT_TILT))
    fan=hardware(side+' impeller','ExhaustImpeller',duct,(0,0,-.047))
    ch=transform(bound(fan),(0,0,-4.7))
    for frame in range(648,987,2):key(ch[5],frame,360.*(phase(frame)+idx*.17))
    mist=hardware(side+' disturbed bay mist','ExhaustWake',duct,(0,0,.018)).static_mesh_component
    mist.set_material(0,mat('ExhaustMist'+side));mist.set_cast_shadow(False);mist.set_editor_property('translucency_sort_priority',-3)
emitter=hardware('starboard route projector','RouteProjector',cab,PROJECTOR)
map_actor=hardware('Kiln Gate relief map','KilnGateSurvey',emitter,(0,0,0))
marker_actor=hardware('survey position fix','SurveyFix',emitter,marker(820))
for a in (map_actor,marker_actor):
    a.static_mesh_component.set_cast_shadow(False);a.static_mesh_component.set_editor_property('translucency_sort_priority',-1)
dot=transform(bound(marker_actor),[100*v for v in marker(648)])
for frame in range(648,987,2):
    for c,v in zip(dot,marker(frame)):key(c,frame,v*100)
light=child('projector glove spill',u.PointLight,emitter,(0,-1,11));light.light_component.set_intensity(0)
lc=light.light_component;lc.set_light_color(u.LinearColor(1,.265,.065));lc.set_attenuation_radius(47.);lc.set_source_radius(4.);lc.set_cast_shadows(False);lc.set_volumetric_scattering_intensity(.08)
t,sc=track(component_binding(light,lc),u.MovieSceneFloatTrack);t.set_property_name_and_path('Intensity','Intensity');c=sc.get_all_channels()[0];c.set_default(0.)
for fr in (648,801,804,809,814,984):key(c,fr,1.45*power(fr))
mpc=u.load_asset(folder+'/Materials/MPC_EX47E_Survey')
mt=next((t for t in seq.get_tracks() if isinstance(t,u.MovieSceneMaterialParameterCollectionTrack) and t.get_editor_property('mpc')==mpc),None) or seq.add_track(u.MovieSceneMaterialParameterCollectionTrack)
mt.set_editor_property('mpc',mpc);mt.set_display_name('Route projection and extractor load')
for section in mt.get_sections():mt.remove_section(section)
sc=mt.add_section();sc.set_range(0,1944);ticks=seq.get_tick_resolution();per=ticks.numerator/ticks.denominator/24
def material_key(n,f,v):sc.add_scalar_parameter_key(n,F(round(f*per)),float(v),u.MovieSceneKeyInterpolation.LINEAR)
for f in [0,*range(SEAL,SEAL+14),1944]:material_key('SurveyPower',f,power(f))
for f in [0,*range(STEP,STEP+26),1944]:material_key('ExtractorLoad',f,load(f))
for f in (0,1944):material_key('SurveyTime',f,f/24)
# Begin the existing aft camera cut near the operating extractors, then ease to its original lantern sweep.
editor.open_level_sequence(seq);original_cam=actors['03d | The lantern sweep'];poses=[]
for f in range(888,970):
    editor.set_current_time(f)
    xf=cab.get_actor_transform();a=original_cam.get_actor_location();r=original_cam.get_actor_rotation()
    alpha=ease((f-903)/44.)
    loc=xf.transform_location(V(54.+.65*(f-891),238.,242.))
    gaze=xf.transform_location(V(0,77,139))
    near=u.MathLibrary.find_look_at_rotation(loc,gaze)
    angles=lambda v:(v.roll,v.pitch,v.yaw)
    abc=[x+((y-x+180.)%360.-180.)*alpha for x,y in zip(angles(near),angles(r))]
    mm=original_cam.get_cine_camera_component().current_focal_length
    poses.append((f,loc*(1-alpha)+a*alpha,abc,32.*(1-alpha)+mm*alpha,(gaze-loc).length()*(1-alpha)+original_cam.get_cine_camera_component().focus_settings.manual_focus_distance*alpha))
editor.close_level_sequence()
label='03d | Extractor and lantern sweep';cam=actors.get(label)
if not cam:
    cam=A.spawn_actor_from_class(u.CineCameraActor,poses[0][1]);cam.set_actor_label(label);cam.set_folder_path('Lantern tenements / Cameras')
cam.root_component.set_mobility(u.ComponentMobility.MOVABLE)
lens=cam.get_cine_camera_component();oldlens=original_cam.get_cine_camera_component()
lens.filmback=oldlens.filmback;lens.set_editor_property('constrain_aspect_ratio',False);lens.current_aperture=5.6
fs=lens.focus_settings;fs.manual_focus_distance=215.;lens.focus_settings=fs
cb=bound(cam);channels=transform(cb,(0,0,0))
sub=component_binding(cam,lens);props=[('CurrentFocalLength','CurrentFocalLength'),('ManualFocusDistance','FocusSettings.ManualFocusDistance')];lch=[]
for name,path in props:
    t=next((t for t in sub.get_tracks() if isinstance(t,u.MovieSceneFloatTrack) and str(t.get_property_name())==name),None) or sub.add_track(u.MovieSceneFloatTrack)
    t.set_property_name_and_path(name,path)
    for s in list(t.get_sections()):t.remove_section(s)
    section=t.add_section();section.set_range(888,970);lch.append(section.get_all_channels()[0])
for f,p,abc,mm,focus in poses:
    for c,v in zip(channels[:6],[*p.to_tuple(),*abc]):key(c,f,v)
    for c,v in zip(lch,[mm,focus]):key(c,f,v)
cut=next(s for s in cuts(seq) if s.get_start_frame()==891);cut.set_camera_binding_id(seq.get_binding_id(cb))
assert len(cuts(seq))==19 and all(seq.locate_bound_objects(b,w) for b in seq.get_bindings())
save(seq);assert L.save_current_level()
for name,lo,hi,res in [('Bay',696,966,(3840,1608)),('Seal',821,825,(1600,670)),('Front',853,857,(1600,670)),('Exhaust',895,899,(1600,670))]:
    cfg=duplicate(old+'/MRQ_Bay',folder+'/MRQ_'+name);o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
    o.custom_start_frame=lo;o.custom_end_frame=hi;o.output_resolution=u.IntPoint(*res);o.output_directory=u.DirectoryPath(str(out/name));save(cfg)
print('EX47 SUCCESS',level)
