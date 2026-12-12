"""The station clocks its in-world screens from Sequencer for repeatable playback."""
from pathlib import Path
import sys,os
import unreal as u
sys.path.insert(0,str(Path(__file__).resolve().parent))
from assets import B,dream,E,M,new,imp,load,save
mp=new('MPC_NightBroadcast',u.MaterialParameterCollection,u.MaterialParameterCollectionFactoryNew())
if not mp.get_editor_property('scalar_parameters'):
    q=u.CollectionScalarParameter();q.set_editor_property('parameter_name','OnAirSeconds');mp.set_editor_property('scalar_parameters',[q]);save(mp)
def material(n):
    global m
    m=new(n,u.Material,u.MaterialFactoryNew());M.delete_all_material_expressions(m)
def node(cl,**kwargs):
    v=M.create_material_expression(m,cl)
    for k,val in kwargs.items():v.set_editor_property(k,val)
    return v
def pin(v,d,port,output=''):assert M.connect_material_expressions(v,output,d,port)
def prop(v,n,output=''):assert M.connect_material_property(v,output,getattr(u.MaterialProperty,'MP_'+n))
def custom(code,inputs,dim):
    out=node(u.MaterialExpressionCustom,code=code,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(dim)));pins=[]
    for k in inputs:
        p=u.CustomInput();p.set_editor_property('input_name',k);pins.append(p)
    out.set_editor_property('inputs',pins)
    for k,val in inputs.items():pin(val,out,k)
    return out
def done():M.recompile_material(m);save(m);return m
def tex(n):
    a=imp(n+'.png',n);a.set_editor_property('never_stream',True);a.set_editor_property('max_texture_size',4096);save(a);return a
def obj(t):return node(u.MaterialExpressionTextureObject,texture=t)
def clock():return node(u.MaterialExpressionCollectionParameter,collection=mp,parameter_name='OnAirSeconds')
material('M_RCN_Phosphor');m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
inputs={k:obj(tex(n)) for k,n in [('Anchor','T_RCN_AnchorAtlas'),('Layout','T_RCN_Layout'),('Crawl','T_RCN_Crawl')]}
inputs.update(UV=node(u.MaterialExpressionTextureCoordinate),Sec=clock())
crt=custom(Path(__file__).with_name('night_glass.ush').read_text(),inputs,3);prop(crt,'EMISSIVE_COLOR');done()
ad={}
for key,tint,gain in [('Hull',(.086,.64,1.),1.10),('Frame',(.035,.26,.62),.78),('Pane',(.28,.62,1.),.53),('Arc',(1.,.32,.042),2.15)]:
    material('M_Dealer_'+key)
    if key=='Pane':
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
        m.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
        edge=node(u.MaterialExpressionFresnel,exponent=2.9)
        alpha=node(u.MaterialExpressionLinearInterpolate,const_a=.19,const_b=.58)
        pin(edge,alpha,'Alpha');prop(alpha,'OPACITY')
    inputs=dict(N=node(u.MaterialExpressionPixelNormalWS),View=node(u.MaterialExpressionCameraVectorWS),P=node(u.MaterialExpressionWorldPosition),Sec=clock(),Tint=node(u.MaterialExpressionConstant3Vector,constant=u.LinearColor(*tint,1)))
    m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    v=custom(Path(__file__).with_name('dealer_scan.ush').read_text().replace('GAIN',str(gain)),inputs,3)
    prop(v,'EMISSIVE_COLOR');ad['AD_'+key]=done()
surfaces={}
for key in ('Stock','Dealer','Ferry','Hotel','Exchange'):
    material('M_Night'+key);texture=tex('T_Night'+key)
    v=custom('return Texture2DSample(Sign,SignSampler,float2(1.-UV.x,UV.y)).rgb;',dict(Sign=obj(texture),UV=node(u.MaterialExpressionTextureCoordinate)),3);prop(v,'BASE_COLOR')
    mult=node(u.MaterialExpressionMultiply,const_b=.4 if key=='Stock' else 3.0);pin(v,mult,'A')
    if key=='Ferry':
        mult=custom('''float bank=floor(saturate(1.-UV.x)*4.);
float arrival=27.03+bank*.19;
float dip=.74*exp(-pow((Sec-arrival+.32)/.077,2.));
float power=lerp(1.-dip,.022,smoothstep(arrival,arrival+.09,Sec));
float standby=.35*exp(-pow((Sec-arrival-.66)/.085,2.))*(bank==3.);
return Feed*(power+standby);''',dict(Feed=mult,UV=node(u.MaterialExpressionTextureCoordinate),Sec=clock()),3)
    prop(mult,'EMISSIVE_COLOR');prop(node(u.MaterialExpressionConstant,r=.31),'ROUGHNESS');surfaces[key]=done()
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
opt=u.FbxImportUI()
for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False).items():opt.set_editor_property(k,v)
sd=opt.static_mesh_import_data;sd.combine_meshes=True;sd.auto_generate_collision=False;sd.generate_lightmap_u_vs=False
for name in ['SM_EX47E_DealerPrint','SM_NightCarMetalwork','SM_NightViaduct',*['SM_LowerWard_'+str(i) for i in range(3)]]:
    model=load(B+'/'+name) if E.does_asset_exist(B+'/'+name) and not os.getenv('NIGHT_FORCE_MESH_IMPORT') else imp(name+'.fbx',name,opt)
    slots=list(model.static_materials)
    for i,sl in enumerate(slots):
        s=str(sl.get_editor_property('imported_material_slot_name'))
        if s in ad:mat=ad[s]
        elif s in ('Edge','Carbon','Graphite'):mat=load(dream+'/KilnFoundry/Materials/MI_KG_'+s)
        elif s in ('ShopGlass','RoomGlass','SleepGlass'):mat=load(dream+'/Materials/MI_'+s)
        elif s=='Decal':mat=surfaces['Stock']
        else:mat=load(dream+'/Materials/M_'+s)
        sl.material_interface=mat;slots[i]=sl
    model.static_materials=slots;save(model)
from halogen_materials import build as build_optics
build_optics(globals())
from ward_power import glazing
glazing(globals())
from transit_mist import build as build_fog
build_fog(globals())
from rail_finish import build as build_finishes
build_finishes(globals())
material('M_NightWardAir')
m.set_editor_property('material_domain',u.MaterialDomain.MD_POST_PROCESS)
m.set_editor_property('blendable_location',u.BlendableLocation.BL_SCENE_COLOR_AFTER_TONEMAPPING)
aerial=custom(Path(__file__).with_name('city_air.ush').read_text(),dict(
    Scene=node(u.MaterialExpressionSceneTexture,scene_texture_id=u.SceneTextureId.PPI_POST_PROCESS_INPUT0),
    Depth=node(u.MaterialExpressionSceneDepth),Cam=node(u.MaterialExpressionCameraPositionWS),
    ToCamera=node(u.MaterialExpressionCameraVectorWS),Sec=clock()),3)
prop(aerial,'EMISSIVE_COLOR');done()
print('TRANSIT MATERIALS READY')

