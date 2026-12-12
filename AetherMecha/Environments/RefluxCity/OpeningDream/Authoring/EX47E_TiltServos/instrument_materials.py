"""Create backlit faceplates and low-intensity glass indicator caps in Unreal."""
def instrument_materials(u,folder,source):
    E=u.EditorAssetLibrary;assets=u.AssetToolsHelpers.get_asset_tools();M=u.MaterialEditingLibrary
    E.make_directory(folder);result={}
    for name in ['OH_Switches','OH_Gauges','OH_AmberLens','OH_GreenLens']:
        label='M_EX47E_'+name;path=folder+'/'+label
        m=u.load_asset(path) if E.does_asset_exist(path) else assets.create_asset(label,folder,u.Material,u.MaterialFactoryNew())
        M.delete_all_material_expressions(m)
        def node(cls,**properties):
            n=M.create_material_expression(m,cls)
            for k,v in properties.items():n.set_editor_property(k,v)
            return n
        def assign(n,prop):assert M.connect_material_property(n,'',getattr(u.MaterialProperty,'MP_'+prop))
        if 'Lens' not in name:
            key='T_EX47E_'+name
            task=u.AssetImportTask();task.automated=task.replace_existing=task.save=True
            task.filename=str(source/(key+'.png'));task.destination_path=folder;task.destination_name=key
            assets.import_asset_tasks([task]);tex=u.load_asset(folder+'/'+key);assert tex
            base=node(u.MaterialExpressionTextureSample,texture=tex)
            strength=.67
        else:
            rgb=(1.,.30,.018) if 'Amber' in name else (.125,.63,.25)
            base=node(u.MaterialExpressionConstant3Vector,constant=u.LinearColor(*rgb,1.))
            strength=2.1
        assign(base,'BASE_COLOR')
        gain=node(u.MaterialExpressionMultiply,const_b=strength);assert M.connect_material_expressions(base,'',gain,'A')
        assign(gain,'EMISSIVE_COLOR')
        assign(node(u.MaterialExpressionConstant,r=.25 if 'Lens' in name else .51),'ROUGHNESS')
        M.layout_material_expressions(m);M.recompile_material(m);assert E.save_loaded_asset(m,False)
        result[name]=m
    return result
