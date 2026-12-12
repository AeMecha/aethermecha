"""Build a room-bounded, depth-tested scattering material and an unlit stage masking flat."""
import unreal as u
E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools();L=u.MaterialEditingLibrary
B='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/Light'
p=B+'/M_PrimeFloorBanks'
m=E.load_asset(p) if E.does_asset_exist(p) else E.duplicate_asset('/Game/AetherMecha/Materials/TheRuby/M_TheRuby_SuspendedHaze',p)
def custom(node):
 if isinstance(node,u.MaterialExpressionCustom):return node
 return next((r for child in L.get_inputs_for_material_expression(m,node) if (r:=custom(child)) is not None),None)
field=custom(L.get_material_property_input_node(m,u.MaterialProperty.MP_OPACITY))
assert field
field.set_editor_property('code',"""
if (Facing>0) return 0;
float3 ray=normalize(P-E);
float3 inv=sign(ray+1.e-8)/max(abs(ray),.00001);
float3 a=(float3(2580,-1040,3)-E)*inv,b=(float3(5150,1030,888)-E)*inv;
float3 nearp=min(a,b),farp=max(a,b);
float start=max(0.,max(nearp.x,max(nearp.y,nearp.z)));
float stop=min(min(farp.x,min(farp.y,farp.z)),SceneZ*length(P-E)/max(PixZ,.01));
float span=max(0.,stop-start);if(span<.05)return 0;
float dt=span/64.,tr=1.;float3 sum=0;
[loop] for(int i=0;i<64;i++){
 float3 w=E+ray*(start+(i+.5)*dt);
 float border=smoothstep(0.,160.,min(min(w.x-2580.,5150.-w.x),min(w.y+1040.,1030.-w.y)))*(1.-smoothstep(730.,888.,w.z));
 float2 uv=w.xy*float2(.0014,.0011)+float2(.008,-.005)*T;
 float coarse=Texture2DSampleLevel(Noise,NoiseSampler,uv+w.z*.0008,0).r;
 float curl=Texture2DSampleLevel(Noise,NoiseSampler,uv*2.7+float2(-.017,.011)*T+coarse*.41+w.z*.002,0).r;
 float rolling=smoothstep(.16,.85,.65*coarse+.35*curl);
 float top=49.+70.*rolling+10.*sin(w.x*.006+w.y*.004+T*.11);
 float bank=(1.-smoothstep(8.,top,w.z))*(.41+rolling*.96);
 float thin=.00016*(.77+.23*coarse);
 float thick=.0094*bank;
 float d=border*(thin+thick);
 float3 bankColor=lerp(float3(.15,.0018,.006),float3(.50,.014,.028),rolling);
 float3 c=(thin*float3(.155,.031,.055)+thick*bankColor)/(thin+thick+.000001);
 float alpha=1.-exp(-d*dt);
 sum+=tr*c*alpha;tr*=1.-alpha;
 if(tr<.015)break;
}
float opacity=1.-tr;return float4(sum/max(opacity,1.e-5),opacity);
""");L.recompile_material(m);assert E.save_loaded_asset(m,False)
name='M_PA_BlackVelour';p=B+'/'+name
black=E.load_asset(p) if E.does_asset_exist(p) else T.create_asset(name,B,u.Material,u.MaterialFactoryNew())
L.delete_all_material_expressions(black);black.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
black.set_editor_property('two_sided',True)
v=L.create_material_expression(black,u.MaterialExpressionConstant);v.r=0.000003
L.connect_material_property(v,'',u.MaterialProperty.MP_EMISSIVE_COLOR);L.recompile_material(black);assert E.save_loaded_asset(black,False)
print('FLOOR_FOG_READY')
# A variable-density black scrim behind the host allows the same turbine to appear through the title fade.
name='M_PA_OpticalScrim';p=B+'/'+name
scrim=E.load_asset(p) if E.does_asset_exist(p) else T.create_asset(name,B,u.Material,u.MaterialFactoryNew())
L.delete_all_material_expressions(scrim)
scrim.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
scrim.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
density=L.create_material_expression(scrim,u.MaterialExpressionScalarParameter)
density.set_editor_property('parameter_name','Density');density.set_editor_property('default_value',0.)
L.connect_material_property(density,'',u.MaterialProperty.MP_OPACITY)
L.recompile_material(scrim);assert E.save_loaded_asset(scrim,False)
# Carry the optical fade through the floor bank, including the air above it.
alpha=L.get_material_property_input_node(m,u.MaterialProperty.MP_OPACITY)
if not isinstance(alpha,u.MaterialExpressionMultiply) or not any(isinstance(e,u.MaterialExpressionScalarParameter) for e in L.get_inputs_for_material_expression(m,alpha)):
 gate=L.create_material_expression(m,u.MaterialExpressionScalarParameter);gate.set_editor_property('parameter_name','HouseAtmosphere');gate.set_editor_property('default_value',1.)
 mul=L.create_material_expression(m,u.MaterialExpressionMultiply)
 # The custom node emits RGBA. Preserve the existing material graph's opacity channel.
 L.connect_material_expressions(alpha,'',mul,'A');L.connect_material_expressions(gate,'',mul,'B')
 L.connect_material_property(mul,'',u.MaterialProperty.MP_OPACITY)
 L.recompile_material(m);assert E.save_loaded_asset(m,False)
