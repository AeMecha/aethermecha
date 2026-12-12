from pathlib import Path
import unreal as u,json,gzip,math
S=Path(__file__).resolve().parents[1]/'Source';C=Path('/mnt/MECHA/AetherMecha/Characters/Chuck');B='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime'
E=u.EditorAssetLibrary;L=u.MaterialEditingLibrary;T=u.AssetToolsHelpers.get_asset_tools();MP=u.MaterialProperty
def load(p):
 a=E.load_asset(p);assert a,p;return a
def make(n,d,cls,fac):
 p=B+'/'+d+'/'+n;return load(p) if E.does_asset_exist(p) else T.create_asset(n,p.rsplit('/',1)[0],cls,fac())
def save(a):assert E.save_loaded_asset(a,False)
def imp(p,n,d,opt=None):
 t=u.AssetImportTask();t.filename=str(p);t.destination_path=B+'/'+d;t.destination_name=n;t.replace_existing=True;t.automated=True;t.save=True
 if opt:t.options=opt
 T.import_asset_tasks([t]);return load(t.destination_path+'/'+n)
for d in ['Cast','Booth','Audio','Light','Edit']:E.make_directory(B+'/'+d)
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
def mat(n):
 global m
 m=make(n,'Light',u.Material,u.MaterialFactoryNew);L.delete_all_material_expressions(m);m.set_editor_property('two_sided',True)
 return m
def node(cls,**kw):
 n=L.create_material_expression(m,cls)
 for k,v in kw.items():n.set_editor_property(k,v)
 return n
def link(a,b):assert L.connect_material_property(a,'',b)
def custom(code,inputs,typ=u.CustomMaterialOutputType.CMOT_FLOAT3):
 n=node(u.MaterialExpressionCustom,code=code,output_type=typ)
 args=[]
 for name in inputs:q=u.CustomInput();q.set_editor_property('input_name',name);args.append(q)
 n.set_editor_property('inputs',args)
 for name,arg in inputs.items():assert L.connect_material_expressions(arg,'',n,name)
 return n
def done():L.layout_material_expressions(m);L.recompile_material(m);save(m)
def color(c):return u.LinearColor(*c,1.)
def constant(x):return node(u.MaterialExpressionConstant,r=x)
master=mat('M_HouseEquipment')
tint=node(u.MaterialExpressionVectorParameter,parameter_name='Color',default_value=color((.1,.1,.1)))
p=node(u.MaterialExpressionWorldPosition)
tex=node(u.MaterialExpressionTextureSampleParameter2D,parameter_name='Grain',texture=load('/Game/AetherMecha/Characters/Chuck/Textures/T_Chuck_Shell'))
c=custom('return Tint*(.76+.65*dot(Tex,float3(.35,.5,.15))+.04*sin(P.z*15.+P.y*.91));',{'Tint':tint,'Tex':tex,'P':p});link(c,MP.MP_BASE_COLOR)
link(custom('return Tint*Gain;',{'Tint':tint,'Gain':node(u.MaterialExpressionScalarParameter,parameter_name='Glow',default_value=0.)}),MP.MP_EMISSIVE_COLOR)
for prop,name,val in [(MP.MP_ROUGHNESS,'Rough',.54),(MP.MP_METALLIC,'Metal',.1)]:link(node(u.MaterialExpressionScalarParameter,parameter_name=name,default_value=val),prop)
done()
surf={}
for n,col,ro,me,gl in [('Powder',(.043,.051,.065),.58,.58,0),('Hardware',(.20,.22,.24),.36,.78,0),('Inset',(.008,.012,.017),.83,.05,0),('Rubber',(.020,.022,.026),.78,.03,0),('Readout',(.035,.55,.79),.32,.04,1.9),('Amber',(.92,.20,.025),.37,.1,1.6),('Bronze',(.29,.14,.06),.43,.65,0),('Grille',(.16,.17,.18),.43,.75,0),('Legend',(.43,.46,.44),.71,.03,.15),('Optic',(.21,.004,.008),.28,.32,.035)]:
 mi=make('MI_Deck_'+n,'Booth',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew);L.set_material_instance_parent(mi,master)
 L.set_material_instance_vector_parameter_value(mi,'Color',color(col))
 for k,v in [('Rough',ro),('Metal',me),('Glow',gl)]:L.set_material_instance_scalar_parameter_value(mi,k,v)
 L.update_material_instance(mi);save(mi);surf[n]=mi
