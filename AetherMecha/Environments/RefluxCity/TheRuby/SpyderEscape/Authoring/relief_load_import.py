"""Reuse each original leg slot's material on its separated rigid castings."""
import unreal as u
from pathlib import Path
here=Path(__file__).resolve().parent
exec((here/'relief_overrun_import.py').read_text().split("tex=imp(")[0])
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
base=asset('SM_Line_EX47Legs')
def key(n):return str(n).split('.')[0]
slots={key(s.material_slot_name):s.material_interface for s in base.static_materials}
opt=u.FbxImportUI();opt.automated_import_should_detect_type=False;opt.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
opt.import_as_skeletal=False;opt.import_materials=False;opt.import_textures=False
sd=opt.static_mesh_import_data;sd.combine_meshes=True;sd.auto_generate_collision=False;sd.normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
for side in ('Port','Starboard'):
    for joint in ('Thigh','Shin','Foot','Ram'):
        mesh=imp('SM_LockNine_Load'+joint+side,'.fbx',opt)
        for j,s in enumerate(mesh.static_materials):
            name=key(s.material_slot_name)
            assert name in slots,(name,list(slots))
            mesh.set_material(j,slots[name])
        assert E.save_loaded_asset(mesh,False)
print('EX47 SUCCESS')

