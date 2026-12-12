"""Place riders using their actual hip and hand positions in the recorded poses."""
import math
def passengers(ns):
    g=ns;u=g['u'];B=g['B'];dream=g['dream'];spawn=g['spawn'];load=g['load'];ride=g['ride'];N=g['N'];V=g['V'];R=g['R'];floor=g['floor'];rect=g['rect'];mesh=g['mesh'];groom=g['groom']
    def actor(name,p,yaw,model,take,offset=0,speed=1):
        a=spawn(u.SkeletalMeshActor,name,p,R(yaw=yaw),'Carriage / passengers');sk=a.skeletal_mesh_component;asset=load(model);clip=load(take)
        assert asset.skeleton==clip.get_editor_property('skeleton'),(model,take)
        sk.set_skeletal_mesh_asset(asset);sk.set_forced_lod(1);sk.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE);sk.set_animation(clip)
        sk.set_editor_property('visibility_based_anim_tick_option',u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES);sk.set_editor_property('enable_update_rate_optimizations',False)
        s=ride(a).add_track(u.MovieSceneSkeletalAnimationTrack).add_section();s.set_range(0,N);param=s.params;param.animation=clip;param.play_rate=u.MovieSceneTimeWarpExtensions.make_time_warp(speed);param.first_loop_start_frame_offset=u.FrameNumber(round(offset*24000));s.params=param
        return a,sk
    for n,x,y,off,spd in [('Harlan',-290,86,3.24,.92),('Ivo',215,-86,.83,.86),('Tomas',-290,-86,5.1,1.06)]:
        take=dream+'/AzureGate/Passengers/A_AzureGate_'+n
        clip=load(take);p=u.AnimPoseExtensions.get_anim_pose_at_time(clip,off,u.AnimPoseEvaluationOptions())
        def joint(b):return u.AnimPoseExtensions.get_bone_pose(p,b,u.AnimPoseSpaces.WORLD).translation
        axis=joint('Bip01-L-Calf')-joint('Bip01-L-Thigh');yaw=-math.degrees(math.atan2(axis.y,axis.x))
        pivot=R(yaw=yaw).quaternion().rotate_vector(joint('Bip01-Pelvis'))
        a,sk=actor(n+' / off shift',(x+5-pivot.x,y-pivot.y,floor+66-pivot.z),yaw,'/Game/AetherMecha/Characters/TheRuby/AnimeCast/Miners/SK_Ruby_Miner_'+n,take,off,spd)
        if n=='Ivo':
            i=sk.get_material_index('Anime portrait')
            if i>=0:sk.set_material(i,load(dream+'/AzureGate/Passengers/MI_Ivo_StationFace'))
    # Neoma stands clear of both seat rows, next to a thin grab stanchion.
    a,sk=actor('Neoma / by the vestibule rail',(-205,-11,floor+3),-74,'/Game/AetherMecha/Characters/Neoma/SK_Neoma',B+'/A_Neoma_Local')
    for i,slot in enumerate(sk.skeletal_mesh_asset.materials):
        name=str(slot.material_slot_name).removeprefix('NM_')
        if name in ('Linen','Crochet','Ivory','Face','Body'):sk.set_material(i,load(B+'/MI_Transit_'+name))
        if name in ('Hair','Champagne'):sk.set_material(i,load(dream+'/Grooms/CloudWind/M_CloudCardMask'))
    gc=groom(a,g['seq'],'Neoma / vent-combed champagne fibers',B+'/GR_Neoma_Transit',load(B+'/M_Transit_Flax'),load(B+'/Neoma_RailBreeze_strands_cache'),u.Transform(),[(0,N,1.,0)])
    gc.get_owner().tags=['NightTransit']
    q=R(yaw=-74).quaternion().rotate_vector(V(-24.,23.,115))
    px,py=-205+q.x,-11+q.y
    rod=mesh('Vestibule / brushed grab rail','/Engine/BasicShapes/Cylinder',(px,py,floor+121),(.030,.030,2.43),mat='TrainNickel');ride(rod)
    for label,p,aim,col,cd,w in [
        ('Warm overhead on the seating',(-160,-22,328),(-283,43,218),(.80,.44,.27),3.4,100),
        ('Station light along her hair',(-245,71,279),(-205,-11,232),(.25,.52,.89),3.8,65),
        ('Saloon face bounce',(-118,-72,256),(-202,-13,233),(.88,.57,.43),2.3,50),
        ('Far bench practical',(254,-5,306),(213,-86,214),(.39,.61,.80),4.,75)]:
        b=ride(rect(label,p,aim,col,cd,w,52,350))

