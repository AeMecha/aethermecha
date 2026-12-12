"""Fog banks, headlight optics and the undercroft practicals for Kiln Gate."""
import unreal as u

def station(mesh,lamp,spawn,mist):
    mesh('Kiln Gate | station undercroft and abutments','KG_StationFoundations',(0,0,0),folder='Kiln Gate')
    layer=mist('Kiln Gate | moving fog over the track bed',(0,5600,-4422),(3800,1030,565),'KilnPlatformDrift','Kiln Gate / Air')
    layer.static_mesh_component.set_editor_property('translucency_sort_priority',0)
    for idx,(x,y,radius) in enumerate([(-2850,5670,1480),(-1220,5850,1500),(420,5510,1520),(2010,5800,1480),(3420,5640,1230)]):
        actor=spawn(u.LocalFogVolume,'Kiln Gate | platform haze '+str(idx+1),(x,y,-4525),folder='Kiln Gate / Air')
        actor.set_actor_scale3d(u.Vector(*(radius/500. for _ in range(3))))
        fog=actor.get_component_by_class(u.LocalFogVolumeComponent)
        for key,value in dict(radial_fog_extinction=.14,height_fog_extinction=.12,height_fog_falloff=24.,
                height_fog_offset=-.025,fog_phase_g=.24,fog_albedo=u.LinearColor(.74,.81,.89,1.),
                fog_emissive=u.LinearColor(.0015,.0035,.006,1.)).items():
            fog.set_editor_property(key,value)
    for idx,x in enumerate([-2450,-720,685,2070]):
        light=lamp('Kiln Gate | undercroft work lamp '+str(idx),u.RectLight,(x,4890,-4637),(x+60,5190,-4960),76,(.83,.53,.28),99)
        light.light_component.set_attenuation_radius(1050.);light.light_component.set_volumetric_scattering_intensity(.25)
    for i,x in enumerate([-2060,-60,1350]):
        light=lamp('Kiln Gate | gallery rake '+str(i),u.RectLight,(x,5910,-4300),(x-265,6490,-4570),155,(.39,.56,.70),145)
        light.light_component.set_attenuation_radius(1270.);light.light_component.set_volumetric_scattering_intensity(.45)

def train_optics(actors,mesh,lamp,base):
    cars={a.get_actor_label():a for a in actors.get_all_level_actors()}
    snap=u.AttachmentRule.SNAP_TO_TARGET
    def mount(part,train,location,rotation):
        part.attach_to_component(train.root_component,'',snap,snap,snap,False)
        part.root_component.set_relative_location(u.Vector(*location),False,False)
        part.root_component.set_relative_rotation(rotation,False,False)
    for name,front,halfwidth in [('Kiln Gate local',1579.13,143.),('Outer ring express',1579.13,143.),
                                 ('North wall passenger consist | car 1',378.8,111.),('Shaft line | lower passenger shuttle',378.8,111.)]:
        car=cars[name]
        for side in (-1,1):
            beam=lamp(name+' | '+('port' if side<0 else 'starboard')+' headlamp',u.SpotLight,(0,0,0),(1,0,0),1700.,(.71,.86,1.))
            beam.set_folder_path('Transit / Running lamps')
            mount(beam,car,(front+3.0,side*halfwidth,126.),u.Rotator(pitch=-2.3,yaw=side*1.15))
            light=beam.light_component;light.set_inner_cone_angle(5.2);light.set_outer_cone_angle(14.6)
            light.set_intensity_units(u.LightUnits.CANDELAS);light.set_intensity(1680. if name=='Kiln Gate local' else 1450.)
            light.set_attenuation_radius(2940.);light.set_editor_property('source_radius',10.5)
            light.set_editor_property('soft_source_radius',15.);light.set_cast_shadows(True)
            light.set_editor_property('shadow_resolution_scale',.55);light.set_editor_property('cast_volumetric_shadow',name=='Kiln Gate local');light.set_volumetric_scattering_intensity(.033 if name=='Kiln Gate local' else .24)
        if name=='Kiln Gate local':
            shafts=mesh('Kiln Gate local | light scattering in the air','/Engine/BasicShapes/Cube',(0,0,0),folder='Transit / Running lamps',override=base+'/Materials/M_HeadlampAir')
            mount(shafts,car,(front+1400.,0.,36.),u.Rotator())
            shafts.root_component.set_relative_scale3d(u.Vector(28.1,14.,13.2))
            shafts.static_mesh_component.set_cast_shadow(False)
            shafts.static_mesh_component.set_editor_property('translucency_sort_priority',1)

