"""Import the talking version of Sample1, independently dressed for RCN."""
from pathlib import Path
import json,unreal as u
from assets import B,imp,load,new,save,E,M
def build():
    path=B+'/SK_RCN_Correspondent'
    sk=load(path) if E.does_asset_exist(path) else None
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    opt=u.FbxImportUI()
    for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH,import_as_skeletal=True,import_mesh=True,import_animations=False,import_materials=False,import_textures=False,create_physics_asset=False).items():opt.set_editor_property(k,v)
    d=opt.skeletal_mesh_import_data;d.set_editor_property('import_morph_targets',True);d.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS);d.set_editor_property('morph_threshold_position',.00001)
    sk=sk or imp('SK_RCN_Correspondent.fbx','SK_RCN_Correspondent',opt)
    rig=sk.skeleton
    assert rig is not None
    save(rig);save(sk)
    if E.get_metadata_tag(sk,"RCNAired")=="1":return sk
    rows=dict(json.loads((Path(__file__).resolve().parents[1]/'Source/RCN_Materials.json').read_text()));slots=list(sk.materials)
    for i,slot in enumerate(slots):
        name=str(slot.get_editor_property('material_slot_name'));col=rows[name];idx=int(name.split('_')[-1])
        tex=imp('T_'+name+'.png','T_'+name)
        mi=new('MI_'+name,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
        M.set_material_instance_parent(mi,load('/Game/AetherMecha/Characters/Neoma/Materials/M_NM_Cutout'))
        if idx in (10,11):col=[.18,.25,.30] if idx==10 else [.67,.27,.083]
        if 14<=idx<=16:col=[.055,.085,.115] if idx!=16 else [.21,.175,.12]
        M.set_material_instance_texture_parameter_value(mi,'Surface',tex);M.set_material_instance_vector_parameter_value(mi,'Tint',u.LinearColor(*col,1));M.set_material_instance_scalar_parameter_value(mi,'Roughness',.60);M.update_material_instance(mi);save(mi)
        slot.material_interface=mi;slots[i]=slot
    sk.materials=slots;E.set_metadata_tag(sk,"RCNAired","1");save(sk);return sk

