"""Give the meadow rooted wind response, and match the sky, ocean and glade pond reflections."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_assets import *
sc=B+'/Scenery/'
imp('SM_MeadowNightBlooms','.fbx',vertex_colors=True)
for name,diffuse,glow in [
    ('Leaf',(.017,.105,.082),'lerp(float3(.005,.04,.051),lerp(float3(.017,1.11,.73),float3(.12,.75,1.18),V.g),pow(V.b,1.7))'),
    ('Petal',(.20,.065,.29),'lerp(float3(.13,.045,.30),lerp(float3(.49,.18,2.08),float3(1.31,.33,1.70),V.g),V.b)'),
    ('Heart',(.57,.36,.18),'lerp(float3(2.32,1.73,.73),float3(2.12,1.58,2.7),V.g)')]:
    m=plain('M_NightBloom'+name)
    color=expr(m,u.MaterialExpressionVertexColor)
    xyz=expr(m,u.MaterialExpressionWorldPosition);clock=params(m)
    prop(m,constant(m,diffuse),'BASE_COLOR')
    prop(m,custom(m,'return '+glow+';',dict(V=color)),'EMISSIVE_COLOR')
    prop(m,scalar(m,.58),'ROUGHNESS')
    prop(m,custom(m,'''float phase=.0026*P.x+.0017*P.y-.77*T;
    float wind=sin(phase-.53*V.r)+.48*sin(.46*phase+.0018*P.y-.14*T)+.16*sin(.005*P.y-1.08*T);
    float b=V.r*(6.2*wind+3.1);return float3(.77*b,.63*b,-.015*b*b);''',dict(P=xyz,T=clock,V=color)),'WORLD_POSITION_OFFSET')
    done(m)
noise=(SETS/'BeachNight/Authoring/noise.ush').read_text()
sky=load(sc+'M_BrokenSky')
node=ML.get_material_property_input_node(sky,u.MaterialProperty.MP_EMISSIVE_COLOR)
node.set_editor_property('code',noise+(here/'sky.ush').read_text());done(sky)
water=load(sc+'M_LivingSurf')
node=ML.get_material_property_input_node(water,u.MaterialProperty.MP_EMISSIVE_COLOR)
outer=ML.get_inputs_for_material_expression(water,node)
surface=next(x for x in outer if isinstance(x,u.MaterialExpressionAdd))
ocean=next(x for x in ML.get_inputs_for_material_expression(water,surface) if isinstance(x,u.MaterialExpressionCustom) and 'float twinkle' in x.get_editor_property('code'))
ocean.set_editor_property('code',noise+(here/'ocean.ush').read_text())
from marine_detail import node_param
pins=dict(Surface=surface,P=expr(water,u.MaterialExpressionWorldPosition),T=params(water),Cam=expr(water,u.MaterialExpressionCameraPositionWS),Cloud=expr(water,u.MaterialExpressionTextureObject,texture=load(sc+'T_ShelfOverSea')))
pins.update({k:node_param(water,k) for k in ('LeftPad','RightPad','LastLeft','LastRight')})
newnode=custom(water,noise+(here/'swash_surface.ush').read_text(),pins)
prop(water,newnode,'EMISSIVE_COLOR');ML.delete_material_expression(water,node)
done(water)
# Work on a material in the credits collection to retain the original forest
# lighting and violet reed reflections in the forest master.
pondPath=sc+'M_MeadowFilmPond'
m=load(pondPath) if E.does_asset_exist(pondPath) else E.duplicate_asset('/Game/AetherMecha/Environments/Nightwood/Materials/M_NW_PondWater',pondPath)
pond=ML.get_material_property_input_node(m,u.MaterialProperty.MP_EMISSIVE_COLOR)
code=(SETS/'Nightwood/Authoring/pond_water.ush').read_text()
code=code.replace('return float3(.014,.045,.060) + fresnel*reflected;', '''
// A sheltered pool picks up the purple canopy and a little cold night sky.
float poolDepth=saturate(.54+.21*cos(p.x*.009+p.y*.006)+.16*sin(p.y*.014));
float3 depthColour=lerp(float3(.009,.018,.037),float3(.005,.012,.031),poolDepth);
float glancing=pow(1.-saturate(view.z),4.);
return depthColour+fresnel*reflected+glancing*float3(.009,.015,.027);''')
pond.set_editor_property('code',code);done(m)
L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
assert L.load_level(B+'/L_Nightwood_OriginalGlade')
pondActor=next(a for a in A.get_all_level_actors() if a.get_actor_label()=='Stillwater | rippled surface')
pondActor.static_mesh_component.set_material(0,m)
assert L.save_current_level()
print('MEADOW_AND_WATER_READY')
