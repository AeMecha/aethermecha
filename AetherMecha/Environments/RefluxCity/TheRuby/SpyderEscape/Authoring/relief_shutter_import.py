from pathlib import Path
import unreal as u
here=Path(__file__).resolve().parent
exec((here/'relief_overrun_import.py').read_text().split('tex=imp(')[0])
for name,c,r,m in [('BootLeather',(.034,.021,.016),.65,.018),('BootSole',(.012,.014,.015),.79,.01),('BootStitch',(.092,.053,.032),.77,0),('BootHardware',(.096,.097,.096),.38,.81)]:
 mat=make(name);grain=node(u.MaterialExpressionTextureSample,texture=asset('T_WatchHD_WeaveFinish'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
 uv=node(u.MaterialExpressionTextureCoordinate,u_tiling=1.5,v_tiling=1.5);M.connect_material_expressions(uv,'',grain,'Coordinates')
 out(custom('return C*(.45+.82*T.r);',{'C':color(c),'T':grain}),'BASE_COLOR')
 out(custom('return clamp(R+(.5-T.g)*.34,.25,.92);',{'R':scalar(r),'T':grain},1),'ROUGHNESS')
 nt=node(u.MaterialExpressionTextureSample,texture=asset('T_WatchHD_WeaveN'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL);M.connect_material_expressions(uv,'',nt,'Coordinates')
 out(custom('return normalize(float3(N.xy*.49,N.z));',{'N':nt}),'NORMAL');out(scalar(.21 if m<.1 else .43),'SPECULAR');out(scalar(m),'METALLIC');M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_SKELETAL_MESH);save(mat)
prev=asset('SK_Evac_Sample3')
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
op=u.FbxImportUI();op.automated_import_should_detect_type=False;op.mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH;op.import_as_skeletal=True;op.import_materials=False;op.import_textures=False;op.import_animations=False;op.create_physics_asset=False;op.skeleton=prev.skeleton
sd=op.skeletal_mesh_import_data;sd.set_editor_property('import_morph_targets',True);sd.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
new=imp('SK_ShutterResident','.fbx',op);assert new.skeleton==prev.skeleton
slots=new.materials
for ix,m in enumerate(slots):
 key=str(m.material_slot_name)
 if key.startswith('Boot'):m.material_interface=asset('M_Rail_'+key)
 else:
  # The earlier evacuation mesh assigned the five wardrobe materials in FBX section order.
  original_sections=('Portrait','Wardrobe','Webbing','Nickel','Signal')
  m.material_interface=prev.materials[original_sections.index(key)].material_interface
 assert m.material_interface,key
 slots[ix]=m
new.set_editor_property('materials',slots);assert E.save_loaded_asset(new,False)
assert len(new.get_all_morph_target_names())>=6 and len(slots)==9,(new.get_all_morph_target_names(),len(slots))
print('EX47 SUCCESS')
