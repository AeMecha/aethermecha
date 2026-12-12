"""Isolated Lock Nine materials and new screen props. Shared tunnel and chase assets remain reusable."""
from pathlib import Path
import unreal as u
D=Path(__file__).resolve().parents[1]/'Source/Relief';dst='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief';st='/Game/AetherMecha/Cinematics/RefluxCity/SpyderTunnel/Set/M_Stalker_'
E=u.EditorAssetLibrary;M=u.MaterialEditingLibrary;T=u.AssetToolsHelpers.get_asset_tools();P=u.MaterialProperty
def asset(n):return u.load_asset(dst+'/'+n)
def imp(n,ext,opt=None,factory=None):
 t=u.AssetImportTask();t.filename=str(D/(n+ext));t.destination_name=n;t.destination_path=dst;t.automated=t.save=t.replace_existing=True
 if opt:t.options=opt
 if factory:t.factory=factory
 T.import_asset_tasks([t]);o=asset(n);assert o,n;return o
def make(n):
 name='M_Rail_'+n
 m=asset(name) if E.does_asset_exist(dst+'/'+name) else T.create_asset(name,dst,u.Material,u.MaterialFactoryNew());M.delete_all_material_expressions(m);return m
def node(cl,**kw):
 o=M.create_material_expression(mat,cl)
 for k,v in kw.items():o.set_editor_property(k,v)
 return o
def scalar(v):return node(u.MaterialExpressionConstant,r=v)
def color(vals):return node(u.MaterialExpressionConstant3Vector,constant=u.LinearColor(*vals,1))
def out(expr,p):assert M.connect_material_property(expr,'',getattr(P,'MP_'+p))
def custom(code,pins,count=3):
 args=[]
 for n in pins:
  p=u.CustomInput();p.set_editor_property("input_name",n);args.append(p)
 expr=node(u.MaterialExpressionCustom,code=code,inputs=args,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(count)))
 for n,v in pins.items():M.connect_material_expressions(v,'',expr,n)
 return expr
def save(m):M.recompile_material(m);assert E.save_loaded_asset(m,False)
tex=imp('T_Rail_Cranium','.png');normal=imp('T_Rail_CraniumN','.png');normal.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP);normal.set_editor_property('srgb',False);E.save_loaded_asset(normal,False)
mat=make('WeatheredBone');uv=node(u.MaterialExpressionTextureCoordinate,u_tiling=1.6,v_tiling=1.6);d=node(u.MaterialExpressionTextureSample,texture=tex);n=node(u.MaterialExpressionTextureSample,texture=normal,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
for s in (d,n):M.connect_material_expressions(uv,'',s,'Coordinates')
out(custom('return C.rgb*.53;',{'C':d}),'BASE_COLOR');out(n,'NORMAL');out(custom('return saturate(.23+.8*C.r);',{'C':d},1),'ROUGHNESS');out(scalar(.105),'METALLIC');save(mat)
mat=make('WetMaroon');uv=node(u.MaterialExpressionTextureCoordinate,u_tiling=2.75,v_tiling=2.75);grain=node(u.MaterialExpressionTextureSample,texture=tex);n=node(u.MaterialExpressionTextureSample,texture=normal,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
for e in (grain,n):M.connect_material_expressions(uv,'',e,'Coordinates')
out(custom('return float3(.029,.0048,.006)*(.38+G.r*1.45);',{'G':grain}),'BASE_COLOR');out(n,'NORMAL');out(custom('return .36+G.r*.37;',{'G':grain},1),'ROUGHNESS');out(scalar(.16),'SPECULAR');M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_GEOMETRY_CACHE);save(mat)
for name,base,em,rough,metal in [('Bone',(.38,.24,.12),(1.1,.32,.055),.35,.27),('Hull',(.040,.022,.015),(.17,.026,.003),.65,.30),('Embers',(.56,.10,.009),(5.9,1.06,.063),.80,.02),('Dust',(.12,.091,.068),(.066,.042,.027),.91,0.)]:
 mat=make(name);out(color(base),'BASE_COLOR');out(color(em),'EMISSIVE_COLOR');out(scalar(rough),'ROUGHNESS');out(scalar(metal),'METALLIC');M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_GEOMETRY_CACHE);save(mat)
