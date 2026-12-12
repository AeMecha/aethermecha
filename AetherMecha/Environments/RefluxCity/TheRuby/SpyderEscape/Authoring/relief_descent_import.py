"""Import the five wall performances, the photographed prop surfaces and the sealed field hull."""
from pathlib import Path
import unreal as u
D=Path(__file__).resolve().parents[1]/'Source/Relief';dst='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief'
exec((Path(__file__).parent/'relief_overrun_import.py').read_text().split("tex=imp(")[0])
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
op=u.FbxImportUI();op.automated_import_should_detect_type=False;op.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;op.import_as_skeletal=False;op.import_materials=False;op.import_textures=False;op.static_mesh_import_data.combine_meshes=True;op.static_mesh_import_data.auto_generate_collision=False;op.static_mesh_import_data.normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
import os
if not os.getenv('CLIMB_ONLY'):
 mat=make('Issued')
 for nm in ['Color','Normal','ORM']:
  tex=imp('T_Rail_Issued'+nm,'.png')
  if nm!='Color':
   tex.srgb=False;tex.compression_settings=u.TextureCompressionSettings.TC_NORMALMAP if nm=='Normal' else u.TextureCompressionSettings.TC_MASKS
   if nm=='Normal':tex.flip_green_channel=True
   E.save_loaded_asset(tex,False)
  sample=node(u.MaterialExpressionTextureSample,texture=tex,sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+{'Color':'COLOR','Normal':'NORMAL','ORM':'MASKS'}[nm]))
  for chan,prop in {'Color':[('RGB','BASE_COLOR')],'Normal':[('RGB','NORMAL')],'ORM':[('R','AMBIENT_OCCLUSION'),('G','ROUGHNESS'),('B','METALLIC')]}[nm]:
   assert M.connect_material_property(sample,chan,getattr(P,'MP_'+prop))
 save(mat)
 mesh=imp('SM_Rail_Issued','.fbx',op);mesh.set_material(0,mat);E.save_loaded_asset(mesh,False)
 original=asset('SM_Line_WatchHull')
 registry={str(sl.material_slot_name).split('.')[0]:sl.material_interface for sl in original.static_materials}
 for nm in ('SealedHull','ArmSupport'):
  mesh=imp('SM_Line_'+nm,'.fbx',op)
  for j,sl in enumerate(mesh.static_materials):
   key=str(sl.material_slot_name).split('.')[0];m=registry.get(key) or asset('M_Arc_'+('Alloy' if key=='Steel' else 'Graphite'));assert m,key;mesh.set_material(j,m)
  E.save_loaded_asset(mesh,False)
for layer in ('Hide','Marrow','Alloy','Eyes','Feelers'):
 opt=u.AbcImportSettings();opt.import_type=u.AlembicImportType.GEOMETRY_CACHE
 cv=opt.conversion_settings;cv.preset=u.AbcConversionPreset.CUSTOM;cv.scale=u.Vector(1,1,1);cv.rotation=u.Vector();opt.conversion_settings=cv
 sm=opt.sampling_settings;sm.frame_start=0;sm.frame_end=198;sm.skip_empty=False;opt.sampling_settings=sm
 gc=opt.geometry_cache_settings;gc.flatten_tracks=True;gc.compressed_position_precision=.035;gc.motion_vectors=u.AbcGeometryCacheMotionVectorsImport.CALCULATE_MOTION_VECTORS_DURING_IMPORT;opt.geometry_cache_settings=gc
 ob=imp('GC_RailClimb_'+layer,'.abc',opt,u.AlembicImportFactory());ground=u.load_asset(dst.rsplit('/',1)[0]+'/Set/GC_Pack_'+layer)
 ob.set_editor_property('materials',list(ground.materials));E.save_loaded_asset(ob,False)
 print('WALL',layer,ob.get_name())
print('EX47 SUCCESS')
