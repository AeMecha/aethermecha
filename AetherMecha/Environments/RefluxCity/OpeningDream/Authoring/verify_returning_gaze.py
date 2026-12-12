"""Check the published cockpit contacts, supported bench poses and binocular eyeline."""
import math,json
from pathlib import Path
import unreal as u
b='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
root=Path(__file__).resolve().parents[1];source=root/'Source'
out=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/StationAir')
assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(b+'/L_OpeningDream')
actors={a.get_actor_label():a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()}
ev=u.AnimPoseExtensions
def pose(name,t):
    return ev.get_anim_pose_at_time(u.load_asset(b+'/Performance/'+name),t,u.AnimPoseEvaluationOptions())
def bone(p,n):
    return ev.get_bone_pose(p,n,u.AnimPoseSpaces.WORLD)
def point(p,n):return bone(p,n).translation
report={}
for name in ['Kiln Gate local','Outer ring express','Shaft line | lower passenger shuttle','North wall passenger consist | car 1']:
    train=actors[name];driver=actors[name+' | operator'];helm=actors[name+' | sealed visor helmet']
    assert driver.get_attach_parent_actor()==train and helm.get_attach_parent_actor()==driver
    assert str(helm.root_component.get_attach_socket_name())=='Bip01-Head'
    want={'M_TrainLivery','M_TrainNickel','M_Windshield','M_CabHUD'}
    assert want.issubset({m.get_name() for m in train.static_mesh_component.get_materials()})
p=pose('A_PlatformWait_Operator',1.)
for side,sign in [('L',1),('R',-1)]:
    prefix='Bip01-'+side+'-'
    gaps=[];feet=[]
    for i in range(0,193,4):
        p=pose('A_PlatformWait_Operator',i/24.)
        # Compare the proximal and middle finger joints to the circumference of the grip.
        mid=point(p,prefix+'Finger21')
        gaps.append(math.hypot(mid.x-sign*27.0,mid.y-42.1))
        toe=point(p,prefix+'Toe0');pedal_z=102.9+(toe.y-26.)*.313
        feet.append(abs(77.+toe.z-pedal_z))
    assert max(gaps)<5.8,(side,gaps[:3]);assert max(feet)<3.2,(side,feet[0])
    report[side+' distances cm']={'max_middle_finger_to_stick_axis':max(gaps),'max_toe_to_pedal':max(feet)}
for n in ('Harlan','Ivo','Tomas'):
    for side in 'LR':
        values=[]
        for i in range(0,193,8):
            p=pose('A_PlatformWait_'+n,i/24.);pre='Bip01-'+side+'-'
            wrist=point(p,pre+'Hand');hip=point(p,pre+'Thigh');knee=point(p,pre+'Calf')
            leg=knee-hip;rel=wrist-hip;weight=min(1.,max(0.,sum(a*b for a,b in zip(rel.to_tuple(),leg.to_tuple()))/leg.length()**2))
            values.append((wrist-(hip+leg*weight)).length())
        assert max(values)<13.,(n,side,max(values))
        report[n+' '+side+' wrist to thigh centerline cm']=round(max(values),3)
route=json.loads((source/'Lhaeira_surface_route.json').read_text());marks=json.loads((source/'Lhaeira_camera_marks.json').read_text())
character=actors['Surface vision | Lhaeira'];ref=ev.get_reference_pose(character.skeletal_mesh_component.get_skeletal_mesh_asset().skeleton)
angles=[]
for frame in range(78,96):
    p=pose('A_Lhaeira_SurfaceGlimpse',1.+frame/24.)
    x,y,z,angle=route[frame];actor=u.Rotator(yaw=angle).quaternion()
    for side in 'LR':
        name='J_Adj_'+side+'_FaceEye';current=bone(p,name);rest=ev.get_ref_bone_pose(ref,name,u.AnimPoseSpaces.WORLD).rotation
        forward=(actor*current.rotation*u.Quat(-rest.x,-rest.y,-rest.z,rest.w)).rotate_vector(u.Vector(0,1,0))
        eye=actor.rotate_vector(current.translation)+u.Vector(x,y,z);v=u.Vector(*marks[frame][:3])-eye
        dot=sum(a*b for a,b in zip(forward.to_tuple(),v.to_tuple()))/(forward.length()*v.length())
        angles.append(math.degrees(math.acos(min(1.,max(-1.,dot)))))
assert max(angles)<1.8,max(angles);report['worst_final_eye_alignment_degrees']=max(angles)
(out/'Cab_Contacts_and_Eyeline.json').write_text(json.dumps(report,indent=2));print('VERIFIED_CAB_AND_EYELINE',report)

