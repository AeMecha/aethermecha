"""Finish red-dominant highlights after the filmic transform, retaining the detail in the blue channel."""
import unreal as u
e=u.EditorAssetLibrary;ml=u.MaterialEditingLibrary
folder='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/Light'
def asset(name,cls,factory):
 path=folder+'/'+name
 return e.load_asset(path) if e.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset(name,folder,cls,factory)
m=asset('M_RubyHighlightPrint',u.Material,u.MaterialFactoryNew())
ml.delete_all_material_expressions(m)
m.set_editor_property('material_domain',u.MaterialDomain.MD_POST_PROCESS)
m.set_editor_property('blendable_location',u.BlendableLocation.BL_SCENE_COLOR_AFTER_TONEMAPPING)
sample=ml.create_material_expression(m,u.MaterialExpressionSceneTexture);sample.set_editor_property('scene_texture_id',u.SceneTextureId.PPI_POST_PROCESS_INPUT0)
amount=ml.create_material_expression(m,u.MaterialExpressionScalarParameter)
amount.set_editor_property('parameter_name','PrintStrength');amount.set_editor_property('default_value',0.)
grade=ml.create_material_expression(m,u.MaterialExpressionCustom);args=[]
for name in ('SceneColor','Strength'):
 i=u.CustomInput();i.set_editor_property('input_name',name);args.append(i)
grade.set_editor_property('inputs',args);grade.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
grade.set_editor_property('code',"""
float3 c=max(SceneColor.rgb,0.);
float red=smoothstep(.018,.26,c.r-max(.80*c.g,.53*c.b));
float detail=max(0.,c.b-.12*c.r);
float r=.95*c.r+.085*detail;
float3 printColor=float3(r/(1.+.18*r),.73*c.g+.16*detail+.034*c.r,.15*c.b+.018*c.r);
return lerp(c,printColor,saturate(Strength)*red);
""")
assert ml.connect_material_expressions(sample,'Color',grade,'SceneColor')
assert ml.connect_material_expressions(amount,'',grade,'Strength')
assert ml.connect_material_property(grade,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
ml.recompile_material(m);assert e.save_loaded_asset(m,False)
mi=asset('MI_RubyHighlightPrint',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
ml.set_material_instance_parent(mi,m);ml.set_material_instance_scalar_parameter_value(mi,'PrintStrength',1.)
ml.update_material_instance(mi);assert e.save_loaded_asset(mi,False)