for n in ['SM_RubyBroadcastDeck','SM_HouseMicrophone','SM_BramFittedGoggles']:
 ui=u.FbxImportUI()
 for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_as_skeletal=False,import_mesh=True,import_materials=False,import_textures=False).items():ui.set_editor_property(k,v)
 ui.static_mesh_import_data.generate_lightmap_u_vs=False;mesh=imp(S/(n+'.fbx'),n,'Booth',ui)
 for i,slot in enumerate(mesh.static_materials):mesh.set_material(i,surf[str(slot.material_slot_name).split('.')[0]])
 save(mesh)
# Remove just the frame geometry from the resident's original hardware materials. Its refitted copy is head-bound.
dj=load('/Game/AetherMecha/Characters/TheRuby/AnimeCast/SK_Ruby_Bram')
for i in (3,4):
 old=dj.materials[i].material_interface
 # Inventory stores the live instance overrides on Bram.
 act=None
 u.get_editor_subsystem(u.LevelEditorSubsystem).load_level('/Game/AetherMecha/Environments/RefluxCity/TheRuby/L_RefluxCity_TheRuby')
 act=next(a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()=='DJ - house resident')
 old=act.skeletal_mesh_component.get_material(i);orig=old.parent
 name=B+'/Booth/M_BramBelowHead'+str(i)
 m=load(name) if E.does_asset_exist(name) else E.duplicate_asset(orig.get_path_name().split('.')[0],name)
 m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
 rest=node(u.MaterialExpressionPreSkinnedPosition)
 vertex_z=node(u.MaterialExpressionComponentMask,b=True);L.connect_material_expressions(rest,'',vertex_z,'')
 vary=node(u.MaterialExpressionVertexInterpolator);L.connect_material_expressions(vertex_z,'',vary,'')
 link(custom('return step(RestZ,156.);',{'RestZ':vary},u.CustomMaterialOutputType.CMOT_FLOAT1),MP.MP_OPACITY_MASK);done()
 name=B+'/Booth/MI_BramHardware'+str(i)
 mi=load(name) if E.does_asset_exist(name) else E.duplicate_asset(old.get_path_name().split('.')[0],name);L.set_material_instance_parent(mi,m);L.update_material_instance(mi);save(mi)
# Red phosphor keeps separate texture detail, cutout eyes and the silhouette of her costume.
lha=load('/Game/AetherMecha/Characters/Lhaeira/SK_Lhaeira')
for cut in (0,1):
 master=mat('M_LhaeiraRuby'+str(cut));m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT);m.set_editor_property('used_with_skeletal_mesh',True);m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
 white=load('/Engine/EngineResources/WhiteSquareTexture');tex=node(u.MaterialExpressionTextureSampleParameter2D,parameter_name='Surface',texture=white);p=node(u.MaterialExpressionWorldPosition);fres=node(u.MaterialExpressionFresnel,exponent=2.7)
 ink=node(u.MaterialExpressionScalarParameter,parameter_name='Ink',default_value=.24)
 link(custom('float lum=dot(T,float3(.32,.52,.16)); float shape=.28+.88*saturate(dot(N,normalize(float3(-.76,.28,.64)))*.79+.23); float l=K*(.12+pow(saturate(lum),.63)*2.58)*shape; float scan=.88+.12*sin(P.z*4.1); return float3(l*3.8+F*1.15,l*.69+F*.25,l*.78+F*.36)*scan;',{'T':tex,'P':p,'F':fres,'K':ink,'N':node(u.MaterialExpressionPixelNormalWS)}),MP.MP_EMISSIVE_COLOR)
 a=node(u.MaterialExpressionComponentMask,a=True);L.connect_material_expressions(tex,'RGBA',a,'')
 link(custom(('return A*' if cut else 'return ')+'(.6+.4*smoothstep(.06,.24,frac(P.z*.80)));',{'A':a,'P':p},u.CustomMaterialOutputType.CMOT_FLOAT1),MP.MP_OPACITY_MASK);m.set_editor_property('opacity_mask_clip_value',.68);done()
 for i,slot in enumerate(lha.materials):
  old=slot.material_interface;alpha=old.get_base_material().get_editor_property('blend_mode')==u.BlendMode.BLEND_MASKED
  if int(alpha)!=cut:continue
  mi=make('MI_RedLhaeira_'+str(i),'Light',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew);L.set_material_instance_parent(mi,master)
  t=L.get_material_instance_texture_parameter_value(old,'Surface') or white;L.set_material_instance_texture_parameter_value(mi,'Surface',t)
  surface=old.get_name().removeprefix('MI_LH_')
  gains={'EyeLight':2.4,'Sclera':1.75,'Iris':.29,'Brows':.21,'Lashes':.19,'Eyeliner':.17,'EyeExtra':.25,'Hair':.42,'GarnetHair':.61,'Mouth':.41,'Gem':1.22,'PaleGem':1.5,'Binding':.31,'Silk':.46,'Silver':.94,'Bronze':.65,'Feather':.68}
  L.set_material_instance_scalar_parameter_value(mi,'Ink',gains.get(surface,1.))
  L.update_material_instance(mi);save(mi)
