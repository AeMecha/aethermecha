"""Hero strand pigment and the small dark backing under the part."""
import unreal as u
target='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/ForestSilk'
E=u.EditorAssetLibrary
ed=u.MaterialEditingLibrary
def mat(n):
    p=target+'/'+n
    m=u.load_asset(p) if E.does_asset_exist(p) else u.AssetToolsHelpers.get_asset_tools().create_asset(n,target,u.Material,u.MaterialFactoryNew())
    ed.delete_all_material_expressions(m);return m
def node(m,typ,x,y):return ed.create_material_expression(m,typ,x,y)
def constant(m,val,x,y):
    n=node(m,u.MaterialExpressionConstant,x,y);n.r=val;return n
def rgb(m,v,x,y):
    n=node(m,u.MaterialExpressionConstant3Vector,x,y);n.constant=u.LinearColor(*v,1);return n
def link(a,port,b,name):assert ed.connect_material_expressions(a,port,b,name)
def prop(a,port,p):assert ed.connect_material_property(a,port,p)
def custom(m,code,pins,out,x,y):
    n=node(m,u.MaterialExpressionCustom,x,y);n.set_editor_property('code',code);n.set_editor_property('output_type',out)
    inputs=[]
    for name,a,port in pins:
        i=u.CustomInput();i.set_editor_property('input_name',name);inputs.append(i)
    n.set_editor_property('inputs',inputs)
    for name,a,port in pins:link(a,port,n,name)
    return n
def save(m):
    ed.recompile_material(m);assert E.save_loaded_asset(m,False)
def create():
    m=mat('M_Lhaeira_Silk')
    m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_HAIR);m.set_editor_property('used_with_hair_strands',True)
    at=node(m,u.MaterialExpressionHairAttributes,-620,30)
    tint=custom(m,'return lerp(float3(.024,.0038,.009),float3(.17,.021,.052),smoothstep(.06,.98,S)) * lerp(.72,1.20,U);',[('S',at,'Seed'),('U',at,'U')],u.CustomMaterialOutputType.CMOT_FLOAT3,-310,-60)
    rough=custom(m,'return lerp(.40,.56,S);',[('S',at,'Seed')],u.CustomMaterialOutputType.CMOT_FLOAT1,-310,100)
    prop(tint,'',u.MaterialProperty.MP_BASE_COLOR);prop(rough,'',u.MaterialProperty.MP_ROUGHNESS)
    prop(constant(m,.39,-310,230),'',u.MaterialProperty.MP_SPECULAR);save(m)
    backing=mat('M_Lhaeira_RootBacking')
    backing.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED);backing.set_editor_property('two_sided',True);backing.set_editor_property('used_with_skeletal_mesh',True)
    pos=node(backing,u.MaterialExpressionPreSkinnedPosition,-650,200)
    # Leave backing only high inside the hair mass; every free edge is fiber.
    rest=node(backing,u.MaterialExpressionVertexInterpolator,-470,180);link(pos,'',rest,'')
    uv=node(backing,u.MaterialExpressionTextureCoordinate,-470,300)
    # The undercoat dissolves down the individual UV lanes, leaving no
    # horizontal cap edge behind the moving, partially transparent fringe.
    code="""float q=smoothstep(149.,165.5,P.z-.21*P.y+1.1*sin(P.x*.31));
    float lane=T.x*209.0 + .38*sin(T.y*12.0);
    float band=floor(lane);
    float stop=frac(sin(band*12.039+8.3)*4839.13);
    float soft=max(.022,min(.12,fwidth(lane)*.13));
    return smoothstep(stop-soft,stop+soft,q*q);"""
    coverage=custom(backing,code,[('P',rest,''),('T',uv,'')],u.CustomMaterialOutputType.CMOT_FLOAT1,-230,210)
    prop(coverage,'',u.MaterialProperty.MP_OPACITY_MASK);prop(rgb(backing,(.023,.0037,.008),-230,-70),'',u.MaterialProperty.MP_BASE_COLOR)
    prop(constant(backing,.57,-230,70),'',u.MaterialProperty.MP_ROUGHNESS);save(backing)
    return m,backing
