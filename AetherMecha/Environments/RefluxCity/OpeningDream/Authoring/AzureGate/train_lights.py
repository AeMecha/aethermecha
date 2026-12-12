"""Restore the foundry's amber lightguides and focus the two cool running beams onto the track."""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here.parent/'KilnFoundry'))
from scene import *
dst=root+'/AzureGate';folder=dst+'/Materials'
r=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/AzureGate')
assert L.load_level(dst+'/L_OpeningDream_AzureGate')
actors={a.get_actor_label():a for a in A.get_all_level_actors()}
car=actors['Azure Gate local'].static_mesh_component
armor=actors['Azure Gate local | armour'].static_mesh_component
stock=u.load_asset(root+'/KilnFoundry/Materials/MI_KG_LED')
idx=armor.get_material_index('LED');assert idx>=0 and stock;armor.set_material(idx,stock)
i=car.get_material_index('Amber');assert i>=0;car.set_material(i,u.load_asset(root+'/Materials/M_Amber'))
def custom_material(name,src):
    m=duplicate(root+'/Materials/'+src,folder+'/'+name)
    n=M.get_material_property_input_node(m,u.MaterialProperty.MP_EMISSIVE_COLOR)
    assert isinstance(n,u.MaterialExpressionCustom)
    return m,n
m,n=custom_material('M_Azure_HeadlightLens','M_HeadlampLens')
n.set_editor_property('code',"""float2 q=UV*2.-1.;float rr=dot(q,q);float r=sqrt(rr);
float iris=exp(-3.6*rr), hot=exp(-9.4*rr);
float prisms=.5+.5*cos(53.*r);float flute=.5+.5*cos(q.x*63.+1.45*sin(q.y*11.));
return float3(.055,.19,.47)+float3(.14,.58,1.40)*iris+float3(.62,1.52,2.35)*hot+
float3(.038,.12,.22)*(.55*prisms+.45*flute)*smoothstep(.02,.27,r);""")
M.recompile_material(m);save(m);car.set_material(car.get_material_index('HeadlampLens'),m)
m,n=custom_material('M_Azure_TwinBeams','M_HeadlampAir')
n.set_editor_property('code',(Path(__file__).with_name('reflectors.ush')).read_text());M.recompile_material(m);save(m)
actors['Azure Gate local | light scattering in the air'].static_mesh_component.set_material(0,m)
drift=actors['Azure Gate | moving fog over the track bed'].static_mesh_component.get_material(0)
shader=M.get_material_property_input_node(drift,u.MaterialProperty.MP_EMISSIVE_COLOR)
code=shader.get_editor_property('code').replace('float3(.034,.178,.62)*scatter','float3(.090,.297,.76)*scatter')
shader.set_editor_property('code',code);M.recompile_material(drift);save(drift)
for side in ('port','starboard'):
    light=actors['Azure Gate local | '+side+' headlamp'].light_component
    light.set_light_color(u.LinearColor(.14,.435,1.,1.));light.set_intensity_units(u.LightUnits.CANDELAS);light.set_intensity(2180)
    light.set_inner_cone_angle(4.8);light.set_outer_cone_angle(13.8);light.set_attenuation_radius(3250.)
    light.set_volumetric_scattering_intensity(.045)
assert L.save_current_level()
for key in ('Descent','Approach','Platform','Reveal','Proof'):
    cfg=u.load_asset(dst+'/MRQ_'+key);setting=cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
    setting.output_directory=u.DirectoryPath(str(r/('Gate'+key)));save(cfg)
print('EX47 SUCCESS restored train lightguide',stock.get_path_name())
