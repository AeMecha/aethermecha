"""Import the breakaway canopy, the jet performances and native pickup takes for both levels."""
from pathlib import Path
import json,gzip,unreal as u
here=Path(__file__).resolve().parent
exec((here/'relief_overrun_import.py').read_text().split('tex=imp(')[0])
mat=make('RemovedPane');mat.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED);out(scalar(0.),'OPACITY_MASK');save(mat)
for name,base,tint,opacity,glance in [('Jet',(.10,.13,.14),(.20,.31,.36),.22,.72),('Spray',(.26,.32,.34),(.42,.58,.65),.20,.70),('Wake',(.12,.19,.21),(.22,.32,.34),.08,.55)]:
 mat=make('Flood'+name);mat.set_editor_property('two_sided',True);mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
 mat.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
 f=node(u.MaterialExpressionFresnel,exponent=2.6);out(color(base),'BASE_COLOR');out(scalar(.09),'ROUGHNESS');out(scalar(.82),'SPECULAR')
 out(custom('return T*(.025+F*.71);',{'T':color(tint),'F':f}),'EMISSIVE_COLOR')
 out(custom('return B+F*K;',{'B':scalar(opacity),'K':scalar(glance),'F':f},1),'OPACITY')
 M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_GEOMETRY_CACHE);save(mat)
mat=make('SensorMercury');out(color((.44,.32,.28)),'BASE_COLOR');out(scalar(.88),'METALLIC');out(scalar(.19),'ROUGHNESS')
out(custom('return float3(.42,.29,.26)*(.05+.78*F);',{'F':node(u.MaterialExpressionFresnel,exponent=2.2)}),'EMISSIVE_COLOR');M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_GEOMETRY_CACHE);save(mat)
orig=asset('SM_Line_SealedHull')
original={str(s.material_slot_name):s.material_interface for s in orig.static_materials}
panekey=next(k for k in original if k.split('.')[0]=='Windshield');print('REFERENCE GLASS',panekey,original[panekey].get_name())
matched={'GlassInner':original[next(k for k in original if k.split('.')[0]=='GlassInner')],'Windshield':original[panekey],'Silver':asset('M_Rail_CanopySilver'),'Recess':asset('M_Rail_CanopyRecess'),'Clamp':asset('M_Arc_Alloy'),'Pipe':asset('M_Rail_OxideBlack')}
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
op=u.FbxImportUI();op.automated_import_should_detect_type=False;op.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;op.import_as_skeletal=False;op.import_materials=False;op.import_textures=False;op.static_mesh_import_data.combine_meshes=True;op.static_mesh_import_data.auto_generate_collision=False
for name in ('SM_UnitTwo_IntactPane','SM_UnitTwo_OpenPane','SM_UnitTwo_BrokenEdge','SM_UnitTwo_LaminateChip','SM_LockNine_TornMain'):
 o=imp(name,'.fbx',op)
 for i,x in enumerate(o.static_materials):
  m=matched[str(x.material_slot_name).split('.')[0]];assert m;o.set_material(i,m)
 assert E.save_loaded_asset(o,False)
for name,end,material in [('GC_BurstMain_Curtain',48,'M_Rail_FloodJet'),('GC_BurstMain_Drops',48,'M_Rail_FloodSpray'),('GC_BurstMain_Rings',48,'M_Rail_FloodWake'),('GC_UnitTwo_ThroughGlass',89,'M_Rail_SensorMercury')]+[('GC_VisorLunge_'+k,96,'../Set/M_Pursuit_'+k) for k in ('Hide','Marrow','Alloy','Eyes','Feelers')]:
 op=u.AbcImportSettings();op.import_type=u.AlembicImportType.GEOMETRY_CACHE;cv=op.conversion_settings;cv.preset=u.AbcConversionPreset.CUSTOM;cv.scale=u.Vector(1,1,1);cv.rotation=u.Vector();op.conversion_settings=cv
 sm=op.sampling_settings;sm.frame_start=0;sm.frame_end=end;sm.skip_empty=False;op.sampling_settings=sm
 settings=op.geometry_cache_settings;settings.flatten_tracks=True;settings.compressed_position_precision=.028;settings.motion_vectors=u.AbcGeometryCacheMotionVectorsImport.CALCULATE_MOTION_VECTORS_DURING_IMPORT;op.geometry_cache_settings=settings
 o=imp(name,'.abc',op,u.AlembicImportFactory());m=u.load_asset(dst.rsplit('/',1)[0]+'/'+material[3:]) if material.startswith('../') else asset(material);assert m,material
 o.set_editor_property('materials',[m]);assert E.save_loaded_asset(o,False)
exec((here/'relief_exchange_takes.py').read_text())
