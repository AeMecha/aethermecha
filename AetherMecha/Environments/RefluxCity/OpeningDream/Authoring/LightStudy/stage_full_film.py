"""Promote the photography study to a full-length timeline with linked station cues."""
from pathlib import Path
import unreal as u
B='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
study=B+'/LightStudy'
finish=B+'/CinematicLighting'
out=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/CinematicLighting')
out.mkdir(exist_ok=True)
E=u.EditorAssetLibrary;E.make_directory(finish)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
worlds=u.get_editor_subsystem(u.UnrealEditorSubsystem)
editor=u.get_editor_subsystem(u.EditorActorSubsystem)
assert levels.load_level(study+'/L_OpeningDream_LightStudy')
source=u.load_asset(study+'/LS_OpeningDream_LightStudy')
world=worlds.get_editor_world()
labels={}
for b in source.get_bindings():
    if b.get_parent().is_valid():continue
    objects=source.locate_bound_objects(b,world)
    if len(objects)==1 and isinstance(objects[0],u.Actor):labels[b.get_id().export_text()]=objects[0].get_actor_label()
map_path=finish+'/L_OpeningDream_CinematicLighting';path=finish+'/LS_OpeningDream_CinematicLighting'
if not E.does_asset_exist(map_path):assert u.EditorLoadingAndSavingUtils.save_map(world,map_path)
assert levels.load_level(map_path)
world=worlds.get_editor_world();actors={a.get_actor_label():a for a in editor.get_all_level_actors()}
seq=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(study+'/LS_OpeningDream_LightStudy',path)
cuts=[s for t in seq.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack) for s in t.get_sections()]
for b in list(seq.get_bindings()):
    if b.get_parent().is_valid() or seq.locate_bound_objects(b,world):continue
    label=labels.get(b.get_id().export_text(),str(b.get_display_name()))
    new=seq.add_possessable(actors[label])
    affected=[c for c in cuts if c.get_camera_binding_id().export_text()==seq.get_binding_id(b).export_text()]
    b.move_binding_contents(new)
    for c in affected:c.set_camera_binding_id(seq.get_binding_id(new))
    b.remove()
def save(x):assert E.save_loaded_asset(x,False),x.get_name()
def prop_channel(actor,name):
    comp=actor.light_component
    bindings=list(seq.get_bindings())
    ab=next((b for b in bindings if actor in seq.locate_bound_objects(b,world)),None) or seq.add_possessable(actor)
    cb=next((b for b in bindings if comp in seq.locate_bound_objects(b,world)),None) or seq.add_possessable(comp)
    cb.set_parent(ab)
    tr=next((t for t in cb.get_tracks() if isinstance(t,u.MovieSceneFloatTrack) and str(t.get_property_name())==name),None)
    if tr is None:
        tr=cb.add_track(u.MovieSceneFloatTrack);tr.set_property_name_and_path(name,name)
    sections=tr.get_sections();s=sections[0] if sections else tr.add_section()
    s.set_range(-2,1992)
    return s.get_all_channels()[0]
def keys(n,values,prop='Intensity'):
    ch=prop_channel(actors[n],prop)
    for k in ch.get_keys():ch.remove_key(k)
    for frame,value in values:ch.add_key(u.FrameNumber(frame),value,interpolation=u.MovieSceneKeyInterpolation.AUTO)
# The station lights come into the dream gradually. The knuckle insert still
# has a narrow moving source and the reaction retains the study's eyelight.
hand='Blue train window | across his hand';eye='Transit slit reflected in Jay’s eyes'
actors[hand].light_component.set_light_color(u.LinearColor(.015,.235,1.,1.))
actors[eye].light_component.set_light_color(u.LinearColor(.41,.69,1.,1.))
keys(hand,[(0,0),(177,0),(188,.28),(207,2.45),(225,3.05),(247,2.67),(264,2.08),(277,.40),(287,0),(1991,0)])
keys(eye,[(0,0),(178,.05),(244,.08),(278,.24),(295,.63),(321,1.4),(367,1.7),(433,1.12),(504,.75),(1260,.75),(1284,1.07),(1305,2.32),(1333,2.95),(1366,2.86),(1405,1.98),(1439,1.78),(1776,1.6),(1847,1.2),(1991,1.2)])
keys('Station window on Jay',[(0,.04),(46,.28),(115,1.40),(176,2.00),(252,2.15),(297,3.15),(381,4.55),(504,4.4),(1284,4.5),(1334,4.8),(1391,4.8),(1439,4.4),(1847,3.5),(1991,3.5)])
# Flag broad fill during the hand insert so the moving reflection stays blue.
window=actors['Station window on Jay'].light_component
cb=next(b for b in seq.get_bindings() if window in seq.locate_bound_objects(b,world))
tr=next(t for t in cb.get_tracks() if isinstance(t,u.MovieSceneFloatTrack) and str(t.get_property_name())=='Intensity')
for old in list(tr.get_sections()):
    if old.get_start_frame()==174:tr.remove_section(old)
