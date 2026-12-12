"""Refresh the walking double and the two filmed contact caches without touching the refuge portrait."""
from pathlib import Path
import unreal as u
here=Path(__file__).resolve().parent
exec((here/'relief_overrun_import.py').read_text().split('tex=imp(')[0])
def ingest(name,end,materials):
    op=u.AbcImportSettings();op.import_type=u.AlembicImportType.GEOMETRY_CACHE
    cv=op.conversion_settings;cv.preset=u.AbcConversionPreset.CUSTOM;cv.scale=u.Vector(1,1,1);cv.rotation=u.Vector();op.conversion_settings=cv
    sm=op.sampling_settings;sm.frame_start=0;sm.frame_end=end;sm.skip_empty=False;op.sampling_settings=sm
    gc=op.geometry_cache_settings;gc.flatten_tracks=True;gc.compressed_position_precision=.019
    gc.motion_vectors=u.AbcGeometryCacheMotionVectorsImport.CALCULATE_MOTION_VECTORS_DURING_IMPORT;op.geometry_cache_settings=gc
    cache=imp(name,'.abc',op,u.AlembicImportFactory());cache.set_editor_property('materials',materials)
    assert E.save_loaded_asset(cache,False)
for layer in ('Bionics','Steel','Wire','Plate','Cuirass','Copper','Gum','Seam','AshHair','Fibres','Portrait','Cranium','Mandible','Axial','Tissue','Dermis','Dentition','FluidCanines','Sclera','Liner','MilkIris','Catchlight'):
    name='GC_Revenant_'+layer
    mats=list(asset(name).materials)
    assert mats and all(mats),name
    ingest(name,30,mats)
for layer in ('Hide','Marrow','Alloy','Eyes','Feelers'):
    mats=list(asset('GC_Rail_Purchase'+layer).materials)
    for j in (0,1):ingest('GC_LockNine_CastOff%d'%j+layer,77,mats)
    name='GC_LockNine_Slam'+layer
    ingest(name,72,list(asset(name).materials))
print('EX47 SUCCESS')

