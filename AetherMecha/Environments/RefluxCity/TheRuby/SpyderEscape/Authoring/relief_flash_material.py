"""Backlit powder flare, for the insert photographed almost along the barrel."""
import unreal as u
D='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief';n='M_Line_FlashPetals';E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools();L=u.MaterialEditingLibrary
m=E.load_asset(D+'/'+n) if E.does_asset_exist(D+'/'+n) else T.create_asset(n,D,u.Material,u.MaterialFactoryNew());L.delete_all_material_expressions(m);m.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE);m.set_editor_property('two_sided',True);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
uv=L.create_material_expression(m,u.MaterialExpressionTextureCoordinate);ex=L.create_material_expression(m,u.MaterialExpressionCustom)
f=u.CustomInput();f.set_editor_property('input_name','UV');ex.set_editor_property('inputs',[f]);ex.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
ex.set_editor_property('code',"""float2 p=(UV-.5)*2;float a=atan2(p.y,p.x);float r=length(p);
float petal=pow(max(0.,cos(5.*a+.52*sin(3.*a)+.38*sin(10.*r))),5.);
float spokes=pow(max(0.,cos(9.*a+1.2*sin(2.*a))),19.);
float n=.55+.45*sin(17.*p.x+3.*sin(23.*p.y))*cos(16.*p.y-3.*sin(8.*p.x));
float body=1.-smoothstep(.045,.21+.57*petal,n*.13+r);
float flame=pow(body,1.5);float halo=.38*exp(-5.5*r)*(1.-smoothstep(.75,1.,r));
float core=exp(-14.*r);float s=spokes*exp(-5.*r)*(1.-smoothstep(.68,.91,r));
return float3(12.,3.5,.55)*flame+float3(8.,7.,4.8)*core+float3(2.6,.51,.07)*(halo+s);""")
assert L.connect_material_expressions(uv,'',ex,'UV');assert L.connect_material_property(ex,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
v=L.create_material_expression(m,u.MaterialExpressionConstant);v.set_editor_property('r',1.);L.connect_material_property(v,'',u.MaterialProperty.MP_OPACITY);L.recompile_material(m);assert E.save_loaded_asset(m,False);print('EX47 SUCCESS')

