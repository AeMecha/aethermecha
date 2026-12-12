from pathlib import Path
import sys,struct,gzip,json
import unreal as u
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
from geography import ROOT,SETS
B='/Game/AetherMecha/Environments/Nightwood/Ending';BE='/Game/AetherMecha/Environments/BeachNight/Materials/'
E=u.EditorAssetLibrary;AT=u.AssetToolsHelpers.get_asset_tools();ML=u.MaterialEditingLibrary
def load(p):
 a=u.load_asset(p);assert a,p;return a
def make(n,folder,cls,factory):
 path=B+'/'+folder+'/'+n
 return load(path) if E.does_asset_exist(path) else AT.create_asset(n,B+'/'+folder,cls,factory())
def save(a):assert E.save_loaded_asset(a,False),a
def imp(name,ext,vertex_colors=False):
 dest=B+'/Scenery';p=dest+'/'+name
 if E.does_asset_exist(p):return load(p)
 t=u.AssetImportTask();t.filename=str(ROOT/'Source'/(name+ext));t.destination_path=dest;t.destination_name=name;t.automated=True;t.save=True
 if ext=='.fbx':
  ui=u.FbxImportUI()
  for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_as_skeletal=False,import_animations=False,import_materials=False,import_textures=False).items():ui.set_editor_property(k,v)
  if vertex_colors:ui.static_mesh_import_data.set_editor_property('vertex_color_import_option',u.VertexColorImportOption.REPLACE)
  ui.static_mesh_import_data.set_editor_property('combine_meshes',True);ui.static_mesh_import_data.set_editor_property('auto_generate_collision',False);t.options=ui
 AT.import_asset_tasks([t]);return load(p)
def expr(m,cls,**vals):
 e=ML.create_material_expression(m,cls)
 for k,v in vals.items():e.set_editor_property(k,v)
 return e
def custom(m,code,inputs):
 e=expr(m,u.MaterialExpressionCustom,code=code,output_type=u.CustomMaterialOutputType.CMOT_FLOAT3)
 ps=[]
 for key in inputs:
  p=u.CustomInput();p.set_editor_property('input_name',key);ps.append(p)
 e.set_editor_property('inputs',ps)
 for key,node in inputs.items():assert ML.connect_material_expressions(node,'',e,key)
 return e
def prop(m,e,k):assert ML.connect_material_property(e,'',getattr(u.MaterialProperty,'MP_'+k))
def done(m):ML.recompile_material(m);save(m)
def plain(n):
 m=make(n,'Scenery',u.Material,u.MaterialFactoryNew);ML.delete_all_material_expressions(m);m.set_editor_property('two_sided',True);return m
