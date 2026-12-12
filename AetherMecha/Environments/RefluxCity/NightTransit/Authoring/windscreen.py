"""Front pressure glass for the leading Night Transit coach."""
from pathlib import Path
from math import cos, sin, sqrt, pi
import sys
import unreal as u
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from assets import B,M,load,new,save

def build():
    mat=new('M_NightPressureGlass',u.Material,u.MaterialFactoryNew())
    M.delete_all_material_expressions(mat)
    mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
    mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    mat.set_editor_property('two_sided',False)
    mat.set_editor_property('translucency_pass',u.MaterialTranslucencyPass.MTP_BEFORE_DOF)
    def node(cls,**values):
        item=M.create_material_expression(mat,cls)
        for key,value in values.items():item.set_editor_property(key,value)
        return item
    def link(src,dst,pin):
        assert M.connect_material_expressions(src,'',dst,pin)
    world=node(u.MaterialExpressionWorldPosition)
    local=node(u.MaterialExpressionTransformPosition,transform_source_type=u.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD,
               transform_type=u.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL)
    link(world,local,'')
    eye=node(u.MaterialExpressionTransform,transform_source_type=u.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD,
             transform_type=u.MaterialVectorCoordTransform.TRANSFORM_LOCAL)
    link(node(u.MaterialExpressionCameraVectorWS),eye,'')
    optics=node(u.MaterialExpressionCustom,code=(here/'windscreen.ush').read_text(),
                output_type=u.CustomMaterialOutputType.CMOT_FLOAT4)
    # Golden-angle disk in screen UV. The lens spread is expressed as a
    # fraction of the frame, keeping it constant at review and delivery sizes.
    depth=node(u.MaterialExpressionPixelDepth)
    samples=[]
    for i in range(12):
        angle=i*pi*(3-sqrt(5))
        radius=sqrt((i+.5)/12)
        offset=node(u.MaterialExpressionCustom,
                    code=f'return float2({cos(angle)*radius*.0012:.8f},{sin(angle)*radius*.00213:.8f})*saturate(480./max(Z,1.));',
                    output_type=u.CustomMaterialOutputType.CMOT_FLOAT2)
        pin=u.CustomInput();pin.set_editor_property('input_name','Z');offset.set_editor_property('inputs',[pin]);link(depth,offset,'Z')
        sample=node(u.MaterialExpressionSceneColor,input_mode=u.MaterialSceneAttributeInputMode.OFFSET_FRACTION)
        link(offset,sample,'');samples.append(sample)
    blur=node(u.MaterialExpressionCustom,code='return ('+'+'.join('C'+str(i) for i in range(len(samples)))+')/12.;',
              output_type=u.CustomMaterialOutputType.CMOT_FLOAT3)
    names=[]
    for i in range(len(samples)):
        pin=u.CustomInput();pin.set_editor_property('input_name','C'+str(i));names.append(pin)
    blur.set_editor_property('inputs',names)
    for i,sample in enumerate(samples):link(sample,blur,'C'+str(i))
    inputs={'P':local,'Eye':eye,'World':world,'Cab':blur}
    pins=[]
    for key in inputs:
        pin=u.CustomInput();pin.set_editor_property('input_name',key);pins.append(pin)
    optics.set_editor_property('inputs',pins)
    for key,src in inputs.items():link(src,optics,key)
    for alpha,prop in [(False,u.MaterialProperty.MP_EMISSIVE_COLOR),(True,u.MaterialProperty.MP_OPACITY)]:
        mask=node(u.MaterialExpressionComponentMask,r=not alpha,g=not alpha,b=not alpha,a=alpha)
        link(optics,mask,'')
        assert M.connect_material_property(mask,'',prop)
    M.layout_material_expressions(mat);M.recompile_material(mat);save(mat)
    body=load(B+'/SM_NightGate_Body')
    slots=list(body.static_materials)
    glass=[s for s in slots if str(s.get_editor_property('material_slot_name'))=='Windshield']
    assert len(glass)==1
    glass[0].material_interface=mat
    body.static_materials=slots;save(body)
    print('NIGHT PRESSURE GLASS READY',mat.get_name())

if __name__=='__main__':build()
