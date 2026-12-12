"""Preserve the sung face and its UVs while adding skin diffusion and fabric response."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_assets import *
SC=B+'/Scenery/'
PORTRAIT='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/PortraitReview'
KINDS=('Face','Body','Brocade','Silk','Leather')
def install_on(sk):
    for i,slot in enumerate(sk.skeletal_mesh_asset.materials):
        k=str(slot.material_slot_name).removeprefix('LH_')
        if k in KINDS:sk.set_material(i,load(SC+'MI_Skyward'+k))

def duplicate(source,dest):
    obj=load(dest) if E.does_asset_exist(dest) else E.duplicate_asset(source.get_path_name().split('.')[0],dest)
    assert obj,dest
    return obj

def prepare(k,active):
    # The Nightwood face already rotates its perioral normals with the singing rig.
    # Copy every instance override and that master graph before changing its lighting.
    chain=[]
    while isinstance(active,u.MaterialInstanceConstant):
        chain.append(active);active=active.parent
    m=duplicate(active,SC+'M_Skyward'+k)
    if k in ('Face','Body'):
        m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_SUBSURFACE_PROFILE)
        m.set_editor_property('subsurface_profile',load(PORTRAIT+'/Materials/SSP_Lhaeira_Portrait'))
        if k=='Face':
            tex=expr(m,u.MaterialExpressionTextureSample,texture=load(PORTRAIT+'/Textures/T_Lhaeira_SkinResponse'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
            rough=custom(m,'return clamp(C.r,.37,.70);',{'C':tex})
            strength=custom(m,'return .42+.32*C.g;',{'C':tex})
        else:rough=scalar(m,.51);strength=scalar(m,.61)
        prop(m,rough,'ROUGHNESS');prop(m,strength,'OPACITY');prop(m,scalar(m,.32),'SPECULAR')
    else:
        uv=expr(m,u.MaterialExpressionTextureCoordinate)
        # Filter out the weave as it becomes subpixel. Use UVs so the highlight
        # stays on the garment through every turn and under every lighting rig.
        freq={'Brocade':480.,'Silk':600.,'Leather':280.}[k]
        base={'Brocade':.51,'Silk':.42,'Leather':.37}[k]
        code=f"""float2 q=UV*float2({freq}, {freq*1.37});float mask=1.-smoothstep(.18,.8,max(fwidth(q.x),fwidth(q.y)));
        float warp=cos(6.283*q.x+1.05*sin(3.14159*q.y));float weft=sin(6.283*q.y+.65*cos(3.14159*q.x));
        float fold=sin(UV.y*66.+sin(UV.x*43.)*1.7)*cos(UV.x*25.);
        """
        prop(m,custom(m,code+'return '+str(base)+'+.046*fold+mask*(.055*warp+.027*weft);',{'UV':uv}),'ROUGHNESS')
        prop(m,custom(m,code+'return normalize(float3(.058*mask*warp,.042*mask*weft,1.));',{'UV':uv}),'NORMAL')
    done(m);parent=m
    for j,source in enumerate(reversed(chain)):
        suffix='' if j==len(chain)-1 else '_'+str(j)
        mi=duplicate(source,SC+'MI_Skyward'+k+suffix)
        ML.set_material_instance_parent(mi,parent)
        if k in ('Face','Body'):
            overrides=mi.get_editor_property('base_property_overrides')
            overrides.set_editor_property('override_shading_model',False);mi.set_editor_property('base_property_overrides',overrides)
            mi.set_editor_property('override_subsurface_profile',False)
        ML.update_material_instance(mi);save(mi);parent=mi
    assert parent.get_name()=='MI_Skyward'+k
if __name__=='__main__':
    L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
    assert L.load_level(B+'/L_Nightwood_TidalReach')
    sk=next(a for a in A.get_all_level_actors() if a.get_actor_label()=='Lhaeira | The Door Beneath the Night').skeletal_mesh_component
    for i,slot in enumerate(sk.skeletal_mesh_asset.materials):
        k=str(slot.material_slot_name).removeprefix('LH_')
        if k in KINDS:
            base=load(SC+'MI_Tide'+k) if k in ('Face','Body') else slot.material_interface
            prepare(k,base)
    assert L.load_level(B+'/L_Nightwood_OriginalGlade')
    char=next(a for a in A.get_all_level_actors() if a.get_actor_label()=='Lhaeira | forest song')
    install_on(char.skeletal_mesh_component)
    assert L.save_current_level()
    print('SKYWARD_SURFACES_READY')
