"""Seat an animated operator in the leading cab of each powered consist."""
import unreal as u
V=u.Vector;R=u.Rotator
def crew(actors,performer,mesh,lamp,asset,base):
    fleet={a.get_actor_label():a for a in actors.get_all_level_actors()}
    take=base+'/Performance/A_PlatformWait_Operator'
    cast='/Game/AetherMecha/Characters/TheRuby/AnimeCast/Miners/SK_Ruby_Miner_Tomas'
    clip=asset(take);ref=u.AnimPoseExtensions.get_reference_pose(asset(cast).skeleton)
    read=lambda n:u.AnimPoseExtensions.get_ref_bone_pose(ref,n,u.AnimPoseSpaces.WORLD)
    head=read('Bip01-Head');center=(read('Bip01-LEye').translation+read('Bip01-REye').translation)*.5
    snap=u.AttachmentRule.SNAP_TO_TARGET
    def fasten(actor,parent,bone,pos,rot):
        actor.attach_to_component(parent,bone,snap,snap,snap,False)
        actor.root_component.set_relative_location(pos,False,False)
        actor.root_component.set_relative_rotation(rot,False,False)
    for label,nose in [('Kiln Gate local',1617.),('Outer ring express',1617.),('Shaft line | lower passenger shuttle',390.),('North wall passenger consist | car 1',390.)]:
        car=fleet[label]
        driver=performer(label+' | operator',cast,take,(0,0,0),0)
        driver.set_folder_path('Transit / Driving cabs');driver.set_actor_enable_collision(False)
        comp=driver.skeletal_mesh_component;comp.set_forced_lod(1)
        comp.set_editor_property('visibility_based_anim_tick_option',u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
        comp.set_editor_property('enable_update_rate_optimizations',False)
        driving=u.LightingChannels(channel0=False,channel1=False,channel2=True)
        if label=='Kiln Gate local':comp.set_editor_property('lighting_channels',driving)
        fasten(driver,car.root_component,'',V(nose-102,0,77),R(yaw=-90))
        helmet=mesh(label+' | sealed visor helmet','Fleet_PilotHelmet',(0,0,0),folder='Transit / Driving cabs')
        inv=u.Quat(-head.rotation.x,-head.rotation.y,-head.rotation.z,head.rotation.w)
        fasten(helmet,comp,'Bip01-Head',head.inverse_transform_location(center+V(0,-.6,.4)),(inv*R(yaw=90).quaternion()).rotator())
        helmet.root_component.set_relative_scale3d(V(*(1.08/s for s in head.scale3d.to_tuple())))
        if label=='Kiln Gate local':
            helmet.static_mesh_component.set_editor_property('lighting_channels',driving)
            for n,origin,aim,power,col,w in [('instruments',(-47,-37,194),(-94,0,235),.42,(.15,.76,.85),32),('overhead map lamp',(-75,25,263),(-89,0,218),.85,(1.,.67,.38),34),('pedal illumination',(-55,-36,157),(-75,2,110),1.1,(.44,.67,.77),21)]:
                loc=V(nose+origin[0],origin[1],origin[2]);target=V(nose+aim[0],aim[1],aim[2])
                actor=lamp('Cab | '+n,u.RectLight,(0,0,0),(1,0,0),power,col,w);actor.set_folder_path('Transit / Driving cabs')
                actor.light_component.set_editor_property('lighting_channels',driving);actor.light_component.set_attenuation_radius(152);actor.light_component.set_volumetric_scattering_intensity(0.)
                fasten(actor,car.root_component,'',loc,u.MathLibrary.find_look_at_rotation(loc,target))

