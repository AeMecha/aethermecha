"""Author the ion light layers, milled metal finishes and an independently keyable native charge collection."""
import unreal as u
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'Source/Relief';dst='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief';E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools();M=u.MaterialEditingLibrary;P=u.MaterialProperty
def get(n,cl,fac):return E.load_asset(dst+'/'+n) if E.does_asset_exist(dst+'/'+n) else T.create_asset(n,dst,cl,fac)
def imp(n,f,opts=None):
 t=u.AssetImportTask();t.filename=str(D/(n+f));t.destination_name=n;t.destination_path=dst;t.replace_existing=t.automated=t.save=True
 if opts:t.options=opts
 T.import_asset_tasks([t]);o=E.load_asset(dst+'/'+n);assert o;return o
finish=imp('T_Arc_MillFinish','.png');finish.set_editor_property('srgb',False);E.save_loaded_asset(finish,False);plate=imp('T_Arc_FoundryPlate','.png')
mpc=get('MPC_LockNinePlasma',u.MaterialParameterCollection,u.MaterialParameterCollectionFactoryNew());params=list(mpc.get_editor_property('scalar_parameters'))
for n in ('Excitation','Discharge','Seconds'):
 if not any(str(p.get_editor_property('parameter_name'))==n for p in params):
  p=u.CollectionScalarParameter();p.set_editor_property('parameter_name',n);p.set_editor_property('default_value',0.);params.append(p)
