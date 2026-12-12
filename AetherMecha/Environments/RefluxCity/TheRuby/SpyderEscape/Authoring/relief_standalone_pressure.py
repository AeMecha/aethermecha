"""Standalone performance and set dressing for the keeper and refuge aftershock."""
import json
import math
from pathlib import Path
import random
import unreal as u

from relief_cues import fallen_position, ramp, SHELTER
from relief_standalone_joint_fit import qmul, inv

here=Path(__file__).resolve().parent
exec((here/'relief_overrun_import.py').read_text().split('tex=imp(')[0])


def tug(f):
    # The existing feeding cache lifts on its frames 48 and 67.
    return sum(strength*math.exp(-((f-peak)/width)**2) for peak,width,strength in
               ((720,3.,1.),(739,4.,.80),(777,3.8,.57)))


def driven_pose(folder):
    src=asset('A_Rail_Still3')
    name='A_LockNine_PassiveWeight';path=folder+name
    anim=E.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(src.get_path_name().split('.')[0],path)
    ex=u.AnimPoseExtensions
    pose=ex.get_anim_pose_at_time(src,0.,u.AnimPoseEvaluationOptions())
    c=anim.controller;c.open_bracket('Weight carried by the shoulder',False)
    c.set_frame_rate(u.FrameRate(24,1),False);c.set_number_of_frames(u.FrameNumber(222),False)
    # The crown and collar move first. The load only reaches the loose hand
    # and hips through the torso, then settles back onto the grating.
    joints={'C_Head':(.1,-5.,2.,2.),'C_Neck':(.4,-3.,1.4,-1.),'C_UpperChest':(.7,-3.8,2.7,2.),
            'C_Chest':(1.3,-2.3,1.7,.8),'C_Spine':(2.,-1.4,.8,.6),'C_Hips':(2.7,-.9,0.,1.),
            'L_UpperArm':(1.4,-3.1,.4,1.6),'R_UpperArm':(1.8,2.,1.2,-2.4),
            'R_LowerArm':(2.4,-1.5,1.7,3.),'L_Hand':(3.1,-2.,2.2,1.6)}
    for suffix,(delay,roll,pitch,yaw) in joints.items():
        bone='J_Bip_'+suffix;l=ex.get_bone_pose(pose,bone,u.AnimPoseSpaces.LOCAL)
        qw=ex.get_bone_pose(pose,bone,u.AnimPoseSpaces.WORLD).rotation.to_tuple()
        poses=[];rots=[]
        for f in range(662,885):
            load=tug(f-delay)-.20*tug(f-delay-4.)
            dq=u.Rotator(roll=roll*load,pitch=pitch*load,yaw=yaw*load).quaternion().to_tuple()
            rot=qmul(l.rotation.to_tuple(),qmul(inv(qw),qmul(dq,qw)))
            poses.append(l.translation);rots.append(u.Quat(*rot))
        if not c.set_bone_track_keys(bone,poses,rots,[l.scale3d]*len(poses),False):
            c.add_bone_curve(bone,False);assert c.set_bone_track_keys(bone,poses,rots,[l.scale3d]*len(poses),False)
    c.close_bracket(False);assert E.save_loaded_asset(anim,False)
    return anim


def build_materials():
    global mat
    mat=make('ExchangeRunoff');mat.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
    uv=node(u.MaterialExpressionTextureCoordinate)
    code="""float2 p=UV*2.-1.; float a=atan2(p.y,p.x);
float edge=.83+.09*sin(3.*a+.8)+.052*cos(5.*a)+.026*sin(11.*a+.3)+.011*sin(24.*a);
float r=length(p)/edge;
"""
    out(custom(code+'return 1.-smoothstep(.97,1.,r);',{'UV':uv},1),'OPACITY_MASK')
    out(custom(code+'return lerp(float3(.105,.0028,.005),float3(.048,.001,.003),smoothstep(.46,.98,r));',{'UV':uv}),'BASE_COLOR')
    out(custom(code+'return .16+.12*smoothstep(.71,1.,r)+.035*sin(31.*p.y+2.*sin(4.*p.x));',{'UV':uv},1),'ROUGHNESS')
    out(color((.0115,.0002,.00025)),'EMISSIVE_COLOR');out(scalar(.42),'SPECULAR');save(mat);pool=mat
    mat=make('CeilingSpall');mat.set_editor_property('two_sided',True);mat.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
    uv=node(u.MaterialExpressionTextureCoordinate)
    out(custom('float2 p=UV*2.-1.; return 1.-max(abs(p.x+.27*p.y)*.98,abs(p.y-.17*p.x)+.22*abs(p.x));',{'UV':uv},1),'OPACITY_MASK')
    out(custom('return lerp(float3(.054,.047,.042),float3(.22,.16,.095),saturate(.48+.36*(UV.x-UV.y)+.16*sin(61.*UV.x+19.*UV.y)));',{'UV':uv}),'BASE_COLOR')
    out(scalar(.76),'ROUGHNESS');save(mat)
    return pool,mat


