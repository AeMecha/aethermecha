"""Alternate stage coverage, a held partner phrase, and the first reflected projector fault."""
from pathlib import Path
import sys
import unreal as u
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from import_duets import import_performance
B='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime'
E=u.EditorAssetLibrary; A=u.get_editor_subsystem(u.EditorActorSubsystem); L=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert L.load_level(B+'/L_TheRuby_SensualPrime')
s=E.load_asset(B+'/Edit/LS_SensualPrime');actors={a.get_actor_label():a for a in A.get_all_level_actors()}
binds={str(b.get_display_name()):b for b in s.get_bindings()}
V=u.Vector;ML=u.MaterialEditingLibrary
# A blink activates the morph-target shader variant even on otherwise rigid clothing.
cast='/Game/AetherMecha/Characters/TheRuby/AnimeCast'
for path in ('Materials/M_Ruby_AnimeHead','VRoid/Materials/M_Ruby_ShiftWear','VRoid/Materials/M_Ruby_VRoidProjection'):
    material=E.load_asset(cast+'/'+path)
    if not material.get_editor_property('used_with_morph_targets'):
        material.set_editor_property('used_with_morph_targets',True)
        ML.recompile_material(material)
        assert E.save_loaded_asset(material,False)
for label,rig in [('Floor dancer 11','House'),('Floor dancer 17','Sample1')]:
    name='A_RailTurn_'+rig
    if not E.does_asset_exist(B+'/Cast/'+name):import_performance(here.parent/'Source/HouseMotion'/(name+'.json.gz'))
    tr=binds[label].find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0]
    sec=next(a for a in tr.get_sections() if a.get_start_frame()==4657)
    p=sec.params;p.animation=E.load_asset(B+'/Cast/'+name);sec.params=p
def key(ch,t,v):
    ch.add_key(u.FrameNumber(t),float(v),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
def cam_at(start,stop,src,dest,aim0,aim1,mm,iris):
    b=next(b for b in s.get_bindings() if isinstance(actors.get(str(b.get_display_name())),u.CineCameraActor) and any(q.get_start_frame()==start for tr in b.find_tracks_by_type(u.MovieScene3DTransformTrack) for q in tr.get_sections()))
    cam=actors[str(b.get_display_name())];c=cam.get_cine_camera_component();cam.modify();c.modify();c.current_focal_length=mm;c.current_aperture=iris
    ch=b.find_tracks_by_type(u.MovieScene3DTransformTrack)[0].get_sections()[0].get_all_channels()
    cc=next(k for k in b.get_child_possessables() if k.find_tracks_by_type(u.MovieSceneFloatTrack))
    fc=next(tr for tr in cc.find_tracks_by_type(u.MovieSceneFloatTrack) if str(tr.get_property_name())=='ManualFocusDistance').get_sections()[0].get_all_channels()[0]
    for f in sorted(set([start,stop-1,*range(start,stop,5)])):
        t=(f-start)/(stop-1-start);e=t*t*(3-2*t)
        eye=V(*src)+(V(*dest)-V(*src))*e;aim=V(*aim0)+(V(*aim1)-V(*aim0))*e
        rot=u.MathLibrary.find_look_at_rotation(eye,aim)
        for channel,val in zip(ch,[eye.x,eye.y,eye.z,0.,rot.pitch,rot.yaw]):key(channel,f,val)
        key(fc,f,(eye-aim).length())
        if f==start:cam.set_actor_location_and_rotation(eye,rot,False,True)
# A quiet lateral three-quarter, a low mic-side medium, then a tighter reverse.
cam_at(294,354,(5431,24,329),(5438,29,334),(5583,115,348),(5583,116,350),49,4.6)
cam_at(521,727,(5455,207,351),(5467,187,357),(5583,115,352),(5582,116,354),56,3.9)
cam_at(902,1011,(5437,51,330),(5446,41,337),(5589,117,345),(5584,116,349),50,4.5)
cam_at(1202,1303,(5482,184,361),(5474,191,357),(5582,117,351),(5582,116,350),48,4.4)
cam_at(2034,2112,(2260,-52,737),(2290,-25,729),(3450,20,-115),(3465,31,-123),16.5,6.3)
# Four low-intensity reflections share the actual source rigs and animations.
# Project the animated vertices onto the wet floor in the viewing direction.
matpath=B+'/Light/M_Ruby_WetFigure'
m=E.load_asset(matpath) if E.does_asset_exist(matpath) else u.AssetToolsHelpers.get_asset_tools().create_asset('M_Ruby_WetFigure',B+'/Light',u.Material,u.MaterialFactoryNew())
ML.delete_all_material_expressions(m);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);m.set_editor_property('two_sided',False);m.set_editor_property('used_with_skeletal_mesh',True);m.set_editor_property('used_with_morph_targets',True)
def node(cls,**props):
    n=ML.create_material_expression(m,cls)
    for k,v in props.items():n.set_editor_property(k,v)
    return n
