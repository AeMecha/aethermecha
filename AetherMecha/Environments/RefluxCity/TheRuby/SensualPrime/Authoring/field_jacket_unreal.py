"""Import the technician's field shell using Jay's existing skeleton and facial shapes."""
import unreal as u
from handoff_cast import E,M,tools,src,d,imp,load,save,dup,tint

def _import_jay_mesh(asset_name):
    original=load('/Game/AetherMecha/Characters/Jay/ReferenceEdition/SK_Jay_Reference')
    old={str(s.material_slot_name):s.material_interface for s in original.materials}
    options=u.FbxImportUI()
    for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH,
            import_as_skeletal=True,import_mesh=True,import_animations=False,import_materials=False,import_textures=False,
            create_physics_asset=False,skeleton=original.skeleton).items():options.set_editor_property(k,v)
    data=options.skeletal_mesh_import_data
    data.set_editor_property('import_morph_targets',True);data.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    data.set_editor_property('threshold_position',.00001);data.set_editor_property('morph_threshold_position',.00001)
    mesh=imp(src/(asset_name+'.fbx'),asset_name,options)
    assert mesh.skeleton==original.skeleton
    assert set(original.get_all_morph_target_names())==set(mesh.get_all_morph_target_names())
    return mesh,old

def build_field_jacket():
    mesh,old=_import_jay_mesh('SK_Jay_FieldJacket')
    mats={}
    tex={}
    for key in ('Wax','Twill','Binding'):
        tex[key]={}
        for prop,suffix in [('Cloth',''),('Weave','_N'),('Wear','_R')]:
            name='JayField_'+key+suffix
            t=imp(src/(name+'.png'),'T_'+name)
            if prop!='Cloth':
                t.set_editor_property('srgb',False)
                t.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP if prop=='Weave' else u.TextureCompressionSettings.TC_GRAYSCALE)
                save(t)
            tex[key][prop]=t
    name='M_JayField_Workcloth'
    base=load(d+'/'+name) if E.does_asset_exist(d+'/'+name) else tools.create_asset(name,d,u.Material,u.MaterialFactoryNew())
    M.delete_all_material_expressions(base);base.set_editor_property('used_with_skeletal_mesh',True)
    for i,(prop,param,kind,pin) in enumerate([(u.MaterialProperty.MP_BASE_COLOR,'Cloth',u.MaterialSamplerType.SAMPLERTYPE_COLOR,'RGB'),
            (u.MaterialProperty.MP_NORMAL,'Weave',u.MaterialSamplerType.SAMPLERTYPE_NORMAL,'RGB'),
            (u.MaterialProperty.MP_ROUGHNESS,'Wear',u.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE,'R')]):
        e=M.create_material_expression(base,u.MaterialExpressionTextureSampleParameter2D,-380,i*190)
        e.texture=tex['Wax'][param];e.sampler_type=kind;e.set_editor_property('parameter_name',param)
        assert M.connect_material_property(e,pin,prop)
    s=M.create_material_expression(base,u.MaterialExpressionConstant,-370,590);s.r=.26
    M.connect_material_property(s,'',u.MaterialProperty.MP_SPECULAR);M.recompile_material(base);save(base)
    for key in tex:
        n='MI_JayField_'+key
        m=load(d+'/'+n) if E.does_asset_exist(d+'/'+n) else tools.create_asset(n,d,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
        M.set_material_instance_parent(m,base)
        for param,t in tex[key].items():M.set_material_instance_texture_parameter_value(m,param,t)
        M.update_material_instance(m);save(m);mats['JayField_'+key]=m
    for key in ('ServiceMark','Cord'):
        m=dup(old['JayRef_Webbing'],'MI_JayField_'+key)
        if key=='ServiceMark':
            name='JayField_ServiceMark';t=imp(src/(name+'.png'),'T_'+name)
            M.set_material_instance_texture_parameter_value(m,'Surface',t)
            tint(m,(1.,1.,1.))
        else:
            M.set_material_instance_texture_parameter_value(m,'Surface',load('/Engine/EngineResources/WhiteSquareTexture'))
            tint(m,(.36,.098,.020))
        M.set_material_instance_scalar_parameter_value(m,'Roughness',.80)
        M.set_material_instance_scalar_parameter_value(m,'NormalStrength',.26 if key=='ServiceMark' else .36)
        M.update_material_instance(m);save(m);mats['JayField_'+key]=m
    slots=list(mesh.materials)
    assert set(mats)<=set(str(s.material_slot_name) for s in slots)
    for slot in slots:
        n=str(slot.material_slot_name);slot.material_interface=mats[n] if n in mats else old[n]
    mesh.materials=slots;save(mesh)

def build_flight_bomber():
    from flight_shell_finish import FINISHES
    mesh,old=_import_jay_mesh('SK_Jay_FlightBomber')
    name='M_JayFlight_Satin'
    base=load(d+'/'+name) if E.does_asset_exist(d+'/'+name) else tools.create_asset(name,d,u.Material,u.MaterialFactoryNew())
    base.set_editor_property('used_with_skeletal_mesh',True)
    M.delete_all_material_expressions(base)
    p=u.MaterialProperty
    for i,(parameter,kind,prop) in enumerate([
            ('Dye',u.MaterialExpressionVectorParameter,p.MP_BASE_COLOR),
            ('Roughness',u.MaterialExpressionScalarParameter,p.MP_ROUGHNESS),
            ('Metal',u.MaterialExpressionScalarParameter,p.MP_METALLIC),
            ('EdgeEmission',u.MaterialExpressionVectorParameter,p.MP_EMISSIVE_COLOR)]):
        node=M.create_material_expression(base,kind,-350,150*i)
        node.set_editor_property('parameter_name',parameter)
        if parameter=='Dye':node.set_editor_property('default_value',u.LinearColor(.017,.021,.026,1))
        elif parameter=='EdgeEmission':node.set_editor_property('default_value',u.LinearColor(0,0,0,1))
        else:node.set_editor_property('default_value',.38 if parameter=='Roughness' else 0.)
        assert M.connect_material_property(node,'',prop)
    normal=imp(src/'JayFlight_Rib_N.png','T_JayFlight_Rib_N')
    normal.set_editor_property('srgb',False)
    normal.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP)
    save(normal)
    rib=M.create_material_expression(base,u.MaterialExpressionTextureSampleParameter2D,-350,495)
    rib.set_editor_property('parameter_name','FabricNormal')
    rib.texture=normal
    rib.sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL
    neutral=M.create_material_expression(base,u.MaterialExpressionConstant3Vector,-350,930)
    neutral.constant=u.LinearColor(0,0,1,1)
    amount=M.create_material_expression(base,u.MaterialExpressionScalarParameter,-350,1080)
    amount.set_editor_property('parameter_name','Ribbed')
    amount.set_editor_property('default_value',0.)
    blend=M.create_material_expression(base,u.MaterialExpressionLinearInterpolate,-50,600)
    assert M.connect_material_expressions(neutral,'',blend,'A')
    assert M.connect_material_expressions(rib,'RGB',blend,'B')
    assert M.connect_material_expressions(amount,'',blend,'Alpha')
    assert M.connect_material_property(blend,'',p.MP_NORMAL)
    spec=M.create_material_expression(base,u.MaterialExpressionScalarParameter,-350,710)
    spec.set_editor_property('parameter_name','Specular')
    spec.set_editor_property('default_value',.26)
    assert M.connect_material_property(spec,'',p.MP_SPECULAR)
    M.recompile_material(base);save(base)
    finishes={}
    for key,(color,roughness,metallic) in FINISHES.items():
        name='MI_JayFlight_'+key
        m=load(d+'/'+name) if E.does_asset_exist(d+'/'+name) else tools.create_asset(name,d,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
        M.set_material_instance_parent(m,base)
        M.set_material_instance_vector_parameter_value(m,'Dye',u.LinearColor(*color,1))
        M.set_material_instance_scalar_parameter_value(m,'Roughness',roughness)
        M.set_material_instance_scalar_parameter_value(m,'Metal',metallic)
        emission=u.LinearColor(2.85,.356,.023,1) if key=='EmberLED' else u.LinearColor(0,0,0,1)
        M.set_material_instance_vector_parameter_value(m,'EdgeEmission',emission)
        M.set_material_instance_scalar_parameter_value(m,'Ribbed',1. if key=='RibKnit' else 0.)
        M.set_material_instance_scalar_parameter_value(m,'Specular',.45 if key in ('Amber','Titanium','FlightNylon','Tangerine') else .26)
        M.update_material_instance(m);save(m)
        finishes['JayFlight_'+key]=m
    slots=list(mesh.materials)
    names={str(s.material_slot_name) for s in slots}
    assert set(finishes)<=names and 'JayRef_Scarf' not in names
    assert not any(n.startswith('JayField_') for n in names)
    for slot in slots:
        n=str(slot.material_slot_name)
        slot.material_interface=finishes[n] if n in finishes else old[n]
    mesh.materials=slots;save(mesh)

def fit_field_jacket(actor):
    sk=actor.skeletal_mesh_component
    mesh=load(d+'/SK_Jay_FlightBomber')
    if sk.skeletal_mesh_asset!=mesh:
        previous={str(n):sk.get_material(i) for i,n in enumerate(sk.get_material_slot_names())}
        sk.set_skeletal_mesh_asset(mesh);sk.set_editor_property('override_materials',[])
        for i,n in enumerate(sk.get_material_slot_names()):
            effective=previous.get(str(n))
            if effective and effective!=sk.get_material(i):sk.set_material(i,effective)
    sk.set_forced_lod(1)


def build_staff_canvas():
    base=load(d+'/M_JayField_Workcloth')
    for name,key in [('AlStaff_Drill','Staff'),('AlStaff_Knit','Binding')]:
        target='MI_'+name
        mat=load(d+'/'+target) if E.does_asset_exist(d+'/'+target) else tools.create_asset(target,d,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
        M.set_material_instance_parent(mat,base)
        for param,suffix in [('Cloth',''),('Weave','_N'),('Wear','_R')]:
            bitmap='JayField_'+key+suffix
            if key=='Staff':
                t=imp(src/(bitmap+'.png'),'T_'+bitmap)
                if suffix:
                    t.set_editor_property('srgb',False)
                    t.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP if suffix=='_N' else u.TextureCompressionSettings.TC_GRAYSCALE)
                    save(t)
            else:t=load(d+'/T_'+bitmap)
            M.set_material_instance_texture_parameter_value(mat,param,t)
        M.update_material_instance(mat);save(mat)

def fit_staff_canvas(actor):
    sk=actor.skeletal_mesh_component
    for slot,mat in [('Al_ClubShell','MI_AlStaff_Drill'),('Al_ShellWelt','MI_AlStaff_Knit')]:
        index=sk.get_material_index(slot);assert index>=0
        sk.set_material(index,load(d+'/'+mat))
