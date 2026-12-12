"""Final carriage glass double and performance / shot pickups in the alternate map."""
from pathlib import Path
import sys,json,math,os,unreal as u
D=Path(__file__).resolve().parents[1]/'Source';sys.path.insert(0,str(D.parents[1]/'Authoring'))
from assets import B,cast,E,load,save,tools,M
P=B+'/BeneathTheNeon';L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem);V=u.Vector;R=u.Rotator
assert L.load_level(P+'/L_BeneathTheNeon');world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
seq=load(P+'/LS_BeneathTheNeon');N=seq.get_playback_end();by={a.get_actor_label():a for a in A.get_all_level_actors()}
jay=by['Jay / observation seat'];sk=jay.skeletal_mesh_component
for b in list(seq.get_bindings()):
 if str(b.get_display_name())=='Jay reflected in observation pane':b.remove()
if 'Jay reflected in observation pane' in by:A.destroy_actor(by['Jay reflected in observation pane'])
a=A.spawn_actor_from_class(u.SkeletalMeshActor,V(-48,198,98),R(yaw=75));a.set_actor_label('Jay reflected in observation pane');a.set_folder_path('Carriage / glass');a.tags=['NightTransit']
a.set_actor_enable_collision(False);a.set_actor_scale3d(V(1,-1,1));c=a.skeletal_mesh_component;c.set_skeletal_mesh_asset(sk.skeletal_mesh_asset);c.set_cast_shadow(False)
def node(m,cls,**kwargs):
 o=M.create_material_expression(m,cls)
 for k,v in kwargs.items():o.set_editor_property(k,v)
 return o
def init(n,cls,fac):return load(P+'/'+n) if E.does_asset_exist(P+'/'+n) else tools.create_asset(n,P,cls,fac)
m=init('M_CarriageSilvering',u.Material,u.MaterialFactoryNew());M.delete_all_material_expressions(m)
m.set_editor_property('used_with_skeletal_mesh',True);m.set_editor_property('used_with_morph_targets',True) if hasattr(m,'used_with_morph_targets') else None
m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT);m.set_editor_property('two_sided',True)
tex=node(m,u.MaterialExpressionTextureSampleParameter2D,parameter_name='Surface',texture=load('/Engine/EngineResources/WhiteSquareTexture'))
normal=node(m,u.MaterialExpressionPixelNormalWS);view=node(m,u.MaterialExpressionCameraVectorWS);clock=node(m,u.MaterialExpressionCollectionParameter,collection=load(B+'/MPC_NightBroadcast'),parameter_name='OnAirSeconds')
custom=node(m,u.MaterialExpressionCustom,code="""float nd=abs(dot(normalize(N),normalize(V)));float light=.50+.50*max(0.,cos(t*.61));
return float3(.21,.38,.60)*pow(max(C,float3(.04,.04,.04)),.65)*(.55+.45*nd)+float3(.18,.035,.052)*light*nd;""",output_type=u.CustomMaterialOutputType.CMOT_FLOAT3)
pins=[]
for n in ('C','N','V','t'):
 k=u.CustomInput();k.set_editor_property('input_name',n);pins.append(k)
custom.set_editor_property('inputs',pins)
for obj,src,name in [(tex,'RGB','C'),(normal,'','N'),(view,'','V'),(clock,'','t')]:M.connect_material_expressions(obj,src,custom,name)
M.connect_material_property(custom,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
fade=node(m,u.MaterialExpressionScalarParameter,parameter_name='Density',default_value=.19)
alpha=node(m,u.MaterialExpressionMultiply);M.connect_material_expressions(tex,'A',alpha,'A');M.connect_material_expressions(fade,'',alpha,'B');M.connect_material_property(alpha,'',u.MaterialProperty.MP_OPACITY);M.recompile_material(m);save(m)
for i,s in enumerate(sk.skeletal_mesh_asset.materials):
 old=s.material_interface;slot=str(s.material_slot_name);mat=init('MI_Pane_'+slot,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew());M.set_material_instance_parent(mat,m)
 tex0=M.get_material_instance_texture_parameter_value(old,'Surface') if isinstance(old,u.MaterialInstanceConstant) else None
 if tex0:M.set_material_instance_texture_parameter_value(mat,'Surface',tex0)
 M.set_material_instance_scalar_parameter_value(mat,'Density',.29 if slot.endswith(('Face','Hair','Lock','Cap')) else .13 if any(x in slot for x in ['Shell','Amber','Iris','Lash','Mouth','Brow']) else .045)
 M.update_material_instance(mat);save(mat);c.set_material(i,mat)
b=seq.add_possessable(a);s=b.add_track(u.MovieScene3DTransformTrack).add_section();s.set_range(0,N);ch=s.get_all_channels()
for chan,val in zip(ch,[-48,198,98,0,0,75,1,-1,1]):chan.set_default(val)
def key(c,f,v):c.add_key(u.FrameNumber(round(f)),float(v),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
for f in range(0,1431,4):
 t=f/24;key(ch[0],f,128*t-48);key(ch[2],f,98+.32*math.sin(3.57*t)+.15*math.sin(7.14*t+.63))
# The optical double exists for the seated window shots alone.
vis=b.add_track(u.MovieSceneVisibilityTrack).add_section();vis.set_range(0,N);vc=vis.get_all_channels()[0];vc.set_default(False)
for f,val in [(0,True),(152,False),(1276,True),(1397,False)]:vc.add_key(u.FrameNumber(f),val)
clip=load(P+'/A_JayConversation');c.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE);c.set_animation(clip)
s=b.add_track(u.MovieSceneSkeletalAnimationTrack).add_section();q=s.params;q.animation=clip;s.params=q;s.set_range(0,1400)
# Final timing can be adjusted from the single Sequencer timeline.
save(seq);assert L.save_current_level()
for name,lo,hi in [('GlassIn',0,152),('GlassOut',1276,1397)]:
 base=P+'/MRQ_Neon';cfg=load(base+name) if E.does_asset_exist(base+name) else E.duplicate_asset(base+'Master',base+name)
 dest=cfg.find_or_add_setting_by_class(u.MoviePipelineOutputSetting);dest.output_directory=u.DirectoryPath(str(D.parent/'Frames'/name));dest.use_custom_playback_range=True;dest.custom_start_frame=lo;dest.custom_end_frame=hi;save(cfg)
print('PANE AND PICKUPS READY')
