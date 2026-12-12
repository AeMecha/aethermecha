"""Optics, chipped enamel and water for the Lantern service loader."""
from pathlib import Path
import unreal as u
B='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
folder=B+'/Materials';E=u.EditorAssetLibrary;lib=u.MaterialEditingLibrary;tools=u.AssetToolsHelpers.get_asset_tools()
def build(only=None):
 if only is None or 'UnitID' in only:
  texture=u.AssetImportTask();texture.filename=str(Path(__file__).resolve().parents[1]/'Source/Walker/T_LanternTag.png');texture.destination_path=folder;texture.automated=True;texture.replace_existing=True;texture.save=True;tools.import_asset_tasks([texture])
 for name in ('UnitID','LoaderArmor','WorkLens','Telemetry','Ochre','SumpWater','LoaderGlass','AmberAir','BayMist'):
    if only is not None and name not in only:continue
    path=folder+'/M_'+name;m=E.load_asset(path) if E.does_asset_exist(path) else tools.create_asset('M_'+name,folder,u.Material,u.MaterialFactoryNew())
    lib.delete_all_material_expressions(m)
    def node(cls,**kw):
        n=lib.create_material_expression(m,cls)
        for k,v in kw.items():n.set_editor_property(k,v)
        return n
    def custom(code,params,dims):
        n=node(u.MaterialExpressionCustom,code=code,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(dims)))
        pins=[]
        for k in params:
            p=u.CustomInput();p.set_editor_property('input_name',k);pins.append(p)
        n.set_editor_property('inputs',pins)
        for k,p in params.items():assert lib.connect_material_expressions(p,'',n,k)
        return n
    def prop(n,k):assert lib.connect_material_property(n,'',getattr(u.MaterialProperty,'MP_'+k))
    def val(x):return node(u.MaterialExpressionConstant,r=x)
    time=node(u.MaterialExpressionCollectionParameter,collection=E.load_asset(folder+'/MPC_Opening'),parameter_name='Seconds')
    uv=node(u.MaterialExpressionTextureCoordinate)
    if name in ('WorkLens','Telemetry'):
        col='float3(8.4,3.9,.95)*smoothstep(33.28,33.81,T)+float3(.026,.014,.006)' if name=='WorkLens' else 'float3(.08,1.95,2.7)*smoothstep(32.82,33.21,T)*(.87+.13*sin(110.*UV.y-3*T))'
        if name=='Telemetry':
            m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED);prop(custom('return step(32.82,T);',dict(T=time),1),'OPACITY_MASK')
        prop(custom('return '+col+';',dict(T=time,UV=uv),3),'EMISSIVE_COLOR')
        prop(val(.29),'ROUGHNESS')
    if name=='UnitID':
        tex=node(u.MaterialExpressionTextureSample,texture=E.load_asset(folder+'/T_LanternTag'));prop(tex,'BASE_COLOR');prop(val(.48),'ROUGHNESS');prop(val(.52),'METALLIC')
    if name=='LoaderArmor':
        tx=E.load_asset('/Game/AetherMecha/Environments/RefluxCity/JaysQuarters/Textures/T_Q_IronColor')
        prop(custom('float g=Texture2DSample(I,ISampler,UV*2.2).r;float v=Texture2DSample(I,ISampler,UV*.42+.16).r;return lerp(float3(.021,.027,.030),float3(.083,.071,.052),saturate(2.4*g+.37*v))+.095*smoothstep(.45,.72,g);',dict(UV=uv,I=node(u.MaterialExpressionTextureObject,texture=tx)),3),'BASE_COLOR')
        prop(val(.52),'METALLIC');prop(val(.47),'ROUGHNESS')
    if name=='Ochre':
        tx=E.load_asset('/Game/AetherMecha/Environments/RefluxCity/JaysQuarters/Textures/T_Q_IronColor')
        prop(custom('float v=Texture2DSample(I,ISampler,UV*3.1).r;float scratch=smoothstep(.51,.73,v)+.27*pow(abs(sin((UV.x+.032*sin(UV.y*17.))*325.)),170.);return lerp(float3(.37,.115,.017)*(.65+v),float3(.091,.093,.084),saturate(scratch));',dict(UV=uv,I=node(u.MaterialExpressionTextureObject,texture=tx)),3),'BASE_COLOR')
        prop(val(.45),'METALLIC');prop(val(.42),'ROUGHNESS')
    if name=='SumpWater':
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
        m.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
        p=node(u.MaterialExpressionWorldPosition);v=node(u.MaterialExpressionCameraVectorWS)
        # Still runoff catches the work lamps. Its surface has no footfall-driven displacement or light.
        xy='float2 xy=P.xy*.01-float2(-54.8,93.);'
        prop(custom(xy+'float2 b=(xy-float2(.12,-1.8))/float2(1.98,1.91);float a=atan2(b.y,b.x);float r=length(b)/(1.+.079*sin(5.*a)+.048*cos(9.*a));return (1.-smoothstep(.78,1.,r))*(.40+.29*pow(1.-abs(V.z),2.));',dict(P=p,V=v),1),'OPACITY')
        prop(custom(xy+'return normalize(float3(.008*sin(9.*xy.y+.6*xy.x),.007*sin(6.7*xy.x),1.));',dict(P=p),3),'NORMAL')
        prop(node(u.MaterialExpressionConstant3Vector,constant=u.LinearColor(.025,.032,.038,1)),'BASE_COLOR');prop(val(.14),'ROUGHNESS');prop(val(.52),'METALLIC')
    if name=='LoaderGlass':
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);m.set_editor_property('two_sided',True);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        pars=dict(N=node(u.MaterialExpressionVertexNormalWS),V=node(u.MaterialExpressionCameraVectorWS))
        common='float3 r=reflect(-normalize(V),normalize(N));float f=pow(1.-abs(dot(normalize(V),normalize(N))),2.);float band=exp(-pow((r.z+.34*r.x-.54)/.050,2.));'
        prop(custom(common+'return float3(.028,.058,.078)+f*float3(.08,.11,.13)+band*float3(.33,.23,.14);',pars,3),'EMISSIVE_COLOR')
        prop(custom(common+'return .13+.31*f+.13*band;',pars,1),'OPACITY')
    if name=='BayMist':
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);m.set_editor_property('two_sided',True)
        m.set_editor_property('disable_depth_test',True);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        code=Path(__file__).with_name('bay_mist_field.ush').read_text()+Path(__file__).with_name('bay_drift.ush').read_text()
        pars=dict(Face=node(u.MaterialExpressionTwoSidedSign),P=node(u.MaterialExpressionWorldPosition),Cam=node(u.MaterialExpressionCameraPositionWS),C=node(u.MaterialExpressionActorPositionWS),Depth=node(u.MaterialExpressionSceneDepth),T=time)
        rgba=custom(code,pars,4)
        for channels,mp in [(dict(r=True,g=True,b=True,a=False),'EMISSIVE_COLOR'),(dict(r=False,g=False,b=False,a=True),'OPACITY')]:
            mask=node(u.MaterialExpressionComponentMask,**channels);assert lib.connect_material_expressions(rgba,'',mask,'');prop(mask,mp)
    if name=='AmberAir':
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE);m.set_editor_property('two_sided',True);m.set_editor_property('disable_depth_test',True);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        # Use the same analytical integration as the locomotive; the origin and axis follow each lamp.
        code=Path(__file__).with_name('headlamp_scatter.ush').read_text().split('RailScatter F;')[0].replace('27.6','12.').replace('15.,12.','7.,12.').replace('float3(.39,.62,.78)','float3(1.,.44,.116)').replace('sum*.152','sum*.56')
        code=Path(__file__).with_name('bay_mist_field.ush').read_text()+code.replace('float limit,float clock)','float limit,float clock,float3 lampBase)')
        # Use the same moving density in the lit shaft and the surrounding unlit air.
        i=code.index('float texture=');j=code.index('sum+=',i)
        code=code[:i]+'BayMistField medium;float texture=.24+1.75*medium.density(p+lampBase,clock);'+code[j:]
        code+='''RailScatter F;if(Face>0.)return 0.;float3 ray=normalize(P-Cam);float limit=Depth*.01/max(.02,dot(ray,ResolvedView.ViewForward));
return smoothstep(33.28,33.81,T)*F.lamp((Cam-C)*.01,ray,normalize(Axis),limit,T,C*.01-float3(-54.8,93.,-29.02));'''
        pars=dict(Face=node(u.MaterialExpressionTwoSidedSign),Axis=node(u.MaterialExpressionObjectOrientation),P=node(u.MaterialExpressionWorldPosition),Cam=node(u.MaterialExpressionCameraPositionWS),C=node(u.MaterialExpressionActorPositionWS),Depth=node(u.MaterialExpressionSceneDepth),T=time)
        prop(custom(code,pars,3),'EMISSIVE_COLOR');prop(val(1.),'OPACITY')
    lib.layout_material_expressions(m);lib.recompile_material(m);assert E.save_loaded_asset(m,False)