mpc.set_editor_property('scalar_parameters',params);E.save_loaded_asset(mpc,False)
made={}
for name in ['Graphite','Carbon','Copper','Alloy','Stamp','Charge','Lens','Dormant','Core','Halo','Thread','Vapor','Iris','Blank']:
 mat=get('M_Arc_'+name,u.Material,u.MaterialFactoryNew());M.delete_all_material_expressions(mat)
 def node(cls,**kv):
  o=M.create_material_expression(mat,cls)
  for k,v in kv.items():o.set_editor_property(k,v)
  return o
 def cn(v):return node(u.MaterialExpressionConstant,r=v)
 def col(v):return node(u.MaterialExpressionConstant3Vector,constant=u.LinearColor(*v,1))
 def exp(src,args,dim=3):
  pins=[]
  for k in args:
   p=u.CustomInput();p.set_editor_property('input_name',k);pins.append(p)
  n=node(u.MaterialExpressionCustom,code=src,inputs=pins,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(dim)))
  for k,o in args.items():assert M.connect_material_expressions(o,'',n,k)
  return n
 def out(n,prop):assert M.connect_material_property(n,'',getattr(P,'MP_'+prop))
 def param(n):return node(u.MaterialExpressionCollectionParameter,collection=mpc,parameter_name=n)
 uv=node(u.MaterialExpressionTextureCoordinate);args={'UV':uv}
 if name in ('Stamp','Lens','Charge'):mat.set_editor_property('two_sided',True)
 if name in ('Graphite','Carbon','Copper','Alloy','Stamp'):
  tex=node(u.MaterialExpressionTextureSample,texture=finish,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR);scaled=exp('return UV*float2(1.65,2.8);',args,2);M.connect_material_expressions(scaled,'',tex,'Coordinates')
  metal,cold={'Graphite':(.78,(.079,.094,.109)),'Carbon':(.56,(.028,.038,.046)),'Copper':(.84,(.38,.162,.066)),'Alloy':(.88,(.30,.34,.36)),'Stamp':(.64,(.19,.20,.18))}[name]
  if name=='Stamp':base=node(u.MaterialExpressionTextureSample,texture=plate)
  else:base=exp('return C*(.52+.88*F.r)+float3(.10,.125,.13)*F.b;',{'C':col(cold),'F':tex})
  out(base,'BASE_COLOR');out(cn(metal),'METALLIC');out(exp('return saturate(.19+.60*F.g-.08*F.b);',{'F':tex},1),'ROUGHNESS')
  out(exp('float h=(F.r*.08-F.b*.13);return normalize(float3(clamp(-ddx(h),-.14,.14),clamp(-ddy(h),-.14,.14),1));',{'F':tex}),'NORMAL')
 elif name in ('Charge','Lens','Dormant'):
  out(col((.022,.036,.048)),'BASE_COLOR');out(cn(.62 if name=='Lens' else .41),'METALLIC');out(cn(.13 if name=='Lens' else .29),'ROUGHNESS')
  if name!='Dormant':
   args.update(Q=param('Excitation'),F=param('Discharge'),S=param('Seconds'))
   if name=='Lens':
    out(exp("""float r=saturate(UV.y);float a=6.283185*UV.x;float ring=pow(.5+.5*cos(22.*r-6.*Q+sin(3.*a+S)*.8),6.);float iris=pow(saturate(1.-r),1.7);float threads=pow(.5+.5*cos(9.*a+9.*r-2.6*S),7.);float power=Q*Q;
return (float3(.027,.003,.001)+power*(float3(1.03,.107,.008)*(.15+ring+threads*.7)+float3(1.53,.63,.035)*iris*(2.+5.*Q))+F*float3(8.,3.5,.13));""",args),'EMISSIVE_COLOR')
   else:out(exp("""float gate=smoothstep(.04,.77,Q-0.28*frac(1.7*UV.y));float packet=pow(.5+.5*cos(17.*UV.y-S*(5.+11.*Q)),6.);
float3 heat=lerp(float3(.82,.035,.003),float3(1.25,.55,.025),Q*Q);return heat*(.008+gate*(1.5+5.2*packet)+5.4*F);""",args),'EMISSIVE_COLOR')
 elif name=='Blank':
  mat.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE);mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT);out(col((0,0,0)),'EMISSIVE_COLOR');out(cn(0.),'OPACITY')
 elif name=='Iris':
  mat.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE);mat.set_editor_property('two_sided',True);mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
  args.update(S=param('Seconds'),Q=param('Excitation'),F=param('Discharge'))
  out(exp("""float2 p=2.*UV-1.;float r=length(p);float a=atan2(p.y,p.x);float edge=1.-smoothstep(.88,.995,r);
float k=smoothstep(0.,.9,Q);float filament=pow(.5+.5*cos(6.*a+17.*r+1.4*sin(3.*a+5.*r+2.*S)-5.*S),9.);
float annulus=pow(.5+.5*cos(26.*r+1.8*sin(a*3.-2.*S)-3.*S),7.);float center=exp(-r*r*lerp(35.,7.,k));
return edge*(k*k*(float3(1.95,.19,.008)*(1.6*filament+1.4*annulus)+float3(9.,3.87,.14)*center)+F*float3(10.,5.3,.44)*(.30+center));""",args),'EMISSIVE_COLOR');out(cn(1.),'OPACITY')
 elif name=='Vapor':
  mat.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE);mat.set_editor_property('two_sided',True);mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
  args.update(S=param('Seconds'))
  out(exp("""float2 q=(UV-.5)*2.;float2 x=q*3.+float2(0.,S*.27);float shape=0.,weight=.56;
for(int j=0;j<4;j++){float2 i=floor(x),f=frac(x);f=f*f*(3.-2.*f);
float4 g=frac(sin(float4(dot(i,float2(127.1,311.7)),dot(i+float2(1,0),float2(127.1,311.7)),dot(i+float2(0,1),float2(127.1,311.7)),dot(i+1.,float2(127.1,311.7))))*43758.5453);
shape+=weight*lerp(lerp(g.x,g.y,f.x),lerp(g.z,g.w,f.x),f.y);x=x*2.08+float2(3.7,2.1);weight*=.5;}
float w=saturate(1.-dot(q,q));float mist=smoothstep(.19,.86,shape)*w*w;
return float3(.72,.215,.057)*mist*.72;""",args),'EMISSIVE_COLOR');out(cn(1.),'OPACITY')
 else:
  mat.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE);mat.set_editor_property('two_sided',True);mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
  args.update(S=param('Seconds'),F=param('Discharge'),N=node(u.MaterialExpressionPixelNormalWS),V=node(u.MaterialExpressionCameraVectorWS))
  common="""float across=saturate(abs(dot(normalize(N),normalize(V))));float angle=6.283185*UV.x;float s=UV.y;
float curl=angle*3.+20.*s-7.*S+.84*sin(13.*s+2.*S);float flow=.5+.5*cos(37.*s-14.*S+.7*sin(angle*2.+S*3.));float grit=.5+.5*cos(89.*s-24.*S+1.3*sin(44.*s+angle));float edge=smoothstep(0.,.035,s)*(1.-smoothstep(.965,1.,s));"""
  code={'Core':'return F*edge*pow(across,.54)*(.71+.34*flow+.12*grit)*float3(10.5,4.15,.12);','Halo':'return F*edge*pow(across,2.2)*(.13+.29*flow+.17*pow(.5+.5*cos(curl),6.))*float3(4.4,.19,.012);','Thread':'float strand=pow(.5+.5*cos(curl),22.);return F*edge*across*strand*(.45+.7*grit)*lerp(float3(3.9,.045,.008),float3(3.2,.76,.018),flow);'}[name]
  out(exp(common+code,args),'EMISSIVE_COLOR');out(cn(1.),'OPACITY')
 M.recompile_material(mat);E.save_loaded_asset(mat,False);made[name]=mat
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
op=u.FbxImportUI();op.automated_import_should_detect_type=False;op.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;op.import_as_skeletal=False;op.import_materials=False;op.import_textures=False;sd=op.static_mesh_import_data;sd.combine_meshes=True;sd.auto_generate_collision=False;sd.generate_lightmap_u_vs=False;sd.normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
for n in ('SM_Line_ArcForearm','SM_Line_IonColumn'):
 o=imp(n,'.fbx',op)
 for i,sl in enumerate(o.static_materials):o.set_material(i,made[str(sl.material_slot_name)])
 E.save_loaded_asset(o,False)
print('EX47 SUCCESS')