pos=node(u.MaterialExpressionWorldPosition);orig=node(u.MaterialExpressionObjectPositionWS)
def custom(code,width,args):
    pins=[]
    for k in args:
        p=u.CustomInput();p.set_editor_property('input_name',k);pins.append(p)
    n=node(u.MaterialExpressionCustom,code=code,inputs=pins,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(width)))
    for k,a in args.items():assert ML.connect_material_expressions(a,'',n,k)
    return n
shift=custom('float h=max(0.,P.z-77.); float2 dir=normalize(float2(2255.,-30.)-O.xy); return float3(dir*(72.+.63*h),7.0+.002*h-P.z);',3,{'P':pos,'O':orig})
assert ML.connect_material_property(shift,'',u.MaterialProperty.MP_WORLD_POSITION_OFFSET)
color=node(u.MaterialExpressionVectorParameter,parameter_name='Radiance',default_value=u.LinearColor(.52,.26,1.4,1))
assert ML.connect_material_property(color,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
grain=custom('float grain=.5+.5*sin(P.x*.54+1.8*sin(P.y*.16)+.30*sin(P.y*.71)); return .18+.40*grain*grain;',1,{'P':pos})
assert ML.connect_material_property(grain,'',u.MaterialProperty.MP_OPACITY);ML.recompile_material(m);assert E.save_loaded_asset(m,False)
def visibility(b,points):
    for tr in b.find_tracks_by_type(u.MovieSceneVisibilityTrack):b.remove_track(tr)
    sec=b.add_track(u.MovieSceneVisibilityTrack).add_section();sec.set_range(0,s.get_playback_end())
    ch=sec.get_all_channels()[0];ch.set_default(False)
    for t,v in points:ch.add_key(u.FrameNumber(t),v)
for unit,color in [('01',(.11,.51,2.8)),('02',(.31,.28,2.6)),('03',(.22,.46,2.6)),('04',(.38,.48,4.1))]:
    label='Hologram - Unit '+unit;actor=actors[label];copylabel='Wet floor | Unit '+unit;sk=actor.skeletal_mesh_component
    ob=actors.get(copylabel) or A.spawn_actor_from_class(u.SkeletalMeshActor,actor.get_actor_location(),actor.get_actor_rotation())
    ob.set_actor_label(copylabel);ob.set_folder_path('Sensual Prime/Reflections');ob.set_actor_transform(actor.get_actor_transform(),False,True);ob.set_actor_enable_collision(False)
    mesh=ob.skeletal_mesh_component;mesh.set_skeletal_mesh_asset(sk.skeletal_mesh_asset);mesh.set_cast_shadow(False);mesh.set_editor_property('bounds_scale',4.);mesh.set_editor_property('render_custom_depth',False)
    midname='MI_Ruby_WetFigure'+unit;mp=B+'/Light/'+midname
    mi=E.load_asset(mp) if E.does_asset_exist(mp) else u.AssetToolsHelpers.get_asset_tools().create_asset(midname,B+'/Light',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
    ML.set_material_instance_parent(mi,m);ML.set_material_instance_vector_parameter_value(mi,'Radiance',u.LinearColor(*color,1));ML.update_material_instance(mi);assert E.save_loaded_asset(mi,False)
    for i in range(mesh.get_num_materials()):mesh.set_material(i,mi)
    ob.set_actor_hidden_in_game(True);b=binds.get(copylabel) or s.add_possessable(ob)
    points=[(0,False),(2034,True),(2112,False)]
    if unit=='04':points[2:2]=[(2073,False),(2086,True)]
    visibility(b,points)
    for tr in b.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack):b.remove_track(tr)
    tr=b.add_track(u.MovieSceneSkeletalAnimationTrack)
    for original in binds[label].find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0].get_sections():
        lo=original.get_start_frame();hi=original.get_end_frame()
        if hi<=2034 or lo>=2112:continue
        # Keep the original clock so skin and reflection agree at the cut.
        part=tr.add_section();part.set_range(lo,hi);part.params=original.params
assert E.save_loaded_asset(s,False);assert L.save_current_level()
print('EX47 SUCCESS')
