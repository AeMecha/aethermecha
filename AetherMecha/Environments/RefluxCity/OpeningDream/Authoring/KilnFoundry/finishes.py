from scene import *
folder=dest+'/Materials'
def finishes():
    def material(key):
        path=folder+'/M_KG_'+key
        result=u.load_asset(path) if E.does_asset_exist(path) else T.create_asset('M_KG_'+key,folder,u.Material,u.MaterialFactoryNew())
        M.delete_all_material_expressions(result);return result
    def node(cls,**props):
        exp=M.create_material_expression(m,cls)
        for k,v in props.items():exp.set_editor_property(k,v)
        return exp
    def link(a,b,p,output=''):assert M.connect_material_expressions(a,output,b,p)
    def prop(n,p,output=''):assert M.connect_material_property(n,output,getattr(u.MaterialProperty,'MP_'+p))
    def scalar(k,v):return node(u.MaterialExpressionScalarParameter,parameter_name=k,default_value=v)
    def constant(v):return node(u.MaterialExpressionConstant,r=v)
    def color(rgb):return u.LinearColor(*rgb,1)
    def custom(code,inputs,dim):
        e=node(u.MaterialExpressionCustom,code=code,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(dim)))
        pins=[]
        for k in inputs:
            pin=u.CustomInput();pin.set_editor_property('input_name',k);pins.append(pin)
        e.set_editor_property('inputs',pins)
        for k,a in inputs.items():link(a,e,k)
        return e
    def done():
        M.layout_material_expressions(m);M.recompile_material(m);save(m)
    def inst(key,parent):
        path=folder+'/MI_KG_'+key
        p=u.load_asset(path) if E.does_asset_exist(path) else T.create_asset('MI_KG_'+key,folder,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
        M.set_material_instance_parent(p,parent);return p
    m=material('Plate');inputs={}
    inputs['P']=node(u.MaterialExpressionLocalPosition)
    n=node(u.MaterialExpressionTransform,transform_source_type=u.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD,transform_type=u.MaterialVectorCoordTransform.TRANSFORM_LOCAL)
    link(node(u.MaterialExpressionVertexNormalWS),n,'');inputs['N']=n
    common=root+'/EX47E_Industrial/Materials/'
    inputs['Wear']=node(u.MaterialExpressionTextureObject,texture=u.load_asset(common+'T_EX47E_Wear'))
    inputs['Paint']=node(u.MaterialExpressionVectorParameter,parameter_name='Enamel',default_value=color((.025,.030,.034)))
    inputs['Stripe']=scalar('Caution',0.);inputs['Rough']=scalar('Finish',.45)
    result=custom((here/'plate.ush').read_text(),inputs,4)
    for use,flags in [('BASE_COLOR',(True,True,True,False)),('ROUGHNESS',(False,False,False,True))]:
        mask=node(u.MaterialExpressionComponentMask,**dict(zip('rgba',flags)));link(result,mask,'');prop(mask,use)
    prop(scalar('Metal',.71),'METALLIC')
    normal=node(u.MaterialExpressionTextureSample,texture=u.load_asset(common+'T_EX47E_SurfaceNormal'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    prop(normal,'NORMAL');done();variants={}
    for key,rgb,r,metal,tape in [('Carbon',(.023,.026,.030),.46,.72,0),('Graphite',(.046,.050,.054),.43,.78,0),('Edge',(.125,.139,.144),.36,.88,0),('Hazard',(.028,.030,.032),.53,.38,1)]:
        p=inst(key,m);M.set_material_instance_vector_parameter_value(p,'Enamel',color(rgb))
        for k,v in [('Finish',r),('Metal',metal),('Caution',float(tape))]:M.set_material_instance_scalar_parameter_value(p,k,v)
        M.update_material_instance(p);save(p);variants[key]=p
    variants['Iron']=u.load_asset(common+'M_EX47E_Graphite')
    m=material('Lightguide')
    tint=node(u.MaterialExpressionVectorParameter,parameter_name='Phosphor',default_value=color((1.,.15,.009)))
    gain=node(u.MaterialExpressionMultiply);link(tint,gain,'A');link(scalar('Radiance',5.),gain,'B')
    prop(tint,'BASE_COLOR');prop(gain,'EMISSIVE_COLOR');prop(constant(.28),'ROUGHNESS');done()
    for key,rgb,brightness in [('LED',(1.,.135,.005),6.8),('PilotAmber',(1.,.28,.018),2.7),('PilotGreen',(.11,.72,.56),2.3)]:
        p=inst(key,m);M.set_material_instance_vector_parameter_value(p,'Phosphor',color(rgb));M.set_material_instance_scalar_parameter_value(p,'Radiance',brightness)
        M.update_material_instance(p);save(p);variants[key]=p
    for key in ['Traction','Brake','Interlocks','Stamp']:
        tex=import_asset(source/('T_KG_'+key+'.png'),folder);m=material(key)
        if key in ('Traction','Brake'):
            data={'UV':node(u.MaterialExpressionTextureCoordinate),'Time':node(u.MaterialExpressionCollectionParameter,collection=u.load_asset(root+'/Materials/MPC_Opening'),parameter_name='Seconds'),'Brake':constant(float(key=='Brake')),'Face':node(u.MaterialExpressionTextureObject,texture=tex)}
            native=custom((here/'needles.ush').read_text(),data,3)
        else:native=node(u.MaterialExpressionTextureSample,texture=tex)
        prop(native,'BASE_COLOR')
        if key!='Stamp':
            g=node(u.MaterialExpressionMultiply,const_b=1.7 if key!='Interlocks' else 1.25);link(native,g,'A');prop(g,'EMISSIVE_COLOR')
        prop(constant(.54),'ROUGHNESS');done();variants[key]=m
    return variants
