"""Pose the approved rig on the beach. All distances are metres in the authoring scene."""
from pathlib import Path
import bpy, sys, json, math
from mathutils import Vector, Quaternion, Matrix
from math import sin, cos, radians, sqrt

dst = Path(__file__).resolve().parents[1] / 'Source'
identity = sys.argv[-1]
jay = identity == 'Jay'
arm = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
sc = bpy.context.scene
sc.frame_start, sc.frame_end, sc.render.fps = 1, 1441, 24
arm.animation_data_clear()
bones = arm.pose.bones
for b in bones:
    b.matrix_basis = Matrix.Identity(4)
    b.rotation_mode = 'QUATERNION'
def update():
    bpy.context.view_layer.update()
def key(b, frame):
    b.keyframe_insert(data_path='rotation_quaternion', frame=frame)
def absolute(b, q):
    rest = b.bone.matrix_local.to_quaternion()
    base = b.parent.matrix.to_quaternion() @ b.parent.bone.matrix_local.to_quaternion().inverted() @ rest
    b.rotation_quaternion = base.inverted() @ q @ rest
    update()
def aim(b, direction):
    rest = (b.bone.tail_local-b.bone.head_local).normalized()
    absolute(b, rest.rotation_difference(direction.normalized()))
def local(b, q):
    basis = b.bone.matrix_local.to_quaternion()
    b.rotation_quaternion = basis.inverted() @ q @ basis
def rot(axis, deg):
    return Quaternion(axis, radians(deg))
update()
hip=bones['J_Bip_C_Hips'].head.z
# Keep the pelvis supported and solve the ankle to the original standing sole clearance.
vertical=(.087 if jay else .085)-hip
sys.path.insert(0,str(Path(__file__).resolve().parent))
from neoma_seat import pose_legs,sand
knees = {}
if not jay:knees=pose_legs(arm,sc,vertical,update)
for side,sign in [('L',1),('R',-1)]:
    prefix='J_Bip_'+side+'_'
    thigh,calf,foot=[bones[prefix+x] for x in ('UpperLeg','LowerLeg','Foot')]
    footz=foot.bone.head_local.z-.011
    if jay:
        a=thigh.head.copy()
        ankle=Vector((sign*.19,-.62 if side=='R' else -.59,footz-vertical))
        d=(ankle-a).length
        axis=(ankle-a)/d
        pole=Vector((sign*.31,-.25,1))
        perp=(pole-axis*pole.dot(axis)).normalized()
        l1,l2=thigh.bone.length,calf.bone.length
        along=(l1*l1-l2*l2+d*d)/(2*d)
        knee=a+along*axis+sqrt(l1*l1-along*along)*perp
        aim(thigh,knee-a);aim(calf,ankle-calf.head);absolute(foot,rot((1,0,0),0))
        knees[side]=(a,knee)
    for b in (thigh,calf,foot):key(b,1)
def ease(t):
    u=max(0,min(1,t)); return u*u*(3-2*u)
def pulse(t, start, release, width):
    return ease((t-start)/width)*(1.-ease((t-release)/width))

def rest_deform(bone):
    """Rigid delta from bind pose, evaluated from the current authored rotations."""
    rest = bone.bone.matrix_local
    delta = rest @ bone.matrix_basis @ rest.inverted()
    return rest_deform(bone.parent) @ delta if bone.parent else delta

def set_world_rotation(bone, rotation, parent_rotation, frame):
    basis = bone.bone.matrix_local.to_quaternion()
    bone.rotation_quaternion = basis.inverted() @ parent_rotation.inverted() @ rotation @ basis
    key(bone, frame)