def stage(body,root,actors,subsystem,key,clear,folder):
    pool,scale_mat=build_materials()
    def prop(label,material):
        tag='Lock Nine standalone | '+label
        ob=actors.get(tag) or subsystem.spawn_actor_from_class(u.StaticMeshActor,u.Vector())
        ob.set_actor_label(tag);ob.set_folder_path('Lock Nine/Standalone');ob.set_actor_enable_collision(False)
        comp=ob.static_mesh_component;comp.set_mobility(u.ComponentMobility.MOVABLE)
        comp.set_static_mesh(u.load_asset('/Engine/BasicShapes/Plane'));comp.set_material(0,material);comp.set_cast_shadow(False)
        ob.set_actor_hidden_in_game(True)
        return ob,root.get(tag) or body.add_possessable(ob)
    def visibility(b,lo,hi):
        tr=next(iter(b.find_tracks_by_type(u.MovieSceneVisibilityTrack)),None) or b.add_track(u.MovieSceneVisibilityTrack)
        sec=next(iter(tr.get_sections()),None) or tr.add_section();sec.set_range(0,1488)
        ch=sec.get_all_channels()[0];clear(ch)
        for f,visible in ((0,False),(lo,True),(hi,False)):ch.add_key(u.FrameNumber(f),visible)
    def transform(b):
        tr=next(iter(b.find_tracks_by_type(u.MovieScene3DTransformTrack)),None) or b.add_track(u.MovieScene3DTransformTrack)
        sec=next(iter(tr.get_sections()),None) or tr.add_section()
        return sec,sec.get_all_channels()

    poses=json.loads((D/'FallenThermalPoses.json').read_text())[3]
    ax,ay,az=fallen_position(3)
    # Unit 3 faces 180 degrees on the floor. Place the jaw at the visor centre.
    hx,hy=ax-poses['C_Head'][0],ay-poses['C_Head'][1]+4.
    records=json.loads((D/'LockNine_WarningBlocking.json').read_text())
    size=json.loads((D/'WarningPaths.json').read_text())['size'][57]
    who=records['ids'].index(57)
    b=root['Unit Two swarm | 57'];_,ch=transform(b)
    for axis in (0,1,2):clear(ch[axis])
    for i,row in enumerate(records['frames']):
        f=698+i;x,y,z,yaw=row[who];angle=math.radians(yaw)
        # Local mandibular surface measured on the deformation cache in cm.
        dx=size*(-10.*math.cos(angle)-49.*math.sin(angle))
        dy=size*(-10.*math.sin(angle)+49.*math.cos(angle))
        weight=ramp(f,698,710)*(1-ramp(f,776,801))
        reaction=tug(f)
        for k,val in enumerate((x+weight*(hx-dx-x+1.6*reaction),y+weight*(hy-dy-y-2.1*reaction),z+weight*(1.8+1.8*reaction))):
            key(ch[k],f,val)
    for part in ('Hide','Marrow','Alloy','Eyes','Feelers'):
        b=root['Unit Two swarm | 57 | '+part]
        sec=min(b.find_tracks_by_type(u.MovieSceneGeometryCacheTrack)[0].get_sections(),key=lambda s:s.get_start_frame())
        p=sec.params;p.play_rate=1.;p.first_loop_start_frame_offset=u.FrameNumber(26000);sec.params=p

    keeper=root['Lock keeper 03 | municipal rescue'];anim=driven_pose(folder)
    sec=next(s for s in keeper.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0].get_sections() if s.get_start_frame()==662)
    params=sec.params;params.animation=anim;sec.params=params
    for i,(x,y,sx,sy,yaw) in enumerate([(hx+3,hy-16,.98,1.31,18),(hx-7,hy-55,.63,.94,21),(hx+36,hy-29,.25,.68,-39)]):
        ob,b=prop('runoff '+str(i),pool);ob.set_actor_location_and_rotation(u.Vector(x,y,4.65+.075*i),u.Rotator(yaw=yaw),False,False)
        ob.set_actor_scale3d(u.Vector(sx,sy,1));visibility(b,698,868)

    rng=random.Random(9927)
    for j in range(36):
        ob,b=prop('ceiling scale %02d'%j,scale_mat);sec,channels=transform(b)
        born=SHELTER+rng.choice((0,1,2,3,5,9,13))+rng.randrange(5)
        x=rng.uniform(-205,120);y=rng.choice((3020,3160,3320))+rng.uniform(-69,73);z=rng.uniform(405,435)
        dx,dy=rng.uniform(-36,36),rng.uniform(-24,28);rot=rng.uniform(0,180);spin=rng.uniform(-185,185)
        width=rng.uniform(.020,.073);height=width*rng.uniform(1.1,2.4)
        sec.set_range(born,952);visibility(b,born,952)
        for channel in channels:clear(channel)
        for f in range(born,952):
            t=(f-born)/24;pos=(x+dx*t+1.4*math.sin(t*6+rot),y+dy*t,max(3.2,z-410*t*t),
                                rot+spin*t,19+39*math.sin(t*5+rot),rot-spin*.33*t,width,height,1)
            for channel,v in zip(channels,pos):key(channel,f,v)

