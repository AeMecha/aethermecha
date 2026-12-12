from pathlib import Path
import unreal as u
here=Path(__file__).resolve().parent
exec((here/'relief_overrun_import.py').read_text().split('tex=imp(')[0])
op=u.AbcImportSettings();op.import_type=u.AlembicImportType.GEOMETRY_CACHE
cv=op.conversion_settings;cv.preset=u.AbcConversionPreset.CUSTOM;cv.scale=u.Vector(1,1,1);cv.rotation=u.Vector();op.conversion_settings=cv
sm=op.sampling_settings;sm.frame_start=0;sm.frame_end=292;sm.skip_empty=False;op.sampling_settings=sm
settings=op.geometry_cache_settings;settings.flatten_tracks=True;settings.compressed_position_precision=.018
settings.motion_vectors=u.AbcGeometryCacheMotionVectorsImport.CALCULATE_MOTION_VECTORS_DURING_IMPORT;op.geometry_cache_settings=settings
o=imp('GC_InspectionFeelers','.abc',op,u.AlembicImportFactory())
o.set_editor_property('materials',[asset('M_Rail_SensorMercury')]);assert E.save_loaded_asset(o,False)
print('EX47 SUCCESS')
