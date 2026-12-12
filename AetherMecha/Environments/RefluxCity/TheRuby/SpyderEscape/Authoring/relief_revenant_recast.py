"""Refresh the registered face layers for both locomotion doubles and the inspection portrait."""
from pathlib import Path
import unreal as u
here=Path(__file__).resolve().parent
exec((here/'relief_creature_performance_import.py').read_text().split("for layer in ('Bionics'")[0])
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
for layer in ('Portrait','Sclera','Liner','MilkIris','Catchlight'):
    im=imp('T_Revenant_'+layer,'.png')
    assert im,layer
for layer in ('Portrait','Cranium','Mandible','Dentition','Sclera','Liner','MilkIris','Catchlight'):
    for pre in ('GC_Revenant_','GC_RevenantCrawl_'):
        name=pre+layer;mats=list(asset(name).materials);assert mats and all(mats),name
        ingest(name,30,mats)
    name='SM_Revenant_'+layer
    material=asset(name).get_material(0)
    op=u.FbxImportUI();op.automated_import_should_detect_type=False;op.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
    op.import_as_skeletal=False;op.import_materials=False;op.import_textures=False
    op.static_mesh_import_data.combine_meshes=True;op.static_mesh_import_data.auto_generate_collision=False
    o=imp(name,'.fbx',op);o.set_material(0,material);assert E.save_loaded_asset(o,False)
for layer in ('Hide','Marrow','Alloy','Eyes','Feelers'):
    for j in (0,1):
        name=f'GC_LockNine_CastOff{j}'+layer
        ingest(name,77,list(asset('GC_Rail_Purchase'+layer).materials))
    name='GC_LockNine_Slam'+layer;ingest(name,72,list(asset(name).materials))
print('EX47 SUCCESS')

