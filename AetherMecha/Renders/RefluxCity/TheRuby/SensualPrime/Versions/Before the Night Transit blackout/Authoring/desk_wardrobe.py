"""Dress the studio presenter in a fitted graphite field uniform."""
import unreal as u
from assets import B,E,M,load,new,save,imp,dream
def dress(anchor,sk,pose,spawn):
    def finish(name,rgb,rough,metal,emission):
        mat=new(name,u.Material,u.MaterialFactoryNew());M.delete_all_material_expressions(mat);mat.set_editor_property('two_sided',True)
        def term(cl,pin,**values):
            n=M.create_material_expression(mat,cl)
            for k,v in values.items():n.set_editor_property(k,v)
            M.connect_material_property(n,'',getattr(u.MaterialProperty,'MP_'+pin))
        term(u.MaterialExpressionConstant3Vector,'BASE_COLOR',constant=u.LinearColor(*rgb,1))
        term(u.MaterialExpressionConstant,'ROUGHNESS',r=rough);term(u.MaterialExpressionConstant,'METALLIC',r=metal)
        if emission:term(u.MaterialExpressionConstant3Vector,'EMISSIVE_COLOR',constant=u.LinearColor(*emission,1))
        M.recompile_material(mat);save(mat);return mat
    mats={k:finish('M_RCN_'+k,*args) for k,args in {
        'FieldTwill':((.012,.016,.020),.65,.08,None),'FieldBinding':((.024,.028,.033),.34,.25,None),
        'FieldSeam':((.14,.17,.18),.33,.78,None),'FieldSignal':((.025,.27,.29),.36,.42,(.02,.48,.55))}.items()}
    sk.set_material(sk.get_material_index('RCN_10'),mats['FieldTwill'])
    sk.set_material(sk.get_material_index('RCN_11'),load(dream+'/Grooms/CloudWind/M_CloudCardMask'))
    opt=u.FbxImportUI()
    for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False).items():opt.set_editor_property(k,v)
    opt.static_mesh_import_data.combine_meshes=True;opt.static_mesh_import_data.auto_generate_collision=False
    model=imp('SM_RCN_FieldJacket.fbx','SM_RCN_FieldJacket',opt)
    a=spawn(u.StaticMeshActor,'RCN / graphite field jacket',u.Vector());c=a.static_mesh_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_static_mesh(model)
    for slot in c.get_material_slot_names():c.set_material(c.get_material_index(slot),mats[str(slot)])
    bone='J_Bip_C_UpperChest';snap=u.AttachmentRule.SNAP_TO_TARGET
    a.attach_to_component(sk,bone,snap,snap,snap,False)
    rest=u.AnimPoseExtensions.get_bone_pose(pose,bone,u.AnimPoseSpaces.WORLD)
    c.set_relative_transform(u.MathLibrary.invert_transform(rest),False,False)