def constant(m,c):return expr(m,u.MaterialExpressionConstant3Vector,constant=u.LinearColor(*c,1))
def scalar(m,v):return expr(m,u.MaterialExpressionConstant,r=v)
def params(m):return expr(m,u.MaterialExpressionCollectionParameter,collection=load(BE+'MPC_BeachTime'),parameter_name='TideSeconds')
def mats():
 for n in ['SM_IntertidalHeadland']+['SM_LanternKelp'+str(j) for j in (1,2,3)]:imp(n,'.fbx')
 moon=imp('T_Moonfall','.png');cloud=imp('T_ShelfOverSea','.png');bolts=imp('T_ForkLightning','.png')
 noise=(SETS/'BeachNight/Authoring/noise.ush').read_text()
 sky=plain('M_BrokenSky');sky.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
 prop(sky,custom(sky,noise+(here/'sky.ush').read_text(),dict(Ray=expr(sky,u.MaterialExpressionCameraVectorWS),T=params(sky),Screen=expr(sky,u.MaterialExpressionViewSize),Moon=expr(sky,u.MaterialExpressionTextureObject,texture=moon),Cloud=expr(sky,u.MaterialExpressionTextureObject,texture=cloud),Bolts=expr(sky,u.MaterialExpressionTextureObject,texture=bolts))),'EMISSIVE_COLOR');done(sky)
 p=B+'/Scenery/M_LivingSurf';water=load(p) if E.does_asset_exist(p) else E.duplicate_asset(BE+'M_TideAndShellSand',p)
 original=ML.get_material_property_input_node(water,u.MaterialProperty.MP_EMISSIVE_COLOR)
 if not isinstance(original,u.MaterialExpressionAdd):
  light=custom(water,noise+(here/'ocean.ush').read_text(),dict(P=expr(water,u.MaterialExpressionWorldPosition),T=params(water),Cam=expr(water,u.MaterialExpressionCameraPositionWS)))
  add=expr(water,u.MaterialExpressionAdd);ML.connect_material_expressions(original,'',add,'A');ML.connect_material_expressions(light,'',add,'B');prop(water,add,'EMISSIVE_COLOR');done(water)
 else:
  for node in ML.get_inputs_for_material_expression(water,original):
   if isinstance(node,u.MaterialExpressionCustom) and 'twinkle' in node.get_editor_property('code'):
    node.set_editor_property('code',noise+(here/'ocean.ush').read_text());done(water)
 for n,c,ec,metal,rough in [('KelpStem',(.006,.07,.096),(.004,.09,.12),.62,.29),('KelpSail',(.012,.095,.18),(.005,.155,.235),.49,.30),('KelpLumen',(.021,.39,.40),(.055,2.35,2.9),.29,.22)]:
  m=plain('M_'+n);prop(m,constant(m,c),'BASE_COLOR');prop(m,constant(m,ec),'EMISSIVE_COLOR');prop(m,scalar(m,metal),'METALLIC');prop(m,scalar(m,rough),'ROUGHNESS')
  prop(m,custom(m,'float w=saturate(P.z/125.);return float3(8*sin(P.y*.005+T*.52+P.z*.008),4*cos(T*.43+P.x*.009),1.8*sin(T*.7+.019*P.y))*w*w;',dict(P=expr(m,u.MaterialExpressionWorldPosition),T=params(m))),'WORLD_POSITION_OFFSET');done(m)
 m=plain('M_SaltBasalt')
 prop(m,custom(m,noise+'''float l=F.fb(P.xy*.012+P.z*.019);float s=sin(P.z*.082+3*l+.014*P.y);float seam=smoothstep(.72,.97,s);float grain=F.fb(float2(P.x+P.z,P.y-P.z)*.13);return lerp(float3(.027,.035,.053),float3(.134,.150,.17),saturate(.58*l+.26*grain+.42*seam));''',dict(P=expr(m,u.MaterialExpressionWorldPosition))),'BASE_COLOR')
 prop(m,scalar(m,.63),'ROUGHNESS');done(m)
def animation():
 dest=B+'/Performance/A_Lhaeira_Littoral'
 a=load(dest) if E.does_asset_exist(dest) else E.duplicate_asset('/Game/AetherMecha/Environments/Nightwood/Performance/A_Lhaeira_DoorBeneathTheNight',dest)
 c=a.controller;c.open_bracket('Coastal gait, float and sung phrases',False)
 with gzip.open(ROOT/'Source/coast.motion.gz','rb') as f:
  h=json.loads(f.read(struct.unpack('<I',f.read(4))[0]));n=h['frames'];sc=[u.Vector(1,1,1)]*n
  for b in h['bones']:
   rows=list(struct.iter_unpack('<7f',f.read(n*28)))
   if not c.set_bone_track_keys(b,[u.Vector(*r[:3]) for r in rows],[u.Quat(*r[3:]) for r in rows],sc,False):
    c.add_bone_curve(b,False);assert c.set_bone_track_keys(b,[u.Vector(*r[:3]) for r in rows],[u.Quat(*r[3:]) for r in rows],sc,False)
 vals=list(struct.iter_unpack('<4f',(ROOT/'Source/head.bin').read_bytes()))
 for i,axis in enumerate('XYZW'):
  id=u.AnimationCurveIdentifier();id.set_curve_identifier('MouthHead'+axis,u.RawCurveTrackTypes.RCT_FLOAT);assert c.set_curve_keys(id,[u.RichCurveKey(time=k/30,value=q[i],interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for k,q in enumerate(vals)],False)
 c.close_bracket(False);save(a)
if __name__=='__main__':
 E.make_directory(B+'/Scenery');E.make_directory(B+'/Performance');mats();animation();print('LITTORAL_ASSETS_READY')
