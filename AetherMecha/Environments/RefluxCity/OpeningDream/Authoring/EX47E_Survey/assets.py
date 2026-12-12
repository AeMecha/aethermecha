"""Import the survey tooling; preserve original industrial materials on shared machinery."""
import unreal as u
from pathlib import Path
D=Path(__file__).resolve().parent;src=D.parents[1]/'Source/EX47E_Survey'
root='/Game/AetherMecha/Environments/RefluxCity/OpeningDream';old=root+'/EX47E_Industrial';new=root+'/EX47E_Survey';M=new+'/Materials'
E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools();L=u.MaterialEditingLibrary
E.make_directory(M)
def save(obj):assert E.save_loaded_asset(obj,False)
mp=M+'/MPC_EX47E_Survey'
mpc=u.load_asset(mp) if E.does_asset_exist(mp) else T.create_asset('MPC_EX47E_Survey',M,u.MaterialParameterCollection,u.MaterialParameterCollectionFactoryNew())
params=[]
for name,default in [('SurveyPower',0.),('ExtractorLoad',0.),('SurveyTime',0.)]:
    p=u.CollectionScalarParameter();p.set_editor_property("parameter_name",name);p.set_editor_property("default_value",default);params.append(p)
if not mpc.get_editor_property('scalar_parameters'):
    mpc.set_editor_property('scalar_parameters',params);save(mpc)
def node(cls,**props):
    obj=L.create_material_expression(m,cls)
    for key,val in props.items():obj.set_editor_property(key,val)
    return obj
def link(a,b,k):assert L.connect_material_expressions(a,'',b,k)
def prop(obj,k):assert L.connect_material_property(obj,'',getattr(u.MaterialProperty,'MP_'+k))
def signal(k):return node(u.MaterialExpressionCollectionParameter,collection=mpc,parameter_name=k)
def scalar(x):return node(u.MaterialExpressionConstant,r=float(x))
def color(c):return node(u.MaterialExpressionConstant3Vector,constant=u.LinearColor(*c,1))
def custom(code,inputs,dim=1):
    obj=node(u.MaterialExpressionCustom,code=code,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(dim)))
    pins=[]
    for k in inputs:
        p=u.CustomInput();p.set_editor_property('input_name',k);pins.append(p)
    obj.set_editor_property("inputs",pins)
    for key,expr in inputs.items():link(expr,obj,key)
    return obj
def material(n):
    path=M+'/M_EX47E_'+n
    obj=u.load_asset(path) if E.does_asset_exist(path) else T.create_asset('M_EX47E_'+n,M,u.Material,u.MaterialFactoryNew())
    L.delete_all_material_expressions(obj);return obj
def finish():
    L.layout_material_expressions(m);L.recompile_material(m);save(m)
built={}
# Match the bay's worn alloy while keeping the cowls white and the safety paint genuinely yellow.
wear=u.load_asset(old+'/Materials/T_EX47E_Wear');normalmap=u.load_asset(old+'/Materials/T_EX47E_SurfaceNormal')
for name,tint,metal,rough in [('ExtractorEnamel',(.82,.836,.80),.30,.33),('CautionYellow',(.94,.62,.018),.22,.39),('CautionBlack',(.022,.026,.025),.32,.39)]:
    m=material(name);tex=node(u.MaterialExpressionTextureSample,texture=wear,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    prop(custom('return lerp(C*(.94-.15*W.b),float3(.16,.17,.162),saturate(.48*W.r+.16*W.g));',{'C':color(tint),'W':tex},3),'BASE_COLOR')
    prop(custom('return R+.12*W.b+.045*W.g;',{'W':tex,'R':scalar(rough)}),'ROUGHNESS');prop(scalar(metal),'METALLIC')
    n=node(u.MaterialExpressionTextureSample,texture=normalmap,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL);prop(n,'NORMAL');finish();built[name]=m
for name,c in [('SurveyContour',(2.65,.435,.040)),('SurveyTrace',(7.5,1.90,.155)),('SurveyBeacon',(12.5,5.00,.62)),('SurveyLens',(2.55,.53,.063))]:
    m=material(name);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE);m.set_editor_property('two_sided',True)
    prop(custom('return C.rgb * Power;',{'C':color(c),'Power':signal('SurveyPower')},3),'EMISSIVE_COLOR');prop(scalar(.83),'OPACITY');finish();built[name]=m
