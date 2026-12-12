"""Three art-direction tests on an independent copy of the smooth-hair film."""
from pathlib import Path
import math,unreal as u
B='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
F=B+'/LightStudy'
R=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/LightStudy')
R.mkdir(exist_ok=True)
E=u.EditorAssetLibrary
E.make_directory(F)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
worlds=u.get_editor_subsystem(u.UnrealEditorSubsystem)
actorsystem=u.get_editor_subsystem(u.EditorActorSubsystem)
v=u.Vector
def save(obj):assert E.save_loaded_asset(obj,False)
assert levels.load_level(B+'/L_OpeningDream')
world=worlds.get_editor_world();src=u.load_asset(B+'/Edit/LS_OpeningDream')
names={}
for binding in src.get_bindings():
    if binding.get_parent().is_valid():continue
    objects=src.locate_bound_objects(binding,world)
    if len(objects)==1 and isinstance(objects[0],u.Actor):
        names[binding.get_id().export_text()]=objects[0].get_actor_label()
map_path=F+'/L_OpeningDream_LightStudy'
if not E.does_asset_exist(map_path):assert u.EditorLoadingAndSavingUtils.save_map(world,map_path)
assert levels.load_level(map_path)
world=worlds.get_editor_world()
actors={a.get_actor_label():a for a in actorsystem.get_all_level_actors()}
seq_path=F+'/LS_OpeningDream_LightStudy'
seq=u.load_asset(seq_path) if E.does_asset_exist(seq_path) else E.duplicate_asset(B+'/Edit/LS_OpeningDream',seq_path)
cuts=[s for t in seq.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack) for s in t.get_sections()]
for b in list(seq.get_bindings()):
    if b.get_parent().is_valid() or seq.locate_bound_objects(b,world):continue
    n=names.get(b.get_id().export_text(),str(b.get_name()))
    actor=actors[n];new=seq.add_possessable(actor)
    match=[s for s in cuts if s.get_camera_binding_id().export_text()==seq.get_binding_id(b).export_text()]
    b.move_binding_contents(new)
    for section in match:section.set_camera_binding_id(seq.get_binding_id(new))
    b.remove()
assert all(seq.locate_bound_objects(b,world) for b in seq.get_bindings())
def by_actor(sequence,w):
    result={}
    for b in sequence.get_bindings():
        if b.get_parent().is_valid():continue
        obs=sequence.locate_bound_objects(b,w)
        if len(obs)==1 and isinstance(obs[0],u.Actor):result[obs[0].get_actor_label()]=b
    return result
bindings=by_actor(seq,world)
# Reference untouched key values, so the study can be revised and rendered again.
source_bindings={names.get(b.get_id().export_text(),str(b.get_display_name())):b for b in src.get_bindings() if not b.get_parent().is_valid()}
def track_channel(b,name):
    if name=='transform':
        return next(t for t in b.get_tracks() if isinstance(t,u.MovieScene3DTransformTrack)).get_sections()[0].get_all_channels()
    return next(t for child in b.get_child_possessables() for t in child.get_tracks() if isinstance(t,u.MovieSceneFloatTrack) and str(t.get_property_name())==name).get_sections()[0].get_all_channels()
def modify(n,field,axis,fn):
    sch=track_channel(source_bindings[n],field)[axis];dch=track_channel(bindings[n],field)[axis]
    orig=sch.get_keys()
    if not orig:dch.set_default(fn(0,sch.get_default()));return
    keys=dch.get_keys();assert len(keys)==len(orig),(n,field,axis)
    for k,original in zip(keys,orig):k.set_value(fn(original.get_time().frame_number.value,original.get_value()))
def scale_light(n,g):
    modify(n,'Intensity',0,lambda t,value:value*g)
def scalar(n,field,g):
    modify(n,field,0,lambda t,value:value*g)
def offset(n,axis,shift):
    modify(n,'transform',axis,lambda t,value:value+shift)
def rect(n,p,aim,cd,rgb,w,h,reach):
    a=actors.get(n)
    rot=u.MathLibrary.find_look_at_rotation(v(*p),v(*aim))
    if not a:
        a=actorsystem.spawn_actor_from_class(u.RectLight,v(*p),rot);a.set_actor_label(n);a.set_folder_path('Light study')
    a.set_actor_location_and_rotation(v(*p),rot,False,True)
    comp=a.light_component;comp.set_mobility(u.ComponentMobility.MOVABLE);comp.set_intensity(cd);comp.set_light_color(u.LinearColor(*rgb,1))
    comp.set_editor_property('source_width',w);comp.set_editor_property('source_height',h);comp.set_editor_property('attenuation_radius',reach)
    comp.set_cast_shadows(True);comp.set_volumetric_scattering_intensity(.045)
    return comp
