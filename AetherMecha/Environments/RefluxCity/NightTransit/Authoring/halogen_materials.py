"""Re-lamp the Azure Gate reflector pair and its participating air in the night local."""
from pathlib import Path
from night_optics import shader_blue
def build(g):
    u,E,M,B,dream,load,save=[g[k] for k in ('u','E','M','B','dream','load','save')]
    mp=g['mp']
    def fork(name,source):
        target=B+'/'+name
        mat=load(target) if E.does_asset_exist(target) else E.duplicate_asset(dream+'/AzureGate/Materials/'+source,target)
        driver=M.get_material_property_input_node(mat,u.MaterialProperty.MP_EMISSIVE_COLOR)
        assert isinstance(driver,u.MaterialExpressionCustom)
        return mat,driver
    lens,n=fork('M_NightHalogenLens','M_Azure_HeadlightLens')
    n.set_editor_property('code',"""float2 q=UV*2.-1.;float rr=dot(q,q),r=sqrt(rr);
float rib=.58+.25*cos(54.*r)+.17*cos(q.x*67.+sin(11.*q.y));
return float3(.27,.115,.033)+float3(2.15,1.18,.31)*exp(-2.9*rr)+
float3(3.55,2.41,1.05)*exp(-8.*rr)+float3(.25,.16,.063)*rib*smoothstep(.05,.36,r);""")
    M.recompile_material(lens);save(lens)
    mat,n=fork('M_NightHalogenAir','M_Azure_TwinBeams')
    src=(Path(__file__).resolve().parents[2]/'OpeningDream/Authoring/AzureGate/reflectors.ush').read_text()
    src=src[:src.index('RailScatter F;')].replace('float3(.19,.60,1.05)','float3(1.95,1.33,.55)').replace('float3(.014,.106,.37)','float3(.38,.208,.065)')
    n.set_editor_property('code',src+"""
RailScatter F;
float3 ray=normalize(P-Cam);
if(Face>0.)return 0.;
float3 relative=(Cam-LocalX)*.01;
float limit=Depth*.01/max(.02,dot(ray,ResolvedView.ViewForward));
float3 bulb=float3(-13.97,0.,.90);
return 1.23*(F.lamp(relative-bulb-float3(0.,-1.43,0.),ray,normalize(float3(1.,-.020,-.040)),limit,T)+
             F.lamp(relative-bulb-float3(0.,1.43,0.),ray,normalize(float3(1.,.020,-.040)),limit,T));""")
    def connect(cl,port,**kw):
        expr=M.create_material_expression(mat,cl)
        for k,v in kw.items():expr.set_editor_property(k,v)
        assert M.connect_material_expressions(expr,'',n,port)
    connect(u.MaterialExpressionObjectPositionWS,'LocalX')
    connect(u.MaterialExpressionCollectionParameter,'T',collection=mp,parameter_name='OnAirSeconds')
    M.recompile_material(mat);save(mat)
    g['material']('M_NightSaloonTube')
    g['m'].set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    driver=g['custom']('float blue='+shader_blue()+''';float x=P.x-340.*Sec-37.*sin(.13*Sec);float t=Sec-.12*clamp(floor((470.-x)/955.),0.,2.);
float current=1.-.81*smoothstep(21.82,22.19,t)*(1.-smoothstep(22.79,23.65,t));
return current*lerp(float3(.78,1.48,2.95),float3(.22,1.02,3.37),blue);''',{'P':g['node'](u.MaterialExpressionWorldPosition),'Sec':g['clock']()},3)
    g['prop'](driver,'EMISSIVE_COLOR');g['done']()

