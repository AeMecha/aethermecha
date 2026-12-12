"""Native impact, low-water and wet-glass materials and caches."""
from pathlib import Path
import unreal as u
here=Path(__file__).resolve().parent
exec((here/'relief_overrun_import.py').read_text().split('tex=imp(')[0])
for name,base,em,metal,rough in [('PressureRed',(.134,.0015,.004),(.068,.0009,.0023),.0,.28),('PressureCrest',(.019,.030,.036),(.002,.004,.006),.18,.17)]:
 mat=make(name);mat.set_editor_property('two_sided',True);out(color(base),'BASE_COLOR');out(scalar(metal),'METALLIC');out(scalar(rough),'ROUGHNESS')
 out(custom('return C*(.45+1.85*F);',{'C':color(em),'F':node(u.MaterialExpressionFresnel,exponent=2.6)}),'EMISSIVE_COLOR');M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_GEOMETRY_CACHE)
 if name=='PressureCrest':
  mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);mat.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
  out(scalar(.48),'OPACITY')
 save(mat)
mat=make('PressureMist');mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
fr=node(u.MaterialExpressionFresnel,exponent=1.);out(color((.144,.0024,.0046)),'EMISSIVE_COLOR')
out(custom('return .135*pow(saturate(1.-F),2.4);',{'F':fr},1),'OPACITY');M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_GEOMETRY_CACHE);save(mat)
mat=make('RefugePuddle');mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);mat.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING);mat.set_editor_property('screen_space_reflections',True)
uv=node(u.MaterialExpressionTextureCoordinate)
out(custom('float2 p=UV*2.-1.;return .72*smoothstep(0.,.18,.89-length(p)+.06*sin(14.*p.x+2.*p.y)+.04*sin(18.*p.y-3.*p.x));',{'UV':uv},1),'OPACITY')
out(color((.018,.028,.030)),'BASE_COLOR');out(custom('return .22+.085*sin(U.x*93.+sin(U.y*42.))*.5+.022*sin(39.*U.y);',{'U':uv},1),'ROUGHNESS');out(scalar(.19),'METALLIC');save(mat)
for name,end,material in [('GC_LockNine_ImpactMist',28,'M_Rail_PressureMist'),('GC_LockNine_ImpactSpray',28,'M_Rail_PressureRed'),('GC_UnitTwo_SecondSensor',89,'M_Rail_SensorMercury'),('GC_LockNine_ShutterRipple',38,'M_Rail_PressureCrest')]:
 settings=u.AbcImportSettings()
 settings.import_type=u.AlembicImportType.GEOMETRY_CACHE
 conversion=settings.conversion_settings
 conversion.preset=u.AbcConversionPreset.CUSTOM
 conversion.scale=u.Vector(1,1,1)
 conversion.rotation=u.Vector()
 settings.conversion_settings=conversion
 samples=settings.sampling_settings
 samples.frame_start=0
 samples.frame_end=end
 samples.skip_empty=False
 settings.sampling_settings=samples
 cache_settings=settings.geometry_cache_settings
 cache_settings.flatten_tracks=True
 cache_settings.compressed_position_precision=.028
 cache_settings.motion_vectors=u.AbcGeometryCacheMotionVectorsImport.CALCULATE_MOTION_VECTORS_DURING_IMPORT
 settings.geometry_cache_settings=cache_settings
 cache=imp(name,'.abc',settings,u.AlembicImportFactory())
 cache.set_editor_property('materials',[asset(material)])
 assert E.save_loaded_asset(cache,False)
print('EX47 SUCCESS')
