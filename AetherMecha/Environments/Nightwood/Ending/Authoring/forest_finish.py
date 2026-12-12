"""Fit woodland-only hair response and soft occlusion to the illuminated clearing."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from build_assets import B,E,ML,load,done,prop,expr,custom,u
def forest_material(source,name):
    path=B+'/Scenery/'+name
    return load(path) if E.does_asset_exist(path) else E.duplicate_asset(source,path)
def prepare():
    sc=B+'/Scenery/'
    strands=forest_material(sc+'M_VioletSilk','M_GladeBlackStrands')
    pigment=ML.get_material_property_input_node(strands,u.MaterialProperty.MP_BASE_COLOR)
    pigment.set_editor_property('code','return lerp(float3(.0016,.0015,.00195),float3(.0070,.0064,.0080),smoothstep(.08,.97,S))*lerp(.76,1.10,U);')
    ML.get_material_property_input_node(strands,u.MaterialProperty.MP_ROUGHNESS).set_editor_property('code','return lerp(.48,.63,S);')
    ML.get_material_property_input_node(strands,u.MaterialProperty.MP_SPECULAR).set_editor_property('r',.15)
    done(strands)
    backing=forest_material(sc+'M_VioletUndercoat','M_GladeBlackRoots')
    ML.get_material_property_input_node(backing,u.MaterialProperty.MP_BASE_COLOR).set_editor_property('constant',u.LinearColor(.0029,.0026,.0036,1.))
    ML.get_material_property_input_node(backing,u.MaterialProperty.MP_ROUGHNESS).set_editor_property('r',.7);done(backing)
    # Near-foot shadow on the leaf litter is evaluated before any layer of mist.
    src='/Game/AetherMecha/Environments/Nightwood/Materials/MI_NW_DampLoam'
    mi=load(src)
    chain=[]
    while isinstance(mi,u.MaterialInstanceConstant):
        chain.append(mi);mi=mi.parent
    ground=forest_material(mi.get_path_name().split('.')[0],'M_GladeFootfallLoam')
    base=ML.get_material_property_input_node(ground,u.MaterialProperty.MP_BASE_COLOR)
    if 'footprintContact' not in str(getattr(base,'code','')):
        col=load(sc+'MPC_ContactSand')
        def pad(n):return expr(ground,u.MaterialExpressionCollectionParameter,collection=col,parameter_name=n)
        code='''float footprintContact=0.;float4 pads[2]={Left,Right};
        [unroll]for(int i=0;i<2;i++){float4 v=pads[i];float a=radians(v.z);float2 d=P.xy-v.xy;
        float2 q=float2(cos(a)*d.x+sin(a)*d.y,-sin(a)*d.x+cos(a)*d.y);
        float tight=exp(-dot(q/float2(5.3,9.),q/float2(5.3,9.)));
        float wide=exp(-dot(q/float2(10.,17.),q/float2(10.,17.)));
        footprintContact=max(footprintContact,(.64*tight+.25*wide)*v.w);}
        return Base*(1.-footprintContact);'''
        node=custom(ground,code,dict(Base=base,P=expr(ground,u.MaterialExpressionWorldPosition),Left=pad('LeftPad'),Right=pad('RightPad')))
        prop(ground,node,'BASE_COLOR')
    done(ground)
    parent=ground
    for i,link in enumerate(reversed(chain)):
        name='MI_GladeFootfallLoam' if i==len(chain)-1 else 'MI_GladeFootfallLoam'+str(i)
        mat=forest_material(link.get_path_name().split('.')[0],name)
        ML.set_material_instance_parent(mat,parent);ML.update_material_instance(mat)
        assert E.save_loaded_asset(mat,False)
        parent=mat
if __name__=='__main__':
    prepare()
    print('WOODLAND_MATERIALS_READY')