for name in ['Flame','Soot','Gas','Flash']:
 mat=make(name);mat.set_editor_property('two_sided',True);mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT if name in ['Soot','Gas'] else u.BlendMode.BLEND_ADDITIVE);mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
 uv=node(u.MaterialExpressionTextureCoordinate);time=node(u.MaterialExpressionTime)
 noise="""float2 p=(UV-.5)*2.;float2 x=p*3.+float2(.0,S*.65);float fb=0.,w=.55;
for(int i=0;i<4;i++){float2 q=floor(x),h=frac(x);h=h*h*(3.-2.*h);float4 z=frac(sin(dot(q,float2(127.1,311.7))+float4(0.,127.1,311.7,438.8))*43758.5453);fb+=w*lerp(lerp(z.x,z.y,h.x),lerp(z.z,z.w,h.x),h.y);x=x*2.09+8.4;w*=.50;}
"""
 pins={'UV':uv,'S':time}
 if name=='Flash':
  out(custom(noise+"""float a=atan2(p.y,p.x),r=length(p);float petal=pow(.5+.5*cos(5.*a+4.*fb),4.);float h=exp(-r*r*lerp(30.,7.,petal))*(1.-smoothstep(.64,.99,r));return h*lerp(float3(2.4,.26,.018),float3(8.,4.2,1.4),exp(-8.*r));""",pins),'EMISSIVE_COLOR');out(scalar(1.),'OPACITY')
 elif name=='Flame':
  out(custom(noise+"""p.x+=.43*(fb-.5);float d=1.-length(float2(p.x*(1.12+.37*p.y),p.y));float h=smoothstep(.39,.84,d*.69+fb*.59);return h*h*lerp(float3(3.1,.22,.009),float3(6.,2.3,.17),h*h);""",pins),'EMISSIVE_COLOR');out(scalar(1.),'OPACITY')
 else:
  out(color((.065,.047,.038) if name=='Soot' else (.22,.23,.24)),'EMISSIVE_COLOR')
  out(custom(noise+'float mask=saturate(1.-dot(p,p));return mask*mask*smoothstep(.16,.77,fb)*'+('.76;' if name=='Soot' else '.30;'),pins,1),'OPACITY')
 save(mat)
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
op=u.FbxImportUI();op.automated_import_should_detect_type=False;op.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;op.import_as_skeletal=False;op.import_materials=False;op.import_textures=False;op.static_mesh_import_data.combine_meshes=True;op.static_mesh_import_data.auto_generate_collision=False
for n in ['SM_Rail_Carbine','SM_Rail_Rotor','SM_Rail_CranialLattice']:
 obj=imp(n,'.fbx',op)
 for i,sl in enumerate(obj.static_materials):
  k=str(sl.material_slot_name);m=u.load_asset(st+'Ferrule') if k=='Ferrule' else asset('M_Arc_'+('Dormant' if k=='Glass' else k));assert m,k;obj.set_material(i,m)
 E.save_loaded_asset(obj,False)
for n in ('Bone','Hull','Embers','Dust'):
 opt=u.AbcImportSettings();opt.import_type=u.AlembicImportType.GEOMETRY_CACHE;cv=opt.conversion_settings;cv.preset=u.AbcConversionPreset.CUSTOM;cv.scale=u.Vector(1,1,1);cv.rotation=u.Vector();opt.conversion_settings=cv
 sm=opt.sampling_settings;sm.frame_start=0;sm.frame_end=60;sm.skip_empty=False;opt.sampling_settings=sm
 gc=opt.geometry_cache_settings;gc.flatten_tracks=True;gc.compressed_position_precision=.05;gc.motion_vectors=u.AbcGeometryCacheMotionVectorsImport.CALCULATE_MOTION_VECTORS_DURING_IMPORT;opt.geometry_cache_settings=gc
 o=imp('GC_Arc_'+n,'.abc',opt,u.AlembicImportFactory());o.set_editor_property('materials',[asset('M_Rail_'+n)]);E.save_loaded_asset(o,False)
print('EX47 SUCCESS')

