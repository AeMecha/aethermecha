"""Fit a dedicated flight overall to the existing seated animation and helmet."""
from scene import u,E,M,T,save,import_asset

def finish(folder,name,color,rough,spec,metal,cloth=False):
    path=folder+'/'+name
    m=u.load_asset(path) if E.does_asset_exist(path) else T.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    M.delete_all_material_expressions(m)
    m.set_editor_property('used_with_skeletal_mesh',True)
    m.set_editor_property('two_sided',cloth)
    n=M.create_material_expression(m,u.MaterialExpressionConstant3Vector)
    n.set_editor_property('constant',u.LinearColor(*color,1))
    assert M.connect_material_property(n,'',u.MaterialProperty.MP_BASE_COLOR)
    for val,prop in [(rough,'ROUGHNESS'),(spec,'SPECULAR'),(metal,'METALLIC')]:
        k=M.create_material_expression(m,u.MaterialExpressionConstant);k.r=val
        assert M.connect_material_property(k,'',getattr(u.MaterialProperty,'MP_'+prop))
    if cloth:
        tex=u.load_asset('/Game/AetherMecha/Characters/Jay/ReferenceEdition/Textures/T_JayRef_'+('Knit' if name.endswith('Knit') else 'Shell')+'_Normal')
        if tex:
            n=M.create_material_expression(m,u.MaterialExpressionTextureSample);n.texture=tex;n.sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL
            M.connect_material_property(n,'RGB',u.MaterialProperty.MP_NORMAL)
    M.layout_material_expressions(m);M.recompile_material(m);save(m)
    return m

def fit(folder,source,actor):
    ref=u.load_asset('/Game/AetherMecha/Characters/Jay/ReferenceEdition/SK_Jay_Reference')
    sk=ref.get_editor_property('skeleton')
    ui=u.FbxImportUI()
    for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH,import_as_skeletal=True,import_mesh=True,import_animations=False,import_materials=False,import_textures=False,create_physics_asset=False).items():ui.set_editor_property(k,v)
    ui.skeleton=sk
    imp=ui.skeletal_mesh_import_data;imp.set_editor_property('import_morph_targets',False);imp.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS);imp.set_editor_property('threshold_position',.00001)
    mesh=import_asset(source/'SK_EX47E_FlightSuit.fbx',folder+'/Crew',ui)
    assert mesh.skeleton==sk
    c=actor.skeletal_mesh_component
    old={str(s.material_slot_name):s.material_interface for s in ref.materials}
    new={}
    for name,col,r,s,m,cloth in [('Twill',(.025,.029,.034),.76,.33,0.,True),('Binding',(.036,.040,.047),.53,.39,.04,False),('Knit',(.019,.022,.026),.86,.27,0.,True),('Hardware',(.075,.083,.090),.39,.37,.72,False)]:
        new['JayRef_Flight'+name]=finish(folder+'/Materials','M_EX47E_Flight'+name,col,r,s,m,cloth)
    table={**old,**new}
    for a,b in [('Binding','Binding'),('Lapel','Twill'),('Rivets','Hardware'),('Metal','Hardware')]:table['JayRef_'+a]=new['JayRef_Flight'+b]
    slots=mesh.materials
    for i,s in enumerate(slots):
        name=str(s.material_slot_name);s.material_interface=table[name];assert s.material_interface,name;slots[i]=s
    mesh.materials=slots;save(mesh)
    c.set_editor_property('override_materials',[]);c.set_skeletal_mesh_asset(mesh);c.set_editor_property('override_materials',[])
    print('SUITED',c.get_num_bones(),[(str(s.material_slot_name),s.material_interface.get_name()) for s in mesh.materials])