for n in ('Ruby_Room','Chuck_PA','Sensual_Prime','Power_Down'):imp(S/(n+'.wav'),'SW_'+n,'Audio')
chuck=load('/Game/AetherMecha/Characters/Chuck/SK_Chuck');ui=u.FbxImportUI()
for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_ANIMATION,import_as_skeletal=True,import_mesh=False,import_animations=True,import_materials=False,import_textures=False,skeleton=chuck.skeleton).items():ui.set_editor_property(k,v)
ui.anim_sequence_import_data.set_editor_property('use_default_sample_rate',False);ui.anim_sequence_import_data.set_editor_property('custom_sample_rate',24)
anim=imp(C/'Exports/A_Chuck_OnMic.fbx','A_Chuck_OnMic','Cast',ui)
asset=u.EditorAssetLibrary.load_asset('/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/Cast/A_Chuck_OnMic')
p=u.AnimPoseExtensions.get_anim_pose_at_time(asset,0,u.AnimPoseEvaluationOptions())
root=u.AnimPoseExtensions.get_ref_bone_pose(p,'Root',u.AnimPoseSpaces.LOCAL)
con=asset.controller;con.open_bracket('Match the VRM skeletal reference basis',False)
assert con.set_bone_track_keys('Root',[root.translation],[root.rotation],[root.scale3d],False)
con.close_bracket(False)
assert u.EditorAssetLibrary.save_loaded_asset(asset,False)
p=u.AnimPoseExtensions.get_anim_pose_at_time(asset,9,u.AnimPoseEvaluationOptions())
head=u.AnimPoseExtensions.get_bone_pose(p,'J_Bip_C_Head',u.AnimPoseSpaces.WORLD)
print('REAL_HEIGHT',head.translation,head.scale3d);assert 141<head.translation.z<168

