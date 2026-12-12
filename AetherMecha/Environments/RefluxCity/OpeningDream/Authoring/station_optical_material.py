"""Create the full-resolution air-light integration used in the close shots of the train."""
from pathlib import Path
import unreal as u
def build(name='M_HeadlampAir'):
    folder='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/Materials'
    editor=u.EditorAssetLibrary;lib=u.MaterialEditingLibrary
    is_beam=name=='M_HeadlampAir'
    shader={'M_HeadlampAir':'headlamp_scatter.ush','M_KilnPlatformDrift':'station_drift.ush','M_TerraceAir':'terrace_air.ush'}[name]
    mat=editor.load_asset(folder+'/'+name) if editor.does_asset_exist(folder+'/'+name) else u.AssetToolsHelpers.get_asset_tools().create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    lib.delete_all_material_expressions(mat)
    mat.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE if is_beam else u.BlendMode.BLEND_TRANSLUCENT);mat.set_editor_property('two_sided',True)
    mat.set_editor_property('disable_depth_test',True);mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    def node(cls,**props):
        obj=lib.create_material_expression(mat,cls,0,0)
        for k,v in props.items():obj.set_editor_property(k,v)
        return obj
    params={'P':node(u.MaterialExpressionWorldPosition),'Cam':node(u.MaterialExpressionCameraPositionWS),
            'C':node(u.MaterialExpressionActorPositionWS),'LocalX':node(u.MaterialExpressionCollectionParameter,collection=editor.load_asset(folder+'/MPC_Opening'),parameter_name='LocalTrainX'),'Face':node(u.MaterialExpressionTwoSidedSign),
            'Depth':node(u.MaterialExpressionSceneDepth),'T':node(u.MaterialExpressionCollectionParameter,collection=editor.load_asset(folder+'/MPC_Opening'),parameter_name='Seconds')}
    code=node(u.MaterialExpressionCustom,code=(Path(__file__).with_name(shader)).read_text(),output_type=u.CustomMaterialOutputType.CMOT_FLOAT3 if is_beam else u.CustomMaterialOutputType.CMOT_FLOAT4)
    pins=[]
    for key in params:
        pin=u.CustomInput();pin.set_editor_property('input_name',key);pins.append(pin)
    code.set_editor_property('inputs',pins)
    for k,v in params.items():assert lib.connect_material_expressions(v,'',code,k)
    assert lib.connect_material_property(code,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    if is_beam:alpha=node(u.MaterialExpressionConstant,r=1.)
    else:
        alpha=node(u.MaterialExpressionComponentMask,r=False,g=False,b=False,a=True)
        assert lib.connect_material_expressions(code,'',alpha,'')
    assert lib.connect_material_property(alpha,'',u.MaterialProperty.MP_OPACITY)
    lib.layout_material_expressions(mat);lib.recompile_material(mat);assert editor.save_loaded_asset(mat,False)
    return mat
if __name__=='__main__':
    build()
    build('M_KilnPlatformDrift')
