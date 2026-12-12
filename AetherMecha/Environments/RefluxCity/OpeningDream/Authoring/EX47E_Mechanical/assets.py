"""Import the modular castings and build their local-space industrial finishes."""
from pathlib import Path
import os
PASS=int(os.getenv("EX47_PASS","5"))
import unreal as u
R='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
F=R+'/EX47E_Mechanical';S=Path(__file__).resolve().parents[2]/'Source/EX47E_Mechanical';M=F+'/Materials'
T=u.AssetToolsHelpers.get_asset_tools();E=u.EditorAssetLibrary;L=u.MaterialEditingLibrary
E.make_directory(M)
def save(x):assert E.save_loaded_asset(x,False)
def task(path,dest,ui=None):
 a=u.AssetImportTask();a.automated=True;a.replace_existing=True;a.replace_existing_settings=True;a.save=True
 a.filename=str(path);a.destination_path=dest;a.destination_name=path.stem
 if ui:a.options=ui
 T.import_asset_tasks([a]);obj=u.load_asset(dest+'/'+path.stem);assert obj,path;return obj
textures={}
for path in S.glob('*.png'):
 name=path.stem.split('_')[-1];tex=task(path,M)
 if name=='SurfaceNormal':
  tex.srgb=False;tex.compression_settings=u.TextureCompressionSettings.TC_NORMALMAP;save(tex)
 if name=='Wear':
  tex.srgb=False;tex.compression_settings=u.TextureCompressionSettings.TC_MASKS;save(tex)
 textures[name]=tex
def material(n):
 path=M+'/M_EX47E_'+n
 m=u.load_asset(path) if E.does_asset_exist(path) else T.create_asset('M_EX47E_'+n,M,u.Material,u.MaterialFactoryNew())
 L.delete_all_material_expressions(m)
 return m
def node(cls,**props):
 obj=L.create_material_expression(m,cls)
 for k,v in props.items():obj.set_editor_property(k,v)
 return obj
def connect(a,p,b,q):assert L.connect_material_expressions(a,p,b,q),(p,q)
def prop(obj,k,p=''):assert L.connect_material_property(obj,p,getattr(u.MaterialProperty,'MP_'+k))
def s(v):return node(u.MaterialExpressionConstant,r=v)
def color(v):return node(u.MaterialExpressionConstant3Vector,constant=u.LinearColor(*v,1))
def scalar(k,x):return node(u.MaterialExpressionScalarParameter,parameter_name=k,default_value=x)
def custom(code,inputs,dim=1):
 obj=node(u.MaterialExpressionCustom,code=code,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(dim)))
 pins=[]
 for key in inputs:
  p=u.CustomInput();p.set_editor_property('input_name',key);pins.append(p)
 obj.set_editor_property('inputs',pins)
 for key,exp in inputs.items():connect(exp,'',obj,key)
 return obj
def shade_done():L.layout_material_expressions(m);L.recompile_material(m);save(m)
def tx(tex):return node(u.MaterialExpressionTextureSample,texture=tex)
def objt(t):return node(u.MaterialExpressionTextureObject,texture=t)
def filmclock():return node(u.MaterialExpressionCollectionParameter,collection=u.load_asset(R+'/Materials/MPC_Opening'),parameter_name='Seconds')
built={}
def finish(n):
 shade_done();built[n]=m
stock={'Porcelain':((.54,.508,.423),.24,.47),'Steel':((.143,.153,.155),.83,.39),
 'Graphite':((.084,.087,.095),.76,.38),'Rubber':((.023,.024,.026),.01,.74),
 'Chrome':((.56,.575,.576),.93,.23),'Stripe':((.78,.35,.064),.35,.46),
 'Fabric':((.058,.052,.045),.01,.83)}
iron=u.load_asset('/Game/AetherMecha/Environments/RefluxCity/JaysQuarters/Textures/T_Q_IronColor')
if PASS>=4:
 stock.update(Porcelain=((.49,.448,.371),.17,.53),Graphite=((.057,.061,.064),.80,.33),
              Chrome=((.49,.532,.548),.94,.235),Steel=((.127,.134,.139),.87,.32),Stripe=((.95,.277,.029),.42,.40))
