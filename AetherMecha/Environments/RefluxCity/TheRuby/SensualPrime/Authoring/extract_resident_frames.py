import unreal as u
E=u.EditorAssetLibrary
for name,path in [('Bram','/Game/AetherMecha/Characters/TheRuby/AnimeCast/SK_Ruby_Bram')]:
 a=E.load_asset(path);t=u.AssetExportTask();t.object=a;t.filename='/tmp/rubyprime/'+name+'.fbx';t.automated=True;t.prompt=False;t.replace_identical=True;t.exporter=u.SkeletalMeshExporterFBX();o=u.FbxExportOption();o.level_of_detail=False;t.options=o
 assert u.Exporter.run_asset_export_task(t)
