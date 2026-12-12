"""Opening-owned cab glazing, operating instruments, helmet visor and weathered train paint."""
from pathlib import Path
import unreal as u
d=Path(__file__).parent;b='/Game/AetherMecha/Environments/RefluxCity/OpeningDream';folder=b+'/Materials'
e=u.EditorAssetLibrary;L=u.MaterialEditingLibrary;tools=u.AssetToolsHelpers.get_asset_tools()
def build_train_materials():
    mats={}
    def node(cls,**kw):
        n=L.create_material_expression(m,cls,-300,0)
        for k,v in kw.items():n.set_editor_property(k,v)
        return n
    def pin(code,inputs,size):
        n=node(u.MaterialExpressionCustom,code=code,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(size)))
        pins=[]
        for name in inputs:
            p=u.CustomInput();p.set_editor_property('input_name',name);pins.append(p)
        n.set_editor_property('inputs',pins)
        for name,t in inputs.items():assert L.connect_material_expressions(t,'',n,name)
        return n
    def prop(v,k):assert L.connect_material_property(v,'',getattr(u.MaterialProperty,'MP_'+k))
    def component(v,alpha=False):
        n=node(u.MaterialExpressionComponentMask,r=not alpha,g=not alpha,b=not alpha,a=alpha)
        assert L.connect_material_expressions(v,'',n,'');return n
    def scalar(x):return node(u.MaterialExpressionConstant,r=x)
    for name in ('TrainLivery','TrainNickel','Windshield','CabHUD','CabRoute','PilotVisor'):
        path=folder+'/M_'+name
        m=e.load_asset(path) if e.does_asset_exist(path) else tools.create_asset('M_'+name,folder,u.Material,u.MaterialFactoryNew())
        L.delete_all_material_expressions(m)
        uv=node(u.MaterialExpressionTextureCoordinate)
        if name in ('TrainLivery','TrainNickel'):
            q='/Game/AetherMecha/Environments/RefluxCity/JaysQuarters/Textures/T_Q_Iron'
            data=pin((d/'rail_wear.ush').read_text(),dict(UV=uv,Iron=node(u.MaterialExpressionTextureObject,texture=e.load_asset(q+'Color')),Wear=node(u.MaterialExpressionTextureObject,texture=e.load_asset(q+'Rough')),Silver=scalar(float(name=='TrainNickel'))),4)
            col=component(data);prop(col,'BASE_COLOR');prop(component(data,True),'ROUGHNESS')
            prop(scalar(.83 if name=='TrainNickel' else .55),'METALLIC')
            # Soft ambient return from the canopy in this direct-lit underground set.
            prop(pin('return Color*(.12+.13*pow(1.-abs(dot(normalize(N),normalize(V))),2.));',dict(Color=col,N=node(u.MaterialExpressionVertexNormalWS),V=node(u.MaterialExpressionCameraVectorWS)),3),'EMISSIVE_COLOR')
        elif name in ('CabHUD','CabRoute'):
            m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED);m.set_editor_property('two_sided',True);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
            data=pin((d/'cab_hud.ush').read_text(),dict(UV=uv,Side=node(u.MaterialExpressionTwoSidedSign),Route=scalar(float(name=='CabRoute')),T=node(u.MaterialExpressionCollectionParameter,collection=e.load_asset(folder+'/MPC_Opening'),parameter_name='Seconds')),4)
            prop(component(data),'EMISSIVE_COLOR');prop(component(data,True),'OPACITY_MASK')
        else:
            m.set_editor_property('two_sided',True)
            windshield=name=='Windshield'
            if windshield:
                m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
            pins=dict(N=node(u.MaterialExpressionVertexNormalWS),V=node(u.MaterialExpressionCameraVectorWS))
            data=pin('float3 r=reflect(-normalize(V),normalize(N));float fres=pow(1.-abs(dot(normalize(N),normalize(V))),2.4);float highlight=exp(-pow((r.z+.21*r.y-.62)/.053,2.));float rim=exp(-pow((r.y+.24*r.x-.71)/.073,2.));return float4(float3(.013,.028,.036)+highlight*float3(.43,.55,.68)+rim*float3(.30,.16,.10)+fres*float3(.14,.21,.26),.082+.39*fres+.13*highlight);',pins,4)
            if windshield:
                m.set_editor_property('two_sided',False)
                m.set_editor_property('translucency_pass',u.MaterialTranslucencyPass.MTP_BEFORE_DOF)
                # Optical scatter is confined to the front glazing. Screen-space
                # taps shrink with distance so remote trams retain their silhouettes.
                depth=node(u.MaterialExpressionPixelDepth);taps={}
                from math import cos,sin,pi
                for i in range(9):
                    a=2*pi*(i-1)/8
                    dx=(cos(a)*.00215 if i else 0.);dy=(sin(a)*.00513 if i else 0.)
                    shift=pin(f'return float2({dx:.8f},{dy:.8f})*clamp(440./max(Z,1.),.035,1.);',{'Z':depth},2)
                    sample=node(u.MaterialExpressionSceneColor,input_mode=u.MaterialSceneAttributeInputMode.OFFSET_FRACTION)
                    assert L.connect_material_expressions(shift,'',sample,'')
                    taps['S'+str(i)]=sample
                taps.update(pins)
                glass=pin('float3 col=S0*.18+(S1+S2+S3+S4+S5+S6+S7+S8)*.1025;float3 n=normalize(N),v=normalize(V),r=reflect(-v,n);float f=pow(1.-saturate(dot(n,v)),2.3);float crown=exp(-pow((r.z+.13*r.y-.66)/.19,2.));float ribbon=exp(-pow((r.z+.16*r.y-.69)/.035,2.));float edge=exp(-pow((r.y+.24*r.x-.74)/.065,2.));float3 sky=float3(.048,.105,.16)+crown*float3(.19,.34,.49)+ribbon*float3(.33,.51,.63)+edge*float3(.21,.16,.13);return col*float3(.77,.87,.91)*(1.-.63*f-.20*crown)+sky*(.24+.79*f+.42*crown);',taps,3)
                prop(glass,'EMISSIVE_COLOR');prop(scalar(.92),'OPACITY')
            else:
                prop(component(data),'EMISSIVE_COLOR')
                prop(node(u.MaterialExpressionConstant3Vector,constant=u.LinearColor(.023,.034,.041,1)),'BASE_COLOR');prop(scalar(.19),'ROUGHNESS');prop(scalar(.62),'METALLIC')
        L.layout_material_expressions(m);L.recompile_material(m);assert e.save_loaded_asset(m,False);mats[name]=m
    return mats

