"""Shot-local glass, illuminated print and atmospheric perspective."""
def build(root,P,B,asset,import_file,load,save,u,M):
    from pathlib import Path
    props=u.MaterialProperty
    def mat(name):
        m=asset(name,u.Material,u.MaterialFactoryNew())
        M.delete_all_material_expressions(m)
        return m
    def node(m,cls,**settings):
        n=M.create_material_expression(m,cls)
        for k,v in settings.items():n.set_editor_property(k,v)
        return n
    def shader(m,src,inputs):
        n=node(m,u.MaterialExpressionCustom,code=src,output_type=u.CustomMaterialOutputType.CMOT_FLOAT3)
        names=[]
        for label in inputs:
            c=u.CustomInput();c.set_editor_property('input_name',label);names.append(c)
        n.set_editor_property('inputs',names)
        for label,expr in inputs.items():assert M.connect_material_expressions(expr,'',n,label)
        assert M.connect_material_property(n,'',props.MP_EMISSIVE_COLOR)
    def scalar(m,v,prop):
        assert M.connect_material_property(node(m,u.MaterialExpressionConstant,r=v),'',prop)
    def end(m):
        M.recompile_material(m);save(m)
    glass=mat('M_InhabitedGlazing')
    style=node(glass,u.MaterialExpressionScalarParameter,parameter_name='Plan',default_value=0.)
    shader(glass,(root/'Authoring/windows.ush').read_text(),dict(Pos=node(glass,u.MaterialExpressionWorldPosition),N=node(glass,u.MaterialExpressionVertexNormalWS),Type=style))
    base=node(glass,u.MaterialExpressionConstant3Vector,constant=u.LinearColor(.024,.051,.060,1))
    M.connect_material_property(base,'',props.MP_BASE_COLOR)
    scalar(glass,.31,props.MP_ROUGHNESS);scalar(glass,.42,props.MP_METALLIC);end(glass)
    for name,kind in [('OfficeGlass',0),('LeaseGlass',1)]:
        mi=asset('MI_'+name,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
        M.set_material_instance_parent(mi,glass);M.set_material_instance_scalar_parameter_value(mi,'Plan',kind)
        M.update_material_instance(mi);save(mi)
    m=mat('M_VesperAirDisplay')
    # Two independent layers keep the original character portrait and the print editable.
    poster=import_file(root/'Source/T_VesperPrint.png','T_VesperPrint')
    portrait=import_file(root.parents[3]/'Characters/Neoma/Renders/Unreal_Portrait.png','T_VesperPortrait')
    m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    shader(m,"""
float2 faceUV=float2((UV.x-.52)*.91+.48,(UV.y-.45)*1.34+.51);
float3 face=Texture2DSample(Face,FaceSampler,saturate(faceUV)).rgb;
float y=dot(face,float3(.26,.60,.14));
float exposure=.89+.08*sin(Sec*.73);
float3 image=lerp(float3(.008,.027,.044),float3(.33,1.35,1.65),smoothstep(.055,.72,y))*exposure;
float4 print=Texture2DSample(Print,PrintSampler,UV);
float3 ink=print.rgb*float3(.94,1.37,1.5);
float scan=1.-.038*(.5+.5*cos(6.283*(UV.y*148.-Sec*.31)))*(1.-smoothstep(.1,.45,fwidth(UV.y)*148.));
float sweep=.05*exp(-abs(frac(Sec*.068)-UV.y)*40.);
return (lerp(image,ink,print.a)+sweep*float3(.08,.55,.64))*scan;
""",dict(UV=node(m,u.MaterialExpressionTextureCoordinate),Face=node(m,u.MaterialExpressionTextureObject,texture=portrait),
             Print=node(m,u.MaterialExpressionTextureObject,texture=poster),Sec=node(m,u.MaterialExpressionCollectionParameter,collection=load(B+'/MPC_NightBroadcast'),parameter_name='OnAirSeconds')))
    end(m)
    dial=mat('M_KilnPressure')
    dial.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    sheet=import_file(root/'Source/T_KilnPressure.png','T_KilnPressure')
    shader(dial,"float3 ink=Texture2DSample(Print,PrintSampler,UV).rgb; float ch=exp(-abs(frac(Sec*.13)-UV.x)*19.)*smoothstep(.52,.59,UV.y)*(1.-smoothstep(.66,.70,UV.y));return ink*(1.65+.6*ch);",dict(UV=node(dial,u.MaterialExpressionTextureCoordinate),Print=node(dial,u.MaterialExpressionTextureObject,texture=sheet),Sec=node(dial,u.MaterialExpressionCollectionParameter,collection=load(B+'/MPC_NightBroadcast'),parameter_name='OnAirSeconds')))
    end(dial)
    air=mat('M_CondenserWardAir')
    air.set_editor_property('material_domain',u.MaterialDomain.MD_POST_PROCESS)
    air.set_editor_property('blendable_location',u.BlendableLocation.BL_SCENE_COLOR_AFTER_TONEMAPPING)
    shader(air,"""
float3 r=-normalize(Ray);float d=min(100000.,Depth)/max(.65,dot(r,ResolvedView.ViewForward));
float3 mid=Cam+r*min(d*.54,26000.);
float shaft=.88+.12*sin(mid.x*.00011+mid.z*.00019);
float t=exp(-max(0.,d-1650.)*.000027*shaft);
float deck=exp(-abs(mid.z-2600.)/7100.);
float3 source=float3(.006,.017,.030)*(.65+.48*deck);
// Sequencer fades the scene before this display-space scatter. Fade the additive air on the same keys.
float frame=Sec*24.-677.;
float visibility=1.-.19*saturate((frame-487.)/7.)-.62*saturate((frame-494.)/6.)-.19*saturate((frame-500.)/3.);
return Scene.rgb*lerp(.25,1.,t)+source*(1.-t)*saturate(visibility);
""",dict(Scene=node(air,u.MaterialExpressionSceneTexture,scene_texture_id=u.SceneTextureId.PPI_POST_PROCESS_INPUT0),
             Sec=node(air,u.MaterialExpressionCollectionParameter,collection=load(B+'/MPC_NightBroadcast'),parameter_name='OnAirSeconds'),Depth=node(air,u.MaterialExpressionSceneDepth),Ray=node(air,u.MaterialExpressionCameraVectorWS),Cam=node(air,u.MaterialExpressionCameraPositionWS)))
    end(air)
    return air