flag=tr.add_section();flag.set_blend_type(u.MovieSceneBlendType.ADDITIVE);flag.set_range(174,294)
for frame,value in [(174,0.),(188,-1.55),(247,-1.65),(274,-1.56),(293,0.)]:
    flag.get_all_channels()[0].add_key(u.FrameNumber(frame),value,interpolation=u.MovieSceneKeyInterpolation.AUTO)
keys('Furnace rim on Jay',[(0,.02),(60,.14),(176,.64),(294,1.0),(405,1.55),(1284,1.85),(1776,1.55),(1991,1.5)])
keys('Kiln Gate neon on canopy',[(0,150),(1279,150),(1399,150),(1440,178),(1462,215),(1498,205),(1530,165),(1568,150),(1991,150)])
# Keep the headlamps full strength in the wide and footfall shots. The reduced
# camera-facing scatter belongs to the canopy angle, as in the approved study.
def smooth(t):
    t=max(0.,min(1.,t));return t*t*(3.-2.*t)
def in_cab(f):return smooth((f-785.)/4.)*(1.-smooth((f-828.)/16.))
def study_channel(n):
    ab=next(b for b in source.get_bindings() if labels.get(b.get_id().export_text(),str(b.get_display_name()))==n)
    return next(t for b in ab.get_child_possessables() for t in b.get_tracks() if isinstance(t,u.MovieSceneFloatTrack) and str(t.get_property_name())=='Intensity').get_sections()[0].get_all_channels()[0]
for n in ('Lantern loader | SpotPort','Lantern loader | SpotStarboard'):
    sch=study_channel(n)
    # Evaluate the original keyed light sweep at display rate to preserve its timing.
    # It is already scaled to 55% in the study.
    src_values={k.get_time().frame_number.value:k.get_value() for k in sch.get_keys()}
    anchors=sorted(src_values)
    from bisect import bisect_right
    def level(f):
        i=max(0,bisect_right(anchors,f)-1);lo=anchors[i];hi=anchors[min(i+1,len(anchors)-1)]
        return src_values[lo] if hi==lo else src_values[lo]+(src_values[hi]-src_values[lo])*min(1,max(0,(f-lo)/(hi-lo)))
    ch=prop_channel(actors[n],'Intensity')
    for k in ch.get_keys():ch.remove_key(k)
    for frame in sorted(set(anchors)|set(range(784,846))):
        value=level(frame)*(1.+(1./.55-1.)*(1.-in_cab(frame)))
        ch.add_key(u.FrameNumber(frame),value,interpolation=u.MovieSceneKeyInterpolation.LINEAR)
    keys(n,[(0,1.8),(785,1.8),(789,.06),(828,.06),(844,1.8),(1991,1.8)],'VolumetricScatteringIntensity')
matlib=u.MaterialEditingLibrary
matpath=finish+'/M_HeadlampAir'
m=u.load_asset(matpath) if E.does_asset_exist(matpath) else E.duplicate_asset(study+'/M_BoardingHeadlampAir',matpath)
mult=matlib.get_material_property_input_node(m,u.MaterialProperty.MP_EMISSIVE_COLOR)
ins=matlib.get_inputs_for_material_expression(m,mult)
if any(isinstance(x,u.MaterialExpressionConstant) for x in ins):
    raw=next(x for x in ins if isinstance(x,u.MaterialExpressionCustom))
    clock=next(x for x in matlib.get_inputs_for_material_expression(m,raw) if isinstance(x,u.MaterialExpressionCollectionParameter))
    gain=matlib.create_material_expression(m,u.MaterialExpressionCustom,-300,240)
    gain.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT1)
    inp=u.CustomInput();inp.set_editor_property('input_name','Seconds');gain.set_editor_property('inputs',[inp])
    gain.set_editor_property('code','return lerp(1.0,0.013,smoothstep(32.7083,32.875,Seconds)*(1.0-smoothstep(34.5,35.1667,Seconds)));')
    assert matlib.connect_material_expressions(clock,'',gain,'Seconds')
    assert matlib.connect_material_expressions(gain,'',mult,'B')
    matlib.recompile_material(m);save(m)
for n in ('Lantern loader | BeamPort','Lantern loader | BeamStarboard'):actors[n].static_mesh_component.set_material(0,m)
actors['Opening Dream | master sequence'].set_sequence(seq)
assert len(cuts)==20 and seq.get_playback_end()==1992
assert all(seq.locate_bound_objects(b,world) for b in seq.get_bindings())
save(seq);assert levels.save_current_level()
for n,lo,hi in [('Clouds',0,696),('Transit',696,1284),('Recognition',1284,1848),('Hand',174,294)]:
    p=finish+'/MRQ_'+n
    cfg=u.load_asset(p) if E.does_asset_exist(p) else E.duplicate_asset(B+'/Grooms/SmoothBreeze/MRQ_Open',p)
    o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
    o.output_resolution=u.IntPoint(3840,1608);o.custom_start_frame=lo;o.custom_end_frame=hi
    o.output_directory=u.DirectoryPath(str(out/('Hand' if n=='Hand' else 'Master')));save(cfg)
print('FULL LIGHTING READY',len(cuts),seq.get_path_name())