def seat_arm(side, f, t, breathing, look, fly):
    sign = 1 if side=='L' else -1
    prefix = 'J_Bip_'+side+'_'
    shoulder, upper, lower, hand = [bones[prefix+n] for n in ('Shoulder','UpperArm','LowerArm','Hand')]
    hip_socket, knee = knees[side]
    support = not jay or side=='R'
    relax = ease((t-2.8-(2 if jay else 0))/3.3)
    notice = pulse(t,18.6 if jay else 17.2,22.5 if jay else 21.4,2.0)
    release = pulse(t,44.2 if jay else 44.8,48.1,1.7)
    breath = breathing*.29
    if jay and support:
        wrist = Vector((-.236,.111,.042-vertical))
        heading = Vector((-.51,.86,0))
        tilt, roll = 13.3,2.
        pole = Vector((-.64,.55+.17*release,-.81))
    elif jay:
        # The meaty part of the forearm rests across the raised knee. The hand hangs free inside it.
        wrist = knee+Vector((-.131,-.096,.041))
        wrist+=Vector((-.016*relax-.027*notice,-.017*relax+.012*release,.033*notice+.019*release))
        heading=Vector((-.88,-.47,0))
        tilt,roll=18+6*relax-11*notice,-12+6*notice+4*release
        pole=Vector((1.,-.50+.16*release,-.15-.14*relax+.09*notice))
    else:
        # Both arms bear weight. The wrist and finger pads stay on the same patch of sand.
        x,y=sign*(.212 if side=='L' else .210),(.063 if side=='L' else .081)
        wrist=Vector((x,y,sand(x,y)+(.0294 if side=='L' else .0309)-vertical))
        heading=Vector((sign*.62,.785,0))
        tilt,roll=(15.0 if side=='L' else 14.0),sign*.9
        pole=Vector((sign*.56,.72,-.53))
    shrug=-sign*(1.3+breath+1.7*notice-1.2*relax+.7*release)
    if not jay:shrug=sign*(10.5+.27*breath+.25*notice)
    local(shoulder,rot((0,1,0),shrug)@rot((0,0,1),sign*(-1.8+1.5*look)))
    key(shoulder,f)
    parent=rest_deform(shoulder)
    top=parent@upper.bone.head_local
    axis=wrist-top
    length=min(axis.length,upper.bone.length+lower.bone.length-.0002)
    axis.normalize()
    lateral=(pole-axis*pole.dot(axis)).normalized()
    reach=(upper.bone.length**2-lower.bone.length**2+length**2)/(2*length)
    elbow=top+axis*reach+lateral*sqrt(max(.000001,upper.bone.length**2-reach**2))
    upper_rotation=(upper.bone.tail_local-upper.bone.head_local).normalized().rotation_difference((elbow-top).normalized())
    lower_rotation=(lower.bone.tail_local-lower.bone.head_local).normalized().rotation_difference((wrist-elbow).normalized())
    set_world_rotation(upper,upper_rotation,parent.to_quaternion(),f)
    set_world_rotation(lower,lower_rotation,upper_rotation,f)
    heading.normalize()
    yaw=rot((0,0,1),math.degrees(math.atan2(heading.y,heading.x))-(0 if sign==1 else 180))
    hand_rotation=rot(heading,roll)@rot((-heading.y,heading.x,0),tilt)@yaw
    set_world_rotation(hand,hand_rotation,lower_rotation,f)
    # Independent knuckle arcs form a relaxed cascade. The planted palm keeps flatter contact.
    for n,finger in enumerate(('Index','Middle','Ring','Little')):
        for joint in range(1,4):
            if support:
                curve=(2.,4.,2.5)[joint-1]+n*.65+.55*breath
            else:
                curve=(8.,13.,8.)[joint-1]+n*(3.,3.6,2.1)[joint-1]+2.7*relax-3.0*notice+1.8*release+.55*sin(t*.5+n*.43)
            b=bones[prefix+finger+str(joint)]
            spread=sign*(1.7-n*1.35)*(1. if not support else -.6) if joint==1 else 0.
            local(b,rot((0,0,1),spread)@rot((0,1,0),sign*curve));key(b,f)
    for joint,amount in enumerate((10.,13.,8.),1):
        b=bones[prefix+'Thumb'+str(joint)]
        local(b,rot((0,0,1),sign*((9 if support else 14)-1.8*notice)/joint)@rot((0,1,0),sign*(amount+1.5*relax-2*notice)*(0.5 if support else 1.)));key(b,f)