# The far cheek catches the station source. Let the nearer cheek drop away.
for n,g in [('Moving cyan on his cheek',.155),('Kiln reflection on the fringe',.16),('Transit reflection in the eyes',.83)]:scale_light(n,g)
actors['Violet back edge'].light_component.set_intensity(1.45)
rect('Station window on Jay', (52,107,54),(-5,50,26),4.8,(.30,.60,1.),29,51,218)
rect('Furnace rim on Jay',(-52,19,80),(-5,50,36),1.85,(1.,.48,.24),9,35,164)
n='Transit slit reflected in Jay’s eyes'
p=v(-27,100,33);rot=u.MathLibrary.find_look_at_rotation(p,v(-6,52,27.5))
slit=actors.get(n) or actorsystem.spawn_actor_from_class(u.SpotLight,p,rot)
slit.set_actor_location_and_rotation(p,rot,False,True);slit.set_actor_label(n);slit.set_folder_path('Light study');sc=slit.light_component;sc.set_mobility(u.ComponentMobility.MOVABLE)
sc.set_intensity(2.9);sc.set_light_color(u.LinearColor(.67,.83,1.,1));sc.set_inner_cone_angle(3.5);sc.set_outer_cone_angle(8.5)
sc.set_attenuation_radius(108.);sc.set_source_radius(3.);sc.set_cast_shadows(False);sc.set_volumetric_scattering_intensity(0.)
offset('06 | Recognition',5,3.15);offset('06 | Recognition',4,-1.05)
scalar('06 | Recognition','CurrentFocalLength',.985)
# Look through the clear space between the work lamps. Place the near upright
# at the outer edge, then let the existing rack focus reveal the operator.
cam='03b | Canopy seal'
def pose(f):
    q=max(0,min(1,(f-789)/39));q=q*q*(3-2*q)
    p=v(-5480+42+17*q,9300-280+18*q,-2902+276+3*q)
    target=v(-5480+21,9300-48,-2902+268)
    rot=u.MathLibrary.find_look_at_rotation(p,target)
    return (*p.to_tuple(),0.,rot.pitch,rot.yaw)
for axis in (0,1,2,4,5):modify(cam,'transform',axis,lambda f,_,axis=axis:pose(f)[axis])
scalar(cam,'CurrentFocalLength',.965)
for n,gain in [('Lantern loader | CabLight',.285),('Lantern | amber instrument return',.22)]:scale_light(n,gain)
actors['Lantern | blue gallery reflection'].light_component.set_intensity(8.3)
rect('Canopy gallery · reflection on the visor',(-5429,9171,-2586),(-5479,9267,-2620),3.6,(.43,.62,.91),42.,4.5,216.)
# Leave a restrained air shaft at the edge of frame and keep the glass / HUD.
for n in ('Lantern loader | SpotPort','Lantern loader | SpotStarboard'):
    scale_light(n,.55);actors[n].light_component.set_volumetric_scattering_intensity(.06)
matlib=u.MaterialEditingLibrary
for n in ('Lantern loader | BeamPort','Lantern loader | BeamStarboard'):
    comp=actors[n].static_mesh_component
    original=comp.static_mesh.get_material(0);p=F+'/M_BoardingHeadlampAir'
    mat=u.load_asset(p) if E.does_asset_exist(p) else E.duplicate_asset(original.get_path_name().split('.')[0],p)
    pin=u.MaterialProperty.MP_EMISSIVE_COLOR;node=matlib.get_material_property_input_node(mat,pin)
    if not isinstance(node,u.MaterialExpressionMultiply):
        mult=matlib.create_material_expression(mat,u.MaterialExpressionMultiply,-100,150)
        gain=matlib.create_material_expression(mat,u.MaterialExpressionConstant,-300,240);gain.r=.013
        assert matlib.connect_material_expressions(gain,'',mult,'B')
        assert matlib.connect_material_expressions(node,'',mult,'A')
        assert matlib.connect_material_property(mult,'',pin);matlib.recompile_material(mat);save(mat)
    else:
        inputs=matlib.get_inputs_for_material_expression(mat,node)
        gain=next(x for x in inputs if isinstance(x,u.MaterialExpressionConstant))
        gain.r=.013;matlib.recompile_material(mat);save(mat)
    comp.set_material(0,mat)
# Widen the cave opening and lower the roofline behind the centered optical title.
cam='07 | The sleeping city'
offset(cam,0,-720);offset(cam,1,-1850);offset(cam,4,5.7);offset(cam,5,-1.25)
scalar(cam,'CurrentFocalLength',.94)
r=rect('Bellows upper gallery raking light',(-7550,8910,-1960),(-5350,10440,-1960),2700,(1.,.49,.24),115,555,5600)
r.set_editor_property('lighting_channels',u.LightingChannels(channel0=True,channel1=True,channel2=False))
r=rect('Blue return on the lift cloister',(8140,13400,-140),(6310,15700,-1130),10200,(.27,.51,.82),195,620,6400)
r.set_editor_property('lighting_channels',u.LightingChannels(channel0=True,channel1=True,channel2=False))
# Distant haze softens the maintenance galleries against the front of the gate.
fog=actors.get('Distant galleries · suspended moisture')
if not fog:
    fog=actorsystem.spawn_actor_from_class(u.LocalFogVolume,v(1500,14150,-2600));fog.set_actor_label('Distant galleries · suspended moisture');fog.set_folder_path('Light study')
fog.set_actor_scale3d(v(19,9,6));fc=fog.get_component_by_class(u.LocalFogVolumeComponent)
for prop,val in dict(radial_fog_extinction=.52,height_fog_extinction=.12,height_fog_falloff=13.,fog_phase_g=.28,fog_albedo=u.LinearColor(.23,.32,.44,1),fog_emissive=u.LinearColor(.003,.006,.012,1)).items():fc.set_editor_property(prop,val)
actors['Opening Dream | master sequence'].set_sequence(seq)
assert levels.save_current_level();save(seq)
for n,lo,hi in [('Cab',789,828),('Jay',1304,1390),('City',1536,1656)]:
    p=F+'/MRQ_'+n;cfg=u.load_asset(p) if E.does_asset_exist(p) else E.duplicate_asset(B+'/Grooms/SmoothBreeze/MRQ_Open',p)
    out=cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
    out.output_resolution=u.IntPoint(1920,804);out.output_directory=u.DirectoryPath(str(R/n));out.custom_start_frame=lo;out.custom_end_frame=hi;save(cfg)
print('LIGHT STUDY READY',len(bindings),len(cuts))