for n,(c,metal,rough) in stock.items():
 m=material(n);uv=node(u.MaterialExpressionTextureCoordinate)
 data=dict(U=uv,W=objt(textures['Wear']),I=objt(iron),C=color(c))
 pat='float3 w=Texture2DSample(W,WSampler,U*2.15).rgb;float g=Texture2DSample(I,ISampler,U*1.25+0.13).r; '
 code=pat+'float3 finish=C*(.78+.49*g);float oxid=w.b*(1.-w.r);finish*=1.-.53*oxid;return lerp(finish,float3(.106,.102,.092),saturate(w.r*1.44+w.g*.44));'
 if PASS>=4:
  code=pat+'float grime=saturate(.14+.64*w.b+.33*(1.-g));float3 coat=C*(.72+.51*g)*(1.-.36*grime);float peel=saturate(w.r*.88+w.g*.59);return lerp(coat,float3(.097,.107,.099),peel);'
 if n in ('Rubber','Fabric'):code=pat+'return C*(.85+.42*g);'
 prop(custom(code,data,3),'BASE_COLOR')
 prop(custom(pat+f'return saturate({rough}+.13*(g-.42)+.10*w.b-.13*w.g);',data),'ROUGHNESS')
 prop(custom(pat+f'return lerp({metal},.84,saturate(w.r*1.3+w.g*.4));',data) if metal>.1 else s(metal),'METALLIC')
 if PASS>=5 and n not in ('Rubber','Fabric'):
  normal=node(u.MaterialExpressionTextureSample,texture=textures['SurfaceNormal'],sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
  prop(normal,'NORMAL')
 prop(s(.40),'SPECULAR');finish(n)
for n in ('Badge','Warning','Display'):
 m=material(n);tex=tx(textures[n if n!='Display' else 'Readout']) if n!='Display' else node(u.MaterialExpressionTextureSampleParameter2D,texture=textures['Readout'],parameter_name='Readout')
 if n=='Display':connect(custom('return float2(1.-U.x,U.y);',{'U':node(u.MaterialExpressionTextureCoordinate)},2),'',tex,'UVs')
 prop(tex,'BASE_COLOR')
 if n=='Display':prop(custom('return V*1.65;',{'V':tex},3),'EMISSIVE_COLOR')
 prop(s(.76 if n=='Display' else .58),'ROUGHNESS');prop(s(.0 if n=='Display' else .15),'METALLIC');
 if n=='Display':prop(s(.08),'SPECULAR')
 m.set_editor_property('two_sided',n!='Display');finish(n)
m=material('Coolant');uv=node(u.MaterialExpressionTextureCoordinate)
data=dict(UV=uv,Seconds=filmclock(),Game=node(u.MaterialExpressionTime),Clock=scalar('SequenceClock',1.),
          Tint=node(u.MaterialExpressionVectorParameter,parameter_name='FluidColor',default_value=u.LinearColor(1,.168,.009,1)),
          Bright=scalar('EmissiveIntensity',3.4),Rate=scalar('FlowSpeed',.42),Load=scalar('ThermalLoad',.37))
# U measures metres along the bent tube. The fast bright meniscus and slow marbling travel in one direction.
prop(custom('''float t=lerp(Game,Seconds,saturate(Clock));float q=UV.x-t*Rate*(.72+.75*Load);
float ribbon=.5+.5*cos(6.28318*(q/.243+.085*sin(6.28318*UV.y)+.10*sin(q*11.)));
float eddy=.5+.5*cos(q*17.5+2.1*sin(q*7.+6.28318*UV.y));
float hot=smoothstep(.64,.99,ribbon);
return max(0.,Bright)*Tint.rgb*((.33+.61*hot+.22*eddy)*(.87+.40*Load))+hot*float3(.18,.065,.007)*Bright;''',data,3),'EMISSIVE_COLOR')
prop(color((.48,.061,.003)),'BASE_COLOR');prop(s(.26),'ROUGHNESS');finish('Coolant')
for n in ('Sleeve','Windshield','Visor'):
 m=material(n)
 if n!='Visor':
  m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);m.set_editor_property('two_sided',True);m.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
  fres=node(u.MaterialExpressionFresnel,exponent=3.5,base_reflect_fraction=.025)
  prop(custom('return .065+.40*F;' if n=='Windshield' else 'return .046+.29*F;',{'F':fres}),'OPACITY')
  prop(color((.23,.29,.31) if n=='Windshield' else (.32,.105,.032)),'BASE_COLOR')
  prop(s(.12 if n=='Windshield' else .20),'ROUGHNESS');prop(s(.14),'METALLIC')
 else:
  prop(color((.011,.021,.026)),'BASE_COLOR');prop(s(.82),'METALLIC');prop(s(.155),'ROUGHNESS')
 prop(s(.62),'SPECULAR');finish(n)
for n in ('Amber','LampGlass'):
 m=material(n)
 prop(color((.68,.117,.009) if n=='Amber' else (.75,.755,.71)),'BASE_COLOR')
 if n=='Amber':prop(color(((5.8,.71,.019) if PASS>=4 else (2.6,.39,.021))),'EMISSIVE_COLOR')
 else:prop(custom('return float3(1,.924,.79)*(.55+5.6*smoothstep(33.28,33.81,T));',{'T':filmclock()},3),'EMISSIVE_COLOR')
 prop(s(.26),'ROUGHNESS');finish(n)
m=material('HiddenInsideHelmet');m.set_editor_property('used_with_skeletal_mesh',True);m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED);prop(s(0),'OPACITY_MASK');finish('HiddenInsideHelmet')
# Preserve the tested atmospheric falloff of the old projector while neutralizing its amber tint.
src=u.load_asset(R+'/Materials/M_AmberAir')
beam=E.duplicate_asset(src.get_path_name(),M+'/M_EX47E_SearchBeam') if not E.does_asset_exist(M+'/M_EX47E_SearchBeam') else u.load_asset(M+'/M_EX47E_SearchBeam')
m=beam;old=L.get_material_property_input_node(m,u.MaterialProperty.MP_EMISSIVE_COLOR)
if not isinstance(old,u.MaterialExpressionCustom) or 'EX47 optical scatter' not in str(old.get_editor_property('desc')):
 new=custom('return dot(Source,float3(.36,.45,.19))*float3(1.08,1.055,1.01);',{'Source':old},3)
 new.set_editor_property('desc','EX47 optical scatter');prop(new,'EMISSIVE_COLOR');shade_done()
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
ui=u.FbxImportUI()
for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False).items():ui.set_editor_property(k,v)
d=ui.static_mesh_import_data;d.generate_lightmap_u_vs=False;d.auto_generate_collision=False;d.normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
for path in sorted(S.glob('*.fbx')):
 mesh=task(path,F+'/Modules',ui);slots=mesh.static_materials
 for i,slot in enumerate(slots):
  mat=str(slot.get_editor_property('imported_material_slot_name'));slot.material_interface=built[mat];slots[i]=slot
 mesh.static_materials=slots;save(mesh)
print('EX47 SUCCESS')
