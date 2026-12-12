from pathlib import Path
import unreal as u
here=Path(__file__).resolve().parent
exec((here/'relief_overrun_import.py').read_text().split("tex=imp(")[0])
for name,material in [('Metal','M_Line_Gunmetal'),('Grit','M_Line_Gunmetal')]:
    opt=u.AbcImportSettings();opt.import_type=u.AlembicImportType.GEOMETRY_CACHE
    cv=opt.conversion_settings;cv.preset=u.AbcConversionPreset.CUSTOM;cv.scale=u.Vector(1,1,1);cv.rotation=u.Vector();opt.conversion_settings=cv
    sm=opt.sampling_settings;sm.frame_start=0;sm.frame_end=39;sm.skip_empty=False;opt.sampling_settings=sm
    gc=opt.geometry_cache_settings;gc.flatten_tracks=True;gc.compressed_position_precision=.032;gc.motion_vectors=u.AbcGeometryCacheMotionVectorsImport.CALCULATE_MOTION_VECTORS_DURING_IMPORT;opt.geometry_cache_settings=gc
    o=imp('GC_LockNine_Deck'+name,'.abc',opt,u.AlembicImportFactory());mat=u.load_asset(dst+'/'+material);assert mat
    o.set_editor_property('materials',[mat]);assert E.save_loaded_asset(o,False)
print('EX47 SUCCESS')
