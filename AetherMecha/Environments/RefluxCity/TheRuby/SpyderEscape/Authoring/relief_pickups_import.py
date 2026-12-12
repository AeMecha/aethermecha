"""Import the open helmet and replace the battle's locale-specific audio stems."""
import unreal as u
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'Source/Relief';dst='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief';base=dst.rsplit('/',1)[0]
T=u.AssetToolsHelpers.get_asset_tools();E=u.EditorAssetLibrary
def imp(f,n,options=None):
 task=u.AssetImportTask();task.filename=str(f);task.destination_name=n;task.destination_path=dst;task.automated=task.replace_existing=task.save=True
 if options:task.options=options
 T.import_asset_tasks([task]);a=u.load_asset(dst+'/'+n);assert a;return a
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
op=u.FbxImportUI();op.automated_import_should_detect_type=False;op.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH;op.import_as_skeletal=False;op.import_materials=False;op.import_textures=False;sd=op.static_mesh_import_data;sd.combine_meshes=True;sd.auto_generate_collision=False;sd.generate_lightmap_u_vs=False;sd.normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
n='SM_Line_OpenHelmet';a=imp(D/(n+'.fbx'),n,op)
for i,m in enumerate(a.static_materials):
 k=str(m.material_slot_name);mat=dst+'/M_Line_'+k if k in ('Gunmetal','WatchRed') else base+'/Set/M_Runner_'+('Iron' if k in ('Steel','Iron') else 'Seal')
 a.set_material(i,u.load_asset(mat))
assert E.save_loaded_asset(a,False)
for k in ['Score','Watch','Pack','Exchange','Panic','Fire','Command','LeadIn']:
 a=imp(D/(k+'.wav'),'SW_Line_'+k);a.set_editor_property('loading_behavior',u.SoundWaveLoadingBehavior.FORCE_INLINE);a.set_sound_asset_compression_type(u.SoundAssetCompressionType.PCM);assert E.save_loaded_asset(a,False)
print('EX47 SUCCESS')

