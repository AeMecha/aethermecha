"""Original Nightwood practicals and local mist, translated with the original forest geometry."""
import unreal as u
from math import sin,cos,pi
from geography import GROVE_X,GROVE_Y,GROVE_Z
V=u.Vector

def atmosphere(stage_spawn):
    def spawn(kind,label,pos,r=None,folder='Forest/Light'):
        a=stage_spawn(kind,label,(pos[0]+GROVE_X,pos[1]+GROVE_Y,pos[2]+GROVE_Z),'Original Nightwood/'+folder.split('/')[-1])
        if r is not None:a.set_actor_rotation(r,False)
        return a
    def lamp(label, kind, p, aim, energy, color, radius=0, soft=0, shadows=True):
        r = u.MathLibrary.find_look_at_rotation(V(*p), V(*aim))
        a = spawn(kind, label, p, r, 'Forest/Lighting')
        l = a.light_component
        l.set_mobility(u.ComponentMobility.MOVABLE)
        l.set_intensity(energy)
        l.set_light_color(u.LinearColor(*color, 1))
        l.set_cast_shadows(shadows)
        if radius:
            l.set_editor_property('intensity_units', u.LightUnits.LUMENS)
            l.set_intensity(energy)
            l.set_editor_property('attenuation_radius', radius)
        if soft and kind == u.PointLight: l.set_editor_property('source_radius', soft)
        if kind == u.RectLight:
            l.set_editor_property('source_width', soft)
            l.set_editor_property('source_height', soft * .82)
        return l


    for j, (x, y, z, hue, energy) in enumerate([(-370, -455, 122, (.52, .12, .96), 1050),
                                                (520, -480, 90, (.31, .14, .84), 990),
                                                (-430, -910, 175, (.56, .17, .96), 1800),
                                                (-175, -270, 30, (.49, .06, .88), 190),
                                                (850, 120, 180, (.49, .08, .77), 630),
                                                (-180, -1330, 270, (.25, .10, .95), 2600),
                                                (620, -1120, 245, (.49, .18, .85), 2200)]):
        light = lamp('Violet glade ' + str(j + 1), u.PointLight, (x, y, z), (0, 0, 0), energy, hue, 890,
                     68, False)
        light.set_volumetric_scattering_intensity(.45)
    for j, (pos, aim, power) in enumerate([((-310, -690, 1030), (110, -430, 0), 23000),
                                           ((540, -995, 1160), (25, -526, 0), 17700)]):
        light = lamp('Moon shafts ' + str(j + 1), u.SpotLight, pos, aim, power, (.36, .20, .83), 1820,
                     0, True)
        light.set_editor_property('inner_cone_angle', 6.)
        light.set_editor_property('outer_cone_angle', 15.)
        light.set_volumetric_scattering_intensity(1.16)
    haze_banks = []
    masses = [(-285, -630, 107, .72, .30, .14), (292, -740, 163, .87, .34, .19),
              (-105, -1060, 251, 1.10, .37, .16), (480, -1260, 198, 1.08, .29, .18),
              (-610, -1460, 216, 1.20, .31, .22)]
    # Overlapping native volumes extend around all sides and up into the crown layer.
    for ring, count, radius, pocket_size in [(0, 7, 1430, 1.65), (1, 11, 3000, 2.45)]:
        for index in range(count):
            angle = 2 * pi * index / count + .34 * ring
            x = radius * cos(angle)
            y = radius * sin(angle)
            z = 185 + 175 * (.5 + .5 * sin(2.4 * index + ring))
            masses.append((x, y, z, pocket_size, .29, .17))
    for i, (x, y, z, scale, radial, height) in enumerate(masses):
        bank = spawn(u.LocalFogVolume,
                     'Suspended haze ' + str(i + 1), (x, y, z),
                     folder='Forest/Mist banks')
        c = bank.get_component_by_class(u.LocalFogVolumeComponent)
        c.set_mobility(u.ComponentMobility.MOVABLE)
        bank.set_actor_scale3d(V(scale, scale, scale))
        c.set_editor_property('radial_fog_extinction', radial)
        c.set_editor_property('height_fog_extinction', height)
        c.set_editor_property('height_fog_falloff', 3.)
        c.set_editor_property('fog_albedo', u.LinearColor(.54, .29, .86, 1))
        c.set_editor_property('fog_emissive', u.LinearColor(.011, .002, .024, 1))
        c.set_editor_property('fog_phase_g', .24)
        haze_banks.append((bank, x, y, z))
    return lamp('Storm sheet behind the pond',u.PointLight,(-265,-685,275),(0,0,0),0.,(.42,.23,.78),1200,155,False)
