"""Fit the working Azure Gate cab and its operator ahead of Jay's compartment."""
import json
from pathlib import Path
import unreal as u
def install(g):
    V,R=g['V'],g['R'];seq,ride,mesh=g['seq'],g['ride'],g['mesh'];spawn,load=g['spawn'],g['load']
    B,dream,N=g['B'],g['dream'],g['N']
    rows=json.loads((Path(__file__).resolve().parents[1]/'Source/AzureGate_Cab.json').read_text())
    lead=-105.
    def pos(p):return (lead+p[0],p[1],p[2])
    def data(key):return rows['Azure Gate local'+(' | '+key if key else '')]
    def apply(c,rec):
        for slot,path in rec['materials'].items():
            i=c.get_material_index(slot)
            if i>=0:c.set_material(i,load(path))
    for name,part in [('Body',''),('Armour','armour'),('Works','worksplate'),('Left','left boarding leaves'),('Right','right boarding leaves'),('Casings','vestibule casings')]:
        row=data(part);offset=(0,0,0) if name=='Body' else row['pos']
        a=mesh('Azure Gate lead / '+name,B+'/SM_NightGate_'+name,pos(offset));ride(a)
        if name=='Body':
            c=a.static_mesh_component;i=c.get_material_index('HeadlampLens');assert i>=0;c.set_material(i,load(B+'/M_NightHalogenLens'))
    for name in ('instruments','fixed heel cup','hinged traction tread'):
        row=data(name);a=mesh('Azure Gate lead / '+name,row['mesh'],pos(row['pos']))
        apply(a.static_mesh_component,row);ride(a)
    a=spawn(u.SkeletalMeshActor,'Night local / cab operator',pos(data('operator')['pos']),R(yaw=-90),'Carriage / driving cab')
    c=a.skeletal_mesh_component;c.set_skeletal_mesh_asset(load('/Game/AetherMecha/Characters/TheRuby/AnimeCast/Miners/SK_Ruby_Miner_Tomas'))
    c.set_forced_lod(1);c.set_editor_property('visibility_based_anim_tick_option',u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
    c.set_editor_property('enable_update_rate_optimizations',False);a.set_actor_enable_collision(False)
    clip=load(dream+'/Performance/A_PlatformWait_Operator')
    assert c.skeletal_mesh_asset.skeleton==clip.get_editor_property('skeleton')
    c.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE);c.set_animation(clip)
    s=ride(a).add_track(u.MovieSceneSkeletalAnimationTrack).add_section();s.set_range(0,N);p=s.params;p.animation=clip;s.params=p
    row=data('sealed visor helmet');hat=mesh('Azure Gate lead / sealed visor helmet',row['mesh'],(0,0,0))
    apply(hat.static_mesh_component,row)
    snap=u.AttachmentRule.SNAP_TO_TARGET;hat.attach_to_component(c,'Bip01-Head',snap,snap,snap,False)
    hat.root_component.set_relative_location(V(*row['pos']),False,False)
    roll,pitch,yaw=row['rot'];hat.root_component.set_relative_rotation(R(roll=roll,pitch=pitch,yaw=yaw),False,False)
    hat.root_component.set_relative_scale3d(V(*row['scale']))
    for name,at,aim,color,power,w in [
        ('map light',(1542,25,263),(1528,0,220),(1.,.57,.28),.85,34),
        ('HUD wash',(1570,-37,194),(1523,0,235),(.19,.66,.83),.65,32),
        ('pedal wash',(1562,-36,157),(1542,2,110),(.40,.62,.76),.9,21),
        ('cab edge',(1544,-137,302),(1513,0,218),(.14,.35,.67),1.8,58)]:
        ride(g['rect']('Driving desk / '+name,pos(at),pos(aim),color,power,w,w*.64,165))
    for name in ('port headlamp','starboard headlamp'):
        row=data(name);roll,pitch,yaw=row['rot']
        light=spawn(u.SpotLight,'Azure Gate lead / '+name,pos(row['pos']),R(roll=roll,pitch=pitch,yaw=yaw))
        c=light.light_component;c.set_mobility(u.ComponentMobility.MOVABLE)
        c.set_intensity_units(u.LightUnits.CANDELAS);c.set_intensity(8300);c.set_light_color(u.LinearColor(1.,.72,.355,1.))
        c.set_inner_cone_angle(6.4);c.set_outer_cone_angle(15.2);c.set_attenuation_radius(4080.)
        c.set_volumetric_scattering_intensity(.54);c.set_cast_shadows(True);ride(light)


    air=data('light scattering in the air');block=mesh('Azure Gate lead / reflector beams in haze','/Engine/BasicShapes/Cube',pos(air['pos']),air['scale'],mat=B+'/M_NightHalogenAir')
    block.static_mesh_component.set_cast_shadow(False);ride(block)
