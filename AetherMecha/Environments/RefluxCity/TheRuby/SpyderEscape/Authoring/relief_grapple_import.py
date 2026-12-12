from pathlib import Path
import unreal as u
here=Path(__file__).resolve().parent
exec((here/'relief_overrun_import.py').read_text().split("tex=imp(")[0])
for layer in ('Hide','Marrow','Alloy','Eyes','Feelers'):
    opt=u.AbcImportSettings();opt.import_type=u.AlembicImportType.GEOMETRY_CACHE
    cv=opt.conversion_settings;cv.preset=u.AbcConversionPreset.CUSTOM;cv.scale=u.Vector(1,1,1);cv.rotation=u.Vector();opt.conversion_settings=cv
    sm=opt.sampling_settings;sm.frame_start=0;sm.frame_end=72;sm.skip_empty=False;opt.sampling_settings=sm
    gc=opt.geometry_cache_settings;gc.flatten_tracks=True;gc.compressed_position_precision=.055;gc.motion_vectors=u.AbcGeometryCacheMotionVectorsImport.CALCULATE_MOTION_VECTORS_DURING_IMPORT;opt.geometry_cache_settings=gc
    o=imp('GC_LockNine_Slam'+layer,'.abc',opt,u.AlembicImportFactory())
    o.set_editor_property('materials',list(u.load_asset(dst.rsplit('/',1)[0]+'/Set/GC_Pack_'+layer).materials));assert E.save_loaded_asset(o,False)
print('EX47 SUCCESS')

