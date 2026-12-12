import unreal as u
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'Source/Relief';dst='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief'
E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools()
for take in ('Purchase','Recovery'):
 import os
 if os.getenv('RAIL_CONTACT_TAKE',take)!=take:continue
 for n in ('Hide','Marrow','Alloy','Eyes','Feelers'):
  name='GC_Rail_'+take+n;op=u.AbcImportSettings();op.import_type=u.AlembicImportType.GEOMETRY_CACHE;cv=op.conversion_settings;cv.preset=u.AbcConversionPreset.CUSTOM;cv.scale=u.Vector(1,1,1);cv.rotation=u.Vector();op.conversion_settings=cv
  sm=op.sampling_settings;sm.frame_start=0;sm.frame_end=78 if take=='Purchase' else 73;sm.skip_empty=False;op.sampling_settings=sm
  gc=op.geometry_cache_settings;gc.flatten_tracks=True;gc.compressed_position_precision=.032;gc.motion_vectors=u.AbcGeometryCacheMotionVectorsImport.CALCULATE_MOTION_VECTORS_DURING_IMPORT;op.geometry_cache_settings=gc
  t=u.AssetImportTask();t.filename=str(D/(name+'.abc'));t.destination_path=dst;t.destination_name=name;t.automated=t.replace_existing=t.save=True;t.options=op;t.factory=u.AlembicImportFactory();T.import_asset_tasks([t])
  mesh=u.load_asset(dst+'/'+name);assert mesh;mesh.set_editor_property('materials',[u.load_asset(dst.rsplit('/',1)[0]+'/Set/M_Pursuit_'+n)]);assert E.save_loaded_asset(mesh,False)
print('EX47 SUCCESS')
