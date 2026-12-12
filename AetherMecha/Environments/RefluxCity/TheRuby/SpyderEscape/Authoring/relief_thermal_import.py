from pathlib import Path
import unreal as u
here=Path(__file__).resolve().parent
exec((here/'relief_overrun_import.py').read_text().split('tex=imp(')[0])
mat=make('HeatStruckBone');mat.set_editor_property('two_sided',True)
field={'P':node(u.MaterialExpressionWorldPosition),'F':node(u.MaterialExpressionFresnel,exponent=2.7),'S':node(u.MaterialExpressionCollectionParameter,collection=asset('MPC_LockNineAtmosphere'),parameter_name='FilmSeconds'),'At':node(u.MaterialExpressionScalarParameter,parameter_name='Arrival',use_custom_primitive_data=True,primitive_data_index=0)}
out(color((.12,.078,.047)),'BASE_COLOR');out(scalar(.76),'ROUGHNESS')
out(custom("""float age=max(0.,S*24.-At);float m=.5+.5*sin(dot(P,float3(.23,.18,.35))+1.5*sin(dot(P,float3(-.137,.219,.063))));
float heat=(.43+.57*m)*(.57+.43*F)*(1.-smoothstep(6.+3.*m,18.+5.*m,age));
return lerp(float3(.05,.006,.002),float3(2.9,.93,.21),pow(heat,.93)) + float3(.41,.26,.11)*F*heat;""",field),'EMISSIVE_COLOR')
M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_GEOMETRY_CACHE);save(mat)
for i in range(6):
 for layer,material in [('Bone','M_Rail_HeatStruckBone'),('Ash','M_Rail_Embers')]:
  settings=u.AbcImportSettings();settings.import_type=u.AlembicImportType.GEOMETRY_CACHE
  cc=settings.conversion_settings;cc.preset=u.AbcConversionPreset.CUSTOM;cc.scale=u.Vector(1,1,1);cc.rotation=u.Vector();settings.conversion_settings=cc
  cc=settings.sampling_settings;cc.frame_start=0;cc.frame_end=32;cc.skip_empty=False;settings.sampling_settings=cc
  cc=settings.geometry_cache_settings;cc.flatten_tracks=True;cc.compressed_position_precision=.028;cc.motion_vectors=u.AbcGeometryCacheMotionVectorsImport.CALCULATE_MOTION_VECTORS_DURING_IMPORT;settings.geometry_cache_settings=cc
  obj=imp('GC_LockNine_Fallen'+layer+str(i),'.abc',settings,u.AlembicImportFactory());obj.set_editor_property('materials',[asset(material)]);assert E.save_loaded_asset(obj,False)
print('EX47 SUCCESS')
