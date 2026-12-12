from pathlib import Path
import sys,json,unreal as u
D=Path(__file__).resolve().parents[1]/'Source';sys.path.insert(0,str(D.parents[1]/'Authoring'))
from assets import B,E,M,load,tools,save,dream
P=B+'/BeneathTheNeon'
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
opt=u.FbxImportUI()
for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False).items():opt.set_editor_property(k,v)
opt.static_mesh_import_data.combine_meshes=True;opt.static_mesh_import_data.auto_generate_collision=False
for path in D.glob('SM_*.fbx'):
 t=u.AssetImportTask();t.filename=str(path);t.destination_path=P;t.destination_name=path.stem;t.automated=t.replace_existing=t.save=True;t.options=opt;tools.import_asset_tasks([t])
 obj=load(P+'/'+path.stem);slots=list(obj.static_materials)
 for s in slots:s.material_interface=load(dream+'/Materials/M_'+str(s.get_editor_property('imported_material_slot_name')))
 obj.static_materials=slots;save(obj)
# Project asset inventory, lookup by skeleton for the ensemble and mesh bounds for dressing.
registry=u.AssetRegistryHelpers.get_asset_registry()
root='/Game/AetherMecha';out={};skeletons={}
for a in registry.get_assets_by_path(root,True):
 n=str(a.asset_name);p=str(a.package_name)
 if n.startswith(('SK_','A_','SM_','M_','MI_')):out.setdefault(n,p)
 if n.startswith(('SK_Sample','A_Partner_FigureEight','SK_Ruby_Miner','A_Miner_Bar','A_AzureGate_','SK_RCN_Correspondent','SK_Neoma','SK_Ryder','SK_Jay_FlightBomber')):
  if a.asset_class_path.asset_name in ('SkeletalMesh','AnimSequence'):
   ob=a.get_asset();skeletons[p]=ob.get_editor_property('skeleton').get_path_name()
(D/'assets.json').write_text(json.dumps(out));(D/'skeletons.json').write_text(json.dumps(skeletons))
for n in ['SM_Neon_DisplayCase','SM_Q_Galley','SM_Q_RepairBench','SM_Al_Workdesk','SM_Al_Tofu','SM_Q_ServicePC','SM_KG_MarketArcade','SM_DT_Bay_17','SM_NightCar','SM_KG_StationFoundations','SM_Q_ShiftStores']:
 o=load(out[n]);b=o.get_bounds();print('BOUNDS',n,b.origin.to_tuple(),b.box_extent.to_tuple(),[(str(s.material_slot_name),bool(s.material_interface)) for s in o.static_materials][:5])