for side,phase in [('Port',.7),('Starboard',3.9)]:
    name='ExhaustMist'+side;m=material(name)
    m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    direction=node(u.MaterialExpressionTransform,transform_source_type=u.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD,transform_type=u.MaterialVectorCoordTransform.TRANSFORM_LOCAL)
    link(node(u.MaterialExpressionCameraVectorWS),direction,'')
    pos=node(u.MaterialExpressionTransformPosition,transform_source_type=u.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD,transform_type=u.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL)
    link(node(u.MaterialExpressionWorldPosition),pos,'')
    prop(custom((D/'wake.ush').read_text(),{'P':pos,'V':direction,'Phase':scalar(phase),'Load':signal('ExtractorLoad'),'T':signal('SurveyTime')}),'OPACITY')
    prop(color((.42,.405,.37)),'EMISSIVE_COLOR');finish();built[name]=m
built['ExhaustMist']=built['ExhaustMistPort']
# Keep the approved glass lighting model and sleeve/visor intact. Tint only the two panes.
for name in ('Windshield','GlassInner'):
    dest=M+'/M_EX47E_'+name
    m=u.load_asset(dest) if E.does_asset_exist(dest) else E.duplicate_asset(old+'/Materials/M_EX47E_'+name,dest)
    opacity=L.get_material_property_input_node(m,u.MaterialProperty.MP_OPACITY);base=L.get_material_property_input_node(m,u.MaterialProperty.MP_BASE_COLOR)
    def replace_result(node,result):
        code=node.get_editor_property('code');node.set_editor_property('code',code[:code.rindex('return ')]+result)
    replace_result(opacity,('return .28+.46*F+.16*edge+.012*scratch;' if name=='Windshield' else 'return .057+.092*F+.084*edge;'))
    replace_result(base,'return lerp(float3(.082,.139,.147),float3(.224,.163,.103),.085+.22*F)*(1.-.28*edge);')
    if name=='Windshield' and not L.get_material_property_input_node(m,u.MaterialProperty.MP_EMISSIVE_COLOR):
        # Grazing reflections of the long, cool bay practicals move over the curved cover.
        inputs={'N':node(u.MaterialExpressionPixelNormalWS),'Eye':node(u.MaterialExpressionCameraVectorWS),'UV':node(u.MaterialExpressionTextureCoordinate)}
        reflection=custom("""float3 r=reflect(-normalize(Eye),normalize(N));
        float incidence=1.-abs(dot(normalize(Eye),normalize(N)));
        float strip=exp(-pow((r.z-.26-.13*r.x)/.115,2.))*smoothstep(-.45,.72,r.x);
        float margin=smoothstep(.22,.49,abs(UV.x-.5));
        return float3(.29,.43,.49)*(.018+.39*strip)*(.17+.78*margin+.46*incidence);""",inputs,3)
        prop(reflection,'EMISSIVE_COLOR')
    finish()
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0');ui=u.FbxImportUI()
for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False).items():ui.set_editor_property(k,v)
d=ui.static_mesh_import_data;d.generate_lightmap_u_vs=False;d.auto_generate_collision=False;d.normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
for path in sorted(src.glob('*.fbx')):
    imp=u.AssetImportTask();imp.automated=True;imp.replace_existing=True;imp.replace_existing_settings=True;imp.save=True;imp.filename=str(path);imp.destination_path=new+'/Modules';imp.destination_name=path.stem;imp.options=ui
    T.import_asset_tasks([imp]);mesh=u.load_asset(imp.destination_path+'/'+path.stem);assert mesh,path
    slots=mesh.static_materials
    for i,slot in enumerate(slots):
        key=str(slot.get_editor_property("imported_material_slot_name"))
        mat=built.get(key) or u.load_asset(old+'/Materials/M_EX47E_'+('Rubber' if key=='Cable' else key))
        assert mat,(key,path);slot.material_interface=mat;slots[i]=slot
    mesh.static_materials=slots;save(mesh)
print('EX47 SUCCESS',len(list(src.glob('*.fbx'))),'modules')
