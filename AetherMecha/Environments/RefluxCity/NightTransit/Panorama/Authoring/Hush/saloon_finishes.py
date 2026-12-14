from stagekit import *
P=b.PROP
def finishes():
    mats={}
    for tag,albedo,lo,span,freq,relief,metal,tex in [
        ('Wool',(.057,.030,.043),.57,.30,3.8,.85,0,'Canvas'),
        ('Welt',(.021,.009,.012),.38,.22,4,.4,0,'Canvas'),
        ('Twine',(.19,.108,.069),.5,.23,3,.5,0,'Canvas'),
        ('Tread',(.032,.042,.047),.35,.27,1.7,.51,0,'Iron'),
        ('Hull',(.134,.175,.167),.27,.27,.82,.24,.18,'Iron'),
        ('Spare',(.246,.262,.224),.34,.29,.93,.29,.12,'Iron'),
        ('Frame',(.039,.064,.069),.24,.32,1.17,.38,.38,'Iron'),
        ('Bottle',(.036,.094,.096),.20,.32,.68,.24,.19,'Iron'),
        ('Lacquer',(.134,.045,.033),.25,.27,.83,.31,.23,'Iron')]:
        m=b.asset(G,'MI_'+tag,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew)
        M.set_material_instance_parent(m,load(b.D+'/M_SurfaceFinish'))
        M.set_material_instance_vector_parameter_value(m,'Albedo',b.COLOR(*albedo,1))
        for k,v in zip(['Minimum roughness','Roughness spread','Repeat','Relief scale','Metal'],[lo,span,freq,relief,metal]):
            M.set_material_instance_scalar_parameter_value(m,k,v)
        for k,t in [('Breakup','Rough'),('Relief','Normal')]:
            tx=load(b.Q+tex+t)
            assert tx
            M.set_material_instance_texture_parameter_value(m,k,tx)
        M.update_material_instance(m)
        b.save(m)
        mats[tag]=m
    for tag,rgb in {'Stop':(4.8,.056,.024),'Milk':(1.55,2.46,2.67),'Pearl':(3.8,3.54,2.97),'Ember':(3.8,1.28,.27),'Mint':(.19,2.23,1.76),'Pilot':(9.,6.1,2.8)}.items():
        m=b.asset(G,'M_'+tag,u.Material,u.MaterialFactoryNew)
        n=M.get_material_property_input_node(m,P.MP_EMISSIVE_COLOR)
        if not n:
            m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
            n=b.expr(m,u.MaterialExpressionConstant3Vector,-300,0,constant=b.COLOR(*rgb,1))
            assert M.connect_material_property(n,'',P.MP_EMISSIVE_COLOR)
        else:n.set_editor_property('constant',b.COLOR(*rgb,1))
        M.recompile_material(m)
        b.save(m)
        mats[tag]=m
    m=b.dup(BASE+'/M_LowerLineDoublePane',G+'/M_Laminate')
    M.get_material_property_input_node(m,P.MP_SPECULAR).set_editor_property("r",.92)
    # Metric UVs, low film haze along the lower seal. E and W stay in world space.
    mist='float mist=pow(saturate((abs(U.y+.446)-.45)*4.4+.17*(R.r-.45)),3.);'
    M.get_material_property_input_node(m,P.MP_ROUGHNESS).set_editor_property('code',mist+'return .064+.105*R.r+.21*mist;')
    M.get_material_property_input_node(m,P.MP_OPACITY).set_editor_property('code',mist+'return .183+.54*F+.19*mist;')
    n=M.get_material_property_input_node(m,P.MP_EMISSIVE_COLOR)
    n.set_editor_property('code',"""
// Faint rear surface return through the laminate. No time node or animated UVs.
float t=361./max(.24,abs(E.y));
float x=W.x-E.x*t, z=W.z-E.z*t;
float stepA=1.-smoothstep(.28,.392,abs(frac((x+30.)/328.)-.5));
float mask=1.-smoothstep(.075,.11,abs(frac(x/84.)-.5));
float lamp=exp(-abs(z-308.)/4.4)+.42*exp(-abs(z-292.)/2.4);
float kiosk=exp(-abs(z-245.)/85.)*exp(-abs(frac(x/531.)-.45)*14.);
float3 hue=lerp(float3(.23,.62,.76),float3(1.,.43,.126),saturate(1.-abs(x-7171.)/320.));
return (lamp*stepA*(.35+.46*mask)+.36*kiosk)*hue*(.36+F)*(.50+.72*R.r);
""")
    M.recompile_material(m)
    b.save(m)
    mats['Pane']=m
    return mats