def curve(anim,mesh,suffix,points):
 n=next(n for n in mesh.get_all_morph_target_names() if str(n).endswith(suffix))
 id=u.AnimationCurveIdentifier();id.set_curve_identifier(n,u.RawCurveTrackTypes.RCT_FLOAT);c=anim.controller
 if not u.AnimationLibrary.does_curve_exist(anim,n,u.RawCurveTrackTypes.RCT_FLOAT):c.add_curve(id,4,False)
 c.set_curve_keys(id,[u.RichCurveKey(time=t,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for t,v in points],False)
src=json.loads((S/'Chuck_phones.json').read_text())['mouthCues']
vowels={'A':(0,0,0,0,0),'B':(.04,.35,0,.12,0),'C':(.20,.29,0,.43,0),'D':(.78,.03,.01,.06,.03),'E':(.20,0,.12,0,.57),'F':(.03,0,.70,0,.12),'G':(.035,.20,.02,.08,0),'H':(.17,.27,.03,.24,0),'X':(0,0,0,0,0)}
offset=6.5;c=anim.controller;c.open_bracket('Recorded microphone performance',False)
for j,suffix in enumerate('AIUEO'):
 points={0.:0.,offset:0.,65.:0.}
 for row in src:
  t=row['start']+offset;d=row['end']-row['start'];v=vowels[row['value']][j];points[round(t+min(.023,d*.25),4)]=v;points[round(t+d-min(.02,d*.24),4)]=v
 # Recorded laugh pulses open on each exhalation.
 if suffix=='A':
  for w in (12.28,12.56,12.84,13.08,13.38,13.68,13.99):
   for dt,y in ((-.07,.10),(0,.55),(.095,.22)):points[round(w+offset+dt,3)]=y
 curve(anim,chuck,'Fcl_MTH_'+suffix,sorted(points.items()))
def envelopes(centers,duration,fn):
 pts={0.:0.,duration:0.}
 for center in centers:
  for dx,v in fn:pts[round(center+dx,4)]=v
 return sorted(pts.items())
curve(anim,chuck,'Fcl_EYE_Close',envelopes([2.1,5.4,9,13.8,18.3,20.8,25.8,30.4,34,38.6,44.9,49.1,55.9,60.3,65],68,[(-.09,0),(0,.98),(.05,.90),(.16,0)]))
curve(anim,chuck,'Fcl_MTH_Fun',[(0,.08),(7,.17),(17,.32),(19,.62),(21.4,.31),(27,.12),(36,.37),(39,.13),(44,.25),(49,.13),(56,.44),(61,.25),(65,.11)])
curve(anim,chuck,'Fcl_BRW_Surprised',envelopes([7.8,15.1,23.6,33.7,43.8,53.4,60.55],68,[(-.52,0),(0,.32),(.31,.22),(.67,0)]))
c.close_bracket(False);save(anim)
for name,mesh in [('DJ',dj),('Toast',dj),('DJDance',dj),('Jay',load('/Game/AetherMecha/Characters/Jay/ReferenceEdition/SK_Jay_Reference'))]:
 d=json.load(gzip.open(S/(name+'_performance.json.gz'),'rt'));n={'DJ':'A_ResidentMix','DJDance':'A_ResidentDance','Jay':'A_JayRecognition','Toast':'A_CrowdSalute'}[name]
 fac=u.AnimSequenceFactory();fac.target_skeleton=mesh.skeleton;path=B+'/Cast/'+n
 anim=load(path) if E.does_asset_exist(path) else T.create_asset(n,B+'/Cast',u.AnimSequence,fac);c=anim.controller;c.open_bracket(n,False);c.remove_all_bone_tracks(False)
 c.set_frame_rate(u.FrameRate(120,1),False);c.set_number_of_frames(u.FrameNumber(120),False);c.set_frame_rate(u.FrameRate(24,1),False);c.set_number_of_frames(u.FrameNumber(d['N']-1),False)
 for n,rows in d['tracks'].items():
  c.add_bone_curve(n,False);assert c.set_bone_track_keys(n,[u.Vector(*r[:3]) for r in rows],[u.Quat(*r[3:7]) for r in rows],[u.Vector(*r[7:]) for r in rows],False)
 if name=='Jay':
  for suf,points in [('Fcl_BRW_Surprised',[(0,0),(.24,0),(.66,.62),(1.4,.46),(3.7,.32),(8.8,.26)]),('Fcl_MTH_O',[(0,0),(.5,0),(1.1,.25),(3.1,.13),(8.8,.12)]),('Fcl_EYE_Close',[(0,0),(3.3,0),(3.39,.94),(3.53,0),(8.9,0)])]:curve(anim,mesh,suf,points)
 c.close_bracket(False);save(anim)
dance='/Game/AetherMecha/Environments/Nightwood/Performance/A_Lhaeira_DoorBeneathTheNight';path=B+'/Cast/A_RedProjection'
anim=load(path) if E.does_asset_exist(path) else E.duplicate_asset(dance,path)
for n in lha.get_all_morph_target_names():
 if 'MTH_' in str(n) and u.AnimationLibrary.does_curve_exist(anim,n,u.RawCurveTrackTypes.RCT_FLOAT):u.AnimationLibrary.remove_curve(anim,n)
save(anim)
exec(compile((Path(__file__).parent/'hearth_material.py').read_text(),'hearth_material.py','exec'))
print('PRIME_ASSETS_COMPLETE')