hair=[b for b in bones if ('HairJoint' in b.name and b.parent and 'HairJoint' not in b.parent.name) or b.name.startswith('NM_Hair')][:18]
p=1.2 if jay else 0
for f in [*range(1,1442,6)]:
    t=(f-1)/24
    look=ease((t-(18.9 if jay else 17.5))/4.7)
    eyes=ease((t-(18.4 if jay else 16.8))/1.1)
    climb=ease((t-22)/12)
    fly=ease((t-44.1)/3.8)
    aloft=ease((t-44.65)/7.5)
    interest=pulse(t,15.6 if jay else 14.8,27.2 if jay else 25.7,3.0)
    turn=(18. if jay else 23.)*interest
    eye_lead=pulse(t,16.45 if jay else 16.03,17.14 if jay else 16.74,.20)-.65*pulse(t,22.8 if jay else 22.0,23.7 if jay else 22.8,.24)
    breathing=sin(1.27*t+p)+.21*sin(2.1*t)
    for name,q in [
        ('J_Bip_C_Chest',rot((1,0,0),(-2 if jay else -8)+.38*breathing-2.1*aloft)@rot((0,0,1),-1.7*look+2.3*fly)@rot((0,1,0),(-2.7+2.1*look-.9*fly if jay else 1.1-.9*look)+.3*breathing)),
        ('J_Bip_C_Neck',rot((0,0,1),4-7*look+7*fly+.29*turn)@rot((1,0,0),-6+7*look-4*climb+1.5*fly-8.5*aloft)),
        ('J_Bip_C_Head',rot((0,0,1),8-15*look+15*fly+.71*turn+.35*sin(t*.56+p))@rot((1,0,0),-11+14*look-7*climb+2*fly-16*aloft+.45*breathing))
    ]:
        b=bones[name]; local(b,q); key(b,f)
    for side in 'LR':
        seat_arm(side,f,t,breathing,look,fly)
        b=bones['J_Adj_'+side+'_FaceEye']
        local(b,rot((0,0,1),-3*(eyes-look)-2*look+3*fly+2.8*eye_lead)@rot((1,0,0),-3+6*eyes-4*climb+1*fly-6*aloft)); key(b,f)
    if not jay:
        for chain,phase in [('Back',1.9),('Left',.13),('Right',2.73),('FrontL',1.1),('FrontR',2.02)]:
            for j in range(1,5):
                b=bones['LH_Lock_'+chain+'_'+str(j)]
                a=t*.96+.38*sin(t*.36)-.24*j+phase
                strength=(.28+.23*j)*(.78+.22*sin(t*.37))
                local(b,rot((0,1,0),strength*(sin(a)+.33*sin(2.03*a)))@rot((1,0,0),strength*.49*cos(a-.32)))
                key(b,f)
    for i,b in enumerate(hair):
        local(b,rot((0,1,0),.8*sin(t*.91+.27*i)+.45*sin(t*1.7+p))); key(b,f)
sc.frame_set(1)
(dst/(identity+'_seat.json')).write_text(json.dumps({'vertical_cm':vertical*100,'foot_z':footz*100,'hip_z':hip*100}))
bpy.ops.object.select_all(action='DESELECT')
arm.hide_set(False); arm.select_set(True); bpy.context.view_layer.objects.active=arm
bpy.ops.export_scene.fbx(filepath=str(dst/('A_'+identity+'_Beach.fbx')),use_selection=True,object_types={'ARMATURE'},add_leaf_bones=False,axis_forward='-Y',axis_up='Z',bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_simplify_factor=.12)
print('BEACH_PERFORMANCE_DONE',identity,vertical)
