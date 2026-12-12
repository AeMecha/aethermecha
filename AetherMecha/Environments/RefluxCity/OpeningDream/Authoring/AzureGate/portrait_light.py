"""Two motivated blue sources along the boarding rail give readable eyes and individual hair edges."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'KilnFoundry'))
from scene import *
station=root+'/AzureGate/'
assert L.load_level(station+'L_OpeningDream_AzureGate')
actors=A.get_all_level_actors()
by={a.get_actor_label():a for a in actors}
def softbox(label,position,target,power,color,size):
    pos=u.Vector(*position);aim=u.Vector(*target)
    a=by.get(label) or A.spawn_actor_from_class(u.RectLight,pos)
    a.set_actor_label(label);a.set_folder_path('Azure Gate / Platform practicals')
    a.set_actor_rotation(u.MathLibrary.find_look_at_rotation(pos,aim),False)
    c=a.light_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_intensity_units(u.LightUnits.CANDELAS);c.set_intensity(power)
    c.set_light_color(u.LinearColor(*color,1));c.set_attenuation_radius(345);c.set_source_width(size);c.set_source_height(46.)
    c.set_editor_property('lighting_channels',u.LightingChannels(channel0=False,channel1=False,channel2=True))
    c.set_volumetric_scattering_intensity(.10)
for a in actors:
    n=a.get_actor_label()
    if not (n.startswith('Off shift |') or n=='Waiting for the outer local'):continue
    for component in [a.skeletal_mesh_component]+[g.get_component_by_class(u.GroomComponent) for g in actors if isinstance(g,u.GroomActor) and g.get_attach_parent_actor()==a]:
        ch=component.get_editor_property('lighting_channels');component.set_editor_property('lighting_channels',u.LightingChannels(channel0=ch.channel0,channel1=ch.channel1,channel2=True))
    x,y,z=a.get_actor_location().to_tuple();female=n.startswith('Waiting')
    h=z+(157. if female else 161.);tag=str(int(x))
    # Diffuse return from the lit side of the route sign and a narrow strip from the train.
    softbox('Azure Gate | route light on '+tag,(x+97,y-86,h+59),(x,y,h),13 if female else 22,(.043,.218,.95),105.)
    softbox('Azure Gate | hair edge '+tag,(x-58,y+89,h+70),(x,y,h+4),14 if female else 19,(.023,.17,.91),53.)
assert L.save_current_level()
print('EX47 SUCCESS')
