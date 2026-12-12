import unreal as u
B='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/PortraitReview/Materials'
L=u.MaterialEditingLibrary
for who in ('Jay','Lhaeira'):
    m=u.load_asset(B+'/M_'+who+'_Iris')
    orig=[o for o in u.ObjectIterator(u.MaterialExpression) if o.get_outer()==m]
    ts=next((n for n in orig if isinstance(n,u.MaterialExpressionTangentOutput)),None)
    if who=='Lhaeira':
        # Her luminous iris uses the surface's geometric plane. An explicit second
        # plane washes crimson out under the forest key in this Substrate project.
        if ts is not None:L.delete_material_expression(m,ts)
        for n in orig:
            if isinstance(n,u.MaterialExpressionCustom) and str(n.get_editor_property('desc'))=='Unperturbed iris plane in world space':L.delete_material_expression(m,n)
        L.recompile_material(m);assert u.EditorAssetLibrary.save_loaded_asset(m,False)
        continue
    if ts is None:
        ts=L.create_material_expression(m,u.MaterialExpressionTangentOutput)
        plane=L.create_material_expression(m,u.MaterialExpressionCustom)
        plane.set_editor_property('desc','Unperturbed iris plane in world space')
        plane.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
        plane.set_editor_property('code','return normalize(TransformTangentVectorToWorld(Parameters.TangentToWorld,float3(0,0,1)));')
        assert L.connect_material_expressions(plane,'',ts,'')
    if who=='Jay':
        tint=next(n for n in orig if isinstance(n,u.MaterialExpressionCustom) and str(n.get_editor_property('desc'))=='Iris fibres and limbal ring')
        tint.set_editor_property('code','''float2 q=float2((frac(UV.x*2)-.5)/.233,(UV.y-.5)/.260);
float r=length(q);float a=atan2(q.y,q.x);
float rings=smoothstep(.24,.40,r)*(1-smoothstep(.86,1.0,r));
float fibres=sin(97*a+4*sin(13*a)+r*5)*.065+sin(53*a-r*12)*.045;
float3 pigment=lerp(C,pow(max(C,.00001),.79)*float3(.87,1.10,1.26),rings);
return pigment*(1+fibres*rings)*(1-.20*smoothstep(.77,.98,r));''')
    L.recompile_material(m);assert u.EditorAssetLibrary.save_loaded_asset(m,False)
print('IRIS PLANES READY')
