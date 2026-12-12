"""Room-local light scattering for the moving heads, depth tested against the dancers."""
import unreal as u
E=u.EditorAssetLibrary;L=u.MaterialEditingLibrary;T=u.AssetToolsHelpers.get_asset_tools()
folder='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/Light'
n='M_PrimeMovingHead';m=E.load_asset(folder+'/'+n) if E.does_asset_exist(folder+'/'+n) else T.create_asset(n,folder,u.Material,u.MaterialFactoryNew())
L.delete_all_material_expressions(m);m.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT);m.set_editor_property('two_sided',True);m.set_editor_property('disable_depth_test',True)
def node(cls):return L.create_material_expression(m,cls,0,0)
p=node(u.MaterialExpressionCustom);p.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT1)
nodes={'P':node(u.MaterialExpressionWorldPosition),'E':node(u.MaterialExpressionCameraPositionWS),'C':node(u.MaterialExpressionObjectPositionWS),'Axis':node(u.MaterialExpressionObjectOrientation),'Side':node(u.MaterialExpressionTwoSidedSign),'SceneZ':node(u.MaterialExpressionSceneDepth),'PixZ':node(u.MaterialExpressionPixelDepth),'Drive':node(u.MaterialExpressionScalarParameter)}
nodes['Drive'].set_editor_property('parameter_name','Drive');nodes['Drive'].set_editor_property('default_value',0.)
inputs=[]
for k in nodes:
 v=u.CustomInput();v.set_editor_property('input_name',k);inputs.append(v)
p.set_editor_property('inputs',inputs)
for k,v in nodes.items():assert L.connect_material_expressions(v,'',p,k)
p.set_editor_property('code',"""
if(Side>0 || Drive<0.001) return 0;
float3 ray=normalize(P-E), ax=normalize(Axis);
float center=dot(C-E,ray), t0=max(0.,center-640.), t1=min(center+640.,SceneZ*length(P-E)/max(PixZ,.1));
if(t1<=t0) return 0;
float3 from=E-C+ax*520.;
float3 across=ray-ax*dot(ray,ax),radial=from-ax*dot(from,ax);
float qa=dot(across,across),qb=dot(across,radial),qc=dot(radial,radial)-120.*120.;
float disc=qb*qb-qa*qc;
if(disc<0) return 0;
if(qa>.0001){t0=max(t0,(-qb-sqrt(disc))/qa);t1=min(t1,(-qb+sqrt(disc))/qa);}
if(t1<=t0) return 0;
float amount=0.,dt=(t1-t0)/20.;
[unroll] for(int i=0;i<20;i++){
 float3 pt=from+ray*(t0+(i+.5)*dt);float h=dot(pt,ax)/1040.;
 float edge=length(pt-ax*1040.*h)/max(2.,4.+105.*h);
 float skirt=1.-smoothstep(.18,1.,edge);
 amount+=skirt*skirt*smoothstep(0.,.025,h)*(1.-smoothstep(.78,1.,h))/(1.+4.*max(0.,h))*dt;
}
return saturate(1.-exp(-amount*.016))*Drive;
""")
color=node(u.MaterialExpressionVectorParameter);color.set_editor_property('parameter_name','Gel');color.set_editor_property('default_value',u.LinearColor(1,.24,.14,1))
assert L.connect_material_property(color,'',u.MaterialProperty.MP_EMISSIVE_COLOR) and L.connect_material_property(p,'',u.MaterialProperty.MP_OPACITY)
L.recompile_material(m);assert E.save_loaded_asset(m,False)
for name,rgb in [('Garnet',(2.6,.045,.09)),('Copper',(2.9,.74,.35))]:
 n='MI_PrimeBeam'+name;mi=E.load_asset(folder+'/'+n) if E.does_asset_exist(folder+'/'+n) else T.create_asset(n,folder,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
 L.set_material_instance_parent(mi,m);L.set_material_instance_vector_parameter_value(mi,'Gel',u.LinearColor(*rgb,1));assert E.save_loaded_asset(mi,False)
print('MOVING_HEAD_MATERIAL_READY')
