"""Light the existing transit works. Run this in the editor after the exterior has been staged."""
import json
from math import sin, dist
from pathlib import Path
import unreal as u
from vesper_media import DIRECTORY as P, E, M, custom, expr, install as install_screen

ROOT = Path(__file__).resolve().parents[1]
V = u.Vector
ROT = u.MathLibrary.find_look_at_rotation
FRAMES = 504

def key(channel, frame, value):
    channel.add_key(u.FrameNumber(frame), value, interpolation=u.MovieSceneKeyInterpolation.LINEAR)

def replace_keys(channel, points):
    for old in channel.get_keys():
        channel.remove_key(old)
    for f,v in points:
        key(channel, f, v)

def ease(value):
    t = max(0.,min(1.,value))
    return t*t*t*(10.+t*(-15.+6.*t))

def install():
    editor = u.get_editor_subsystem(u.LevelEditorSubsystem)
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    if world.get_path_name().split('.')[0] != P+'/L_UpperLine':
        assert editor.load_level(P+'/L_UpperLine')
    actors = u.get_editor_subsystem(u.EditorActorSubsystem)
    by_name = {a.get_actor_label():a for a in actors.get_all_level_actors()}
    seq = E.load_asset(P+'/LS_UpperLine')
    bindings = {str(b.get_display_name()):b for b in seq.get_bindings()}
    def binding(actor):
        name = actor.get_actor_label()
        if name not in bindings:
            bindings[name] = seq.add_possessable(actor)
        return bindings[name]
    def transform(actor):
        b = binding(actor)
        tracks = b.find_tracks_by_type(u.MovieScene3DTransformTrack)
        if tracks:
            return tracks[0].get_sections()[0].get_all_channels()
        section = b.add_track(u.MovieScene3DTransformTrack).add_section()
        section.set_range(-96,FRAMES+2)
        channels = section.get_all_channels()
        r = actor.get_actor_rotation()
        for c,val in zip(channels,(*actor.get_actor_location().to_tuple(),r.roll,r.pitch,r.yaw,*actor.get_actor_scale3d().to_tuple())):
            c.set_default(val)
        return channels
    def rect(label, pos, aim, rgb, power, width, height, radius, atmosphere=.25):
        if label in by_name:
            a=by_name[label]
        else:
            a=actors.spawn_actor_from_class(u.RectLight,V(*pos))
            a.set_actor_label(label)
            a.set_folder_path('Upper line / exterior')
            by_name[label]=a
        c=a.light_component
        c.set_mobility(u.ComponentMobility.MOVABLE)
        a.set_actor_location_and_rotation(V(*pos),ROT(V(*pos),V(*aim)),False,False)
        c.set_light_color(u.LinearColor(*rgb,1))
        c.set_intensity(power)
        c.set_editor_property('source_width',width)
        c.set_editor_property('source_height',height)
        c.set_editor_property('attenuation_radius',radius)
        c.set_volumetric_scattering_intensity(atmosphere)
        c.set_cast_shadows(True)
        return a
    def intensity(actor, points):
        parent=binding(actor)
        children=parent.get_child_possessables()
        child=next((b for b in children if b.find_tracks_by_type(u.MovieSceneFloatTrack)),None)
        if child:
            ch=child.find_tracks_by_type(u.MovieSceneFloatTrack)[0].get_sections()[0].get_all_channels()[0]
        else:
            child=seq.add_possessable(actor.light_component)
            child.set_parent(parent)
            t=child.add_track(u.MovieSceneFloatTrack)
            t.set_property_name_and_path("Intensity","Intensity")
            s=t.add_section()
            s.set_range(-96,FRAMES+2)
            ch=s.get_all_channels()[0]
        replace_keys(ch,points)

    install_screen(seq)
    energy=json.loads((ROOT/'Source/VesperLight.txt').read_text())
    average=sum(energy)/len(energy)
    def ad_variation(frame):
        i=round(frame*16/24)%len(energy)
        light=sum(energy[(i+k)%len(energy)]*wt for k,wt in [(-2,.10),(-1,.20),(0,.40),(1,.20),(2,.10)])
        return .32+.68*light/average
    for name,pos,aim,color,power,width,height,radius in [
        ('Vesper / sign on adjacent compressor',(21590,6550,3760),(19300,5550,1930),(.19,.78,.91),12500,1450,2250,6900),
        ('Upper leases / return from exchange',(21290,6020,3190),(22450,8320,2380),(.15,.62,.80),6950,1250,1510,5600),
        ('VESPER / blue return at the carrier',(22260,6410,3640),(22540,7540,3060),(.16,.75,.89),6350,820,1450,3500)]:
        a=rect(name,pos,aim,color,power,width,height,radius,.82)
        intensity(a,[(f,power*ad_variation(f)) for f in range(-96,FRAMES+4,3)])
    # A soft reflection from the canopy of the lower platform skims passing coach roofs.
    rect('Track / canopy reflection',(13680,-910,670),(14380,0,235),(.30,.56,.66),3450,1620,120,3200,.09)
    rect('Track / west service bay',(17210,-520,545),(16840,95,254),(.89,.58,.31),1950,980,110,2020,.12)
    for i,level in enumerate((195,160,225)):
        offset=-955*i
        lamp=rect('Saloon / practical bank '+str(i+1),(offset,36,325),(offset,-35,105),(.96,.70,.43),level,642,45,665,.02)
        # Duplicate the carriage's two motion channels, including its small vertical suspension travel.
        chassis=by_name['Passenger car / lower line' if i==0 else 'Night local / coach '+str(i)]
        base=transform(chassis)
        moving=transform(lamp)
        for axis,delta in ((0,0.),(2,230.)):
            keys=base[axis].get_keys()
            replace_keys(moving[axis],[(k.get_time().frame_number.value,k.get_value()+delta) for k in keys])
    rect('High transfer / steel glint',(17950,4990,1840),(17900,5670,1440),(.37,.68,.71),3450,1350,110,2400,.18)
    rect('Lower arch / pump room',(14480,1250,-3080),(14240,2350,-2310),(.74,.35,.13),2350,620,280,3200,.72)
    beam=by_name['Inspection carriage / moving beam']
    c=beam.light_component
    c.set_light_color(u.LinearColor(.54,.69,.72,1))
    c.set_editor_property('attenuation_radius',12200.)
    c.set_editor_property('outer_cone_angle',8.5)
    c.set_editor_property('inner_cone_angle',3.6)
    c.set_volumetric_scattering_intensity(3.0)
    c.set_intensity(135000.)
    # The carriage sends its beam diagonally across the idle West and Exchange infrastructure.
    channels=transform(beam)
    for ch,values in ((channels[4],[(f,10.+14.*ease((f-85)/365)) for f in range(-36,509,4)]),
                      (channels[5],[(f,24.+53.*ease((f-74)/365)) for f in range(-36,509,4)])):
        replace_keys(ch,values)
    intensity(beam,[(-96,36000),(100,42000),(245,135000),(388,155000),(504,103000)])
    settings=by_name['Night stock'].get_editor_property('settings')
    settings.set_editor_property('bloom_intensity',.32)
    by_name['Night stock'].set_editor_property('settings',settings)
    fog=by_name['Air between the rail decks'].get_component_by_class(u.ExponentialHeightFogComponent)
    fog.set_editor_property('fog_density',.032)
    fog.set_editor_property('fog_inscattering_luminance',u.LinearColor(.024,.038,.045,1))
    fog.set_volumetric_fog_extinction_scale(.92)
    # Keep the projected vanishing point and add a gentle lateral and vertical truck.
    camera=by_name['06 / beyond the upper line']
    cam_ch=transform(camera)
    positions=[[] for _ in range(6)]
    focus=[]
    for f in sorted({-36,0,*range(0,FRAMES+1,4),FRAMES}):
        sec=f/24
        r=ease((sec-.3)/15.8)
        s=ease(sec/18)
        travel=lambda t:340*t+37*sin(.13*t)
        x=travel((677+f)/24)
        x+=(travel(677/24+16)-x)*ease((sec-13.8)/4.5)
        truck=ease((sec-.6)/8.3)*(1.-ease((sec-10.5)/5.1))
        pos=(x-1250-5380*r-370*s+810*truck,-1770-11300*r-145*truck,1120+3240*r+300*truck)
        aim=(x+222+1800*r,224+6340*r,230+400*r+105*truck)
        rot=ROT(V(*pos),V(*aim))
        for lst,val in zip(positions,(*pos,0.,rot.pitch,rot.yaw)):lst.append((f,val))
        focus.append((f,dist(pos,aim)))
    for ch,values in zip(cam_ch,positions):
        replace_keys(ch,values)
    focus_track=binding(camera).get_child_possessables()[0].find_tracks_by_type(u.MovieSceneFloatTrack)[0]
    replace_keys(focus_track.get_sections()[0].get_all_channels()[0],focus)
    # Scope shader changes to assets used only in the panorama.
    props=u.MaterialProperty
    air=E.load_asset(P+'/M_CondenserWardAir')
    M.get_material_property_input_node(air,props.MP_EMISSIVE_COLOR).set_editor_property('code',Path(__file__).with_name('vesper_air.ush').read_text())
    glaze=E.load_asset(P+'/M_InhabitedGlazing')
    old=M.get_material_property_input_node(glaze,props.MP_ROUGHNESS)
    if isinstance(old,u.MaterialExpressionCustom):
        rough=old
    else:
        M.delete_material_expression(glaze,old)
        position=expr(glaze,u.MaterialExpressionWorldPosition,-680,450)
        rough=custom(glaze,"return .31;",u.CustomMaterialOutputType.CMOT_FLOAT1,-340,450,Pos=position)
    rough.set_editor_property('code',"""
float band=.5+.5*sin(Pos.z*.0091+.53*cos(Pos.x*.0017+Pos.y*.0023));
float patina=.5+.5*sin((Pos.x+Pos.y)*.019+sin(Pos.z*.0021));
return .185+.155*band+.052*patina;
""")
    assert M.connect_material_property(rough,'',props.MP_ROUGHNESS)
    steam_path=P+'/M_CondenserExhaust'
    steam=E.load_asset(steam_path) if E.does_asset_exist(steam_path) else E.duplicate_asset(P.rsplit('/',1)[0]+'/M_LowerLineFog',steam_path)
    M.get_material_property_input_node(steam,props.MP_EMISSIVE_COLOR).set_editor_property('code',Path(__file__).with_name('stack_steam.ush').read_text())
    for i,(x,y,z) in enumerate([(13000,4080,3475),(13750,4200,2875)]):
        a=by_name['Drifting exhaust / '+str(i)]
        a.static_mesh_component.set_material(0,steam)
        p=(x+248,y+84,z+535)
        a.set_actor_location(V(*p),False,False)
        a.set_actor_scale3d(V(14.8,10.2,13.4))
        for channel,val in zip(transform(a),(*p,0.,0.,0.,14.8,10.2,13.4)):
            replace_keys(channel,[])
            channel.set_default(val)
    by_name['Drifting exhaust / 2'].set_actor_hidden_in_game(True)
    for mat in (air,glaze,steam):
        M.recompile_material(mat)
        assert E.save_loaded_asset(mat, False)
    assert E.save_loaded_asset(seq,False)
    assert editor.save_current_level()

if __name__=='__main__':
    install()
