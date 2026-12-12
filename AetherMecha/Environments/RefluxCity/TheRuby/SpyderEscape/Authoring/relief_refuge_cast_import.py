from pathlib import Path
import unreal as u
here=Path(__file__).resolve().parent
exec((here/'relief_overrun_import.py').read_text().split('tex=imp(')[0])
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
for who,name in [('Sample2','Wren'),('Sample3','Sera')]:
 prev=asset('SK_Evac_'+who)
 mats={}
 for i in range(25):
  if 18<=i<22:
   mats[i]=asset('M_Rail_'+('BootLeather','BootSole','BootStitch','BootHardware')[i-18]);continue
  n=name+f'_{i:02}';mat=make(n);mat.set_editor_property('two_sided',True)
  uv=node(u.MaterialExpressionTextureCoordinate);rough=.63
  tex=imp('T_'+n,'.png') if i<16 else None
  if tex:
   ts=node(u.MaterialExpressionTextureSample,texture=tex)
   out(ts,'BASE_COLOR')
   if i!=10:
    mat.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED);mat.set_editor_property('opacity_mask_clip_value',.25)
    assert M.connect_material_property(ts,'A',P.MP_OPACITY_MASK)
   if i==5:
    out(custom('return C*G;',{'C':ts,'G':scalar(.38 if name=='Sera' else .11)}),'EMISSIVE_COLOR');rough=.18
  if i==22:
   mat.set_editor_property('blend_mode',u.BlendMode.BLEND_OPAQUE);out(color((.41,.254,.197) if name=='Sera' else (.45,.285,.221)),'BASE_COLOR');rough=.71
  if i==17:
   out(custom('float x=UV.x;float t=UV.y;float h=.5+.5*sin(231*x+3.3*sin(t*6.+x*19.));return float3(.009,.010,.014)+float3(.014,.013,.016)*(h*h+.33*sin(x*69+t*4));',{'UV':uv}),'BASE_COLOR');rough=.35
  if i==16:out(color((.022,.023,.028)),'BASE_COLOR')
  if i in (23,24):
   knit=color((.022,.019,.026) if name=='Sera' else (.145,.011,.026))
   binding=color((.045,.041,.052) if name=='Sera' else (.22,.025,.037))
   out(binding if i==24 else knit,'BASE_COLOR')
  if i in (10,16,23,24):
   nt=node(u.MaterialExpressionTextureSample,texture=asset('T_WatchHD_WeaveN'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
   M.connect_material_expressions(node(u.MaterialExpressionTextureCoordinate,u_tiling=5.,v_tiling=5.),'',nt,'Coordinates')
   out(custom('return normalize(float3(N.xy*.35,N.z));',{'N':nt}),'NORMAL');rough=.59
  if i in (10,12,13,14,15,17):
   tm=node(u.MaterialExpressionCollectionParameter,collection=asset('MPC_LockNineAtmosphere'),parameter_name='FilmSeconds')
   vc=node(u.MaterialExpressionVertexColor)
   code=('float k=C.r*C.r;return k*float3(.75*sin(T*3.6+C.b*4.),.78*cos(T*3.6+C.b*4.),.21*sin(T*5.+C.b));' if i==10 else
    'float k=saturate(1.-UV.y);float g=C.b*4.;return k*k*float3(.93*sin(T*1.31+g-k*1.15)+.22*sin(T*2.31+g*2.-k*2.),.38*sin(T*1.19+g-k),.21*cos(T*1.25+g-k*1.3));' if i==17 else
    'float k=C.g*C.g;return k*float3(.32*sin(T*1.65+C.b),.16*sin(T*1.2+C.b),.19*cos(T*1.62+C.b));')
   out(custom(code,{'C':vc,'UV':uv,'T':tm}),'WORLD_POSITION_OFFSET')
  if i in (7,9):rough=.72
  if i in (12,13,14,15,17):rough=.49
  out(scalar(rough),'ROUGHNESS');out(scalar(.42 if i==5 else .11 if i in (7,9) else .20),'SPECULAR')
  M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_SKELETAL_MESH);M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_MORPH_TARGETS);save(mat);mats[i]=mat
 op=u.FbxImportUI();op.automated_import_should_detect_type=False;op.mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH;op.import_as_skeletal=True;op.import_materials=False;op.import_textures=False;op.import_animations=False;op.create_physics_asset=False;op.skeleton=prev.skeleton
 sd=op.skeletal_mesh_import_data;sd.set_editor_property('import_morph_targets',True);sd.set_editor_property('vertex_color_import_option',u.VertexColorImportOption.REPLACE);sd.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
 ob=imp('SK_Refuge_'+name,'.fbx',op);assert ob.skeleton==prev.skeleton
 slots=ob.materials
 for j,slot in enumerate(slots):
  idx=int(str(slot.material_slot_name).split('_')[-1]);slot.material_interface=mats[idx];slots[j]=slot
 ob.set_editor_property('materials',slots);assert E.save_loaded_asset(ob,False);assert len(ob.get_all_morph_target_names())>=6
print('EX47 SUCCESS')
