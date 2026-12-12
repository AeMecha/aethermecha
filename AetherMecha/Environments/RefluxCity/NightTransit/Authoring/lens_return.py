"""A reflected CRT on Ryder’s amber glasses for the night train only."""
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assets import B, E, M, load, save

def build():
    artist='/Game/AetherMecha/Characters/Ryder/Materials'
    source=artist+'/M_Ryder_Lens'
    path=B+'/M_Ryder_BulletinGlass'
    glass=load(path) if E.does_asset_exist(path) else E.duplicate_asset(source,path)
    # Keep the original lens BSDF, density, normal map and amber material instance.
    if not E.does_asset_exist(B+'/MI_Ryder_BulletinGlass'):
        instance=E.duplicate_asset(artist+'/MI_Ryder_Lens',B+'/MI_Ryder_BulletinGlass')
    else:
        instance=load(B+'/MI_Ryder_BulletinGlass')
    emit=u.MaterialProperty.MP_EMISSIVE_COLOR
    output=M.get_material_property_input_node(glass,emit)
    code=Path(__file__).with_name('lens_return.ush').read_text()
    if output.get_editor_property('desc')=='Night desk reflection':
        band=next(n for n in M.get_inputs_for_material_expression(glass,output) if isinstance(n,u.MaterialExpressionCustom))
        if band.get_editor_property('code')!=code:
            band.set_editor_property('code',code);M.recompile_material(glass);save(glass)
        if instance.get_editor_property('parent')!=glass:
            M.set_material_instance_parent(instance,glass);save(instance)
        return instance
    def node(cls,**properties):
        obj=M.create_material_expression(glass,cls)
        for key,val in properties.items():obj.set_editor_property(key,val)
        return obj
    def link(src,dst,pin):
        assert M.connect_material_expressions(src,'',dst,pin)
    # Bind-pose position in centimetres; screen-space derivatives keep
    # the bars legible when the glass occupies only a few pixels.
    sec=node(u.MaterialExpressionCollectionParameter,collection=load(B+'/MPC_NightBroadcast'),parameter_name='OnAirSeconds')
    pos=node(u.MaterialExpressionPreSkinnedPosition)
    interp=node(u.MaterialExpressionVertexInterpolator)
    link(pos,interp,'')
    tex=node(u.MaterialExpressionTextureObject,texture=load(B+'/T_RCN_Layout'))
    band=node(u.MaterialExpressionCustom,code=code,output_type=u.CustomMaterialOutputType.CMOT_FLOAT3)
    sources={'Rest':interp,'Sec':sec,'Bulletin':tex}
    pins=[]
    for name in sources:
        pin=u.CustomInput();pin.set_editor_property('input_name',name);pins.append(pin)
    band.set_editor_property('inputs',pins)
    for name,src in sources.items():link(src,band,name)
    both=node(u.MaterialExpressionAdd)
    link(output,both,'A');link(band,both,'B')
    for obj in (sec,pos,interp,tex,band,both):obj.set_editor_property('desc','Night desk reflection')
    assert M.connect_material_property(both,'',emit)
    M.layout_material_expressions(glass);M.recompile_material(glass);save(glass)
    M.set_material_instance_parent(instance,glass);save(instance)
    return instance

if __name__=='__main__':build()
