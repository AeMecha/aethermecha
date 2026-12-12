"""Import the leading coach with its actual Azure Gate per-slot finish overrides."""
from pathlib import Path
import sys,json,unreal as u
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
from assets import B,E,imp,load,save
rows=json.loads((here.parent/'Source/AzureGate_Cab.json').read_text())
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
opt=u.FbxImportUI()
for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False).items():opt.set_editor_property(k,v)
sd=opt.static_mesh_import_data
for k,v in dict(combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items():sd.set_editor_property(k,v)
for key,label in [('Body',''),('Armour',' | armour'),('Works',' | worksplate'),('Left',' | left boarding leaves'),('Right',' | right boarding leaves'),('Casings',' | vestibule casings')]:
    name='SM_NightGate_'+key;model=imp(name+'.fbx',name,opt)
    mats=rows['Azure Gate local'+label]['materials'];slots=list(model.static_materials)
    for i,s in enumerate(slots):
        n=str(s.get_editor_property('imported_material_slot_name'));s.material_interface=load(mats[n]);slots[i]=s
    model.static_materials=slots;save(model)
    if key=='Body':assert 'Windshield' in mats and 'CabHUD' in mats and 'CabRoute' in mats
print('AZURE COACH READY')

from windscreen import build as build_windscreen
build_windscreen()
