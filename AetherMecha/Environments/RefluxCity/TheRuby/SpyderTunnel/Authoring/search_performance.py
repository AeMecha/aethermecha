"""Retarget the underworks search, turn and escape using a slow human walk."""
from pathlib import Path
import bpy,math,json
import numpy as np
from math import sin,cos,pi,radians,sqrt
from mathutils import Quaternion,Vector,Matrix
src=Path(__file__).resolve().parents[1]/'Source';sc=bpy.context.scene
arm=next(o for o in sc.objects if o.type=='ARMATURE');arm.animation_data_clear();bones=arm.pose.bones
for bone in bones:bone.matrix_basis=Matrix.Identity(4);bone.rotation_mode='QUATERNION'
def sm(x):
    x=max(0.,min(1.,x));return x*x*(3.-2.*x)
def envelope(t,keys):
    for (lo,a),(hi,b) in zip(keys,keys[1:]):
        if t<hi:return a+(b-a)*sm((t-lo)/(hi-lo))
    return keys[-1][1]
def bell(t,lo,hi):
    return sin(pi*max(0.,min(1.,(t-lo)/(hi-lo))))**2
def quat(axis,angle):return Quaternion(axis,radians(angle))
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from follow_walk import plan,captured
escape='--escape' in sys.argv
follow='--backtrack' in sys.argv or escape
prefix='Recognition' if escape else 'Backtrack' if follow else 'Search'
N=301 if escape else 601 if follow else 495
time=(np.arange(N)+(600 if escape else 0))/24
route,plants,yaws,walking,phase,landings=plan(time,prefix)
(src/(prefix+'Route.json')).write_text(json.dumps((route if follow else route[:,:3]).round(5).tolist(),separators=(',',':')))
(src/(prefix+'Footfalls.json')).write_text(json.dumps(landings))
recent={}
def rot(name,q):
    # Rotations are keyed in each bone's own axes, with a continuous quaternion hemisphere.
    b=bones[name];previous=recent.get(name)
    if previous and previous.dot(q)<0:q.negate()
    b.rotation_quaternion=q;b.keyframe_insert(data_path='rotation_quaternion',frame=f)
    recent[name]=q.copy()
def local(name,q):
    b=bones[name];p=b.bone.matrix_local.to_quaternion();rot(name,p.inverted()@q@p)
def delta(b):
    l=b.bone.matrix_local;local_m=Matrix.LocRotScale(b.location,b.rotation_quaternion,b.scale);return (delta(b.parent) if b.parent else Matrix.Identity(4))@l@local_m@l.inverted()
def aim(n,child,direction):
    b=bones[n];par=delta(b.parent).to_quaternion();neutral=b.bone.matrix_local.to_quaternion()
    axis=bones[child].bone.head_local-b.bone.head_local
    shift=(par@axis).rotation_difference(direction)
    rot(n,neutral.inverted()@par.inverted()@shift@par@neutral)
def leg(sg,side,target,angle,knee_line):
    pre='J_Bip_'+side+'_';u,m,e=[bones[pre+n] for n in ('UpperLeg','LowerLeg','Foot')];par=delta(u.parent)
    top=par@u.bone.head_local
    a=(m.bone.head_local-u.bone.head_local).length;b=(e.bone.head_local-m.bone.head_local).length
    axis=(target-top).normalized();d=np.clip((target-top).length,abs(a-b)+.001,a+b-.0003);along=(a*a-b*b+d*d)/(2*d)
    pole=Vector((sg*.055+knee_line,-1,0));joint=top+axis*along+(pole-axis*pole.dot(axis)).normalized()*sqrt(max(0,a*a-along*along))
    aim(u.name,m.name,joint-top);aim(m.name,e.name,target-joint)
    basis=e.bone.matrix_local.to_quaternion();rot(e.name,basis.inverted()@delta(e.parent).to_quaternion().inverted()@quat(X,angle)@basis)
def pocket_pose(side, side_sign, prefix, weight):
    # The entry point follows the two skin weights on the slanted leather welt.
    # Form the elbow triangle toward the back, then slide the fingers down and in.
    wrist_rest=Vector((side_sign*.184,-.142,1.004))
    hips=delta(bones['J_Bip_C_Hips']);spine=delta(bones['J_Bip_C_Spine'])
    wrist=(hips@wrist_rest).lerp(spine@wrist_rest,.11)
    wrist+=hips.to_quaternion()@Vector((side_sign*.0018*sin(ph+side_sign),.0023*sin(ph),.0028*cos(ph+side_sign)))
    upper,fore,hand=[bones[prefix+n] for n in ('UpperArm','LowerArm','Hand')]
    top=delta(upper.parent)@upper.bone.head_local
    a=(fore.bone.head_local-upper.bone.head_local).length
    b=(hand.bone.head_local-fore.bone.head_local).length
    # Follow the outside of the gusset on the way out. The palm first
    # lifts through the opening, then swings around the side of the duster.
    elbow_free=delta(fore)@fore.bone.head_local
    free_hand_q=delta(hand).to_quaternion()
    free_wrist=delta(hand)@hand.bone.head_local
    v=1.-weight
    wrist=wrist.lerp(free_wrist,v)
    arch=sin(pi*v)
    wrist+=hips.to_quaternion()@Vector((side_sign*.041*arch,-.033*arch,.079*arch))
    axis=(wrist-top).normalized();dist=(wrist-top).length
    d=(a*a-b*b+dist*dist)/(2*dist)
    pole=(hips.to_quaternion()@Vector((side_sign*.29,.87,-.13))).lerp((elbow_free-top).normalized(),v)
    elbow=top+axis*d+(pole-axis*pole.dot(axis)).normalized()*sqrt(max(0,a*a-d*d))
    aim(upper.name,fore.name,elbow-top);aim(fore.name,hand.name,wrist-elbow)
    rest_axis=bones[prefix+'Middle1'].bone.head_local-hand.bone.head_local
    inward=hips.to_quaternion()@Vector((-side_sign*.20,.26,-.946)).normalized()
    world=rest_axis.normalized().rotation_difference(inward)
    world=world.slerp(free_hand_q,v)
    local_basis=hand.bone.matrix_local.to_quaternion()
    rot(hand.name,local_basis.inverted()@delta(hand.parent).to_quaternion().inverted()@world@local_basis)
    if weight==1:
        error=((delta(hand)@hand.bone.head_local)-wrist).length
        assert error<.0004,(side,error)

def clear_sleeve(direction, joint, length, outer, side, waist):
    # Preserve the measured fore/aft swing while placing the endpoint outside
    # the leather in the moving pelvis frame. The soft maximum avoids a kink.
    frame=waist.to_quaternion()
    d=frame.inverted()@direction
    x=side*(waist.inverted()@joint).x
    # A swinging arm can pass in front of or behind the rounded flank.
    # Reserve the fullest clearance at the side seam, then ease inward.
    end_y=(waist.inverted()@joint).y + d.y*length
    shell_width=outer*sqrt(max(.50,1.-((end_y+.022)/.215)**2))
    required=(shell_width+.04-x)/length
    gap=required-side*d.x
    new_x=side*(side*d.x+.5*(gap+sqrt(gap*gap+.0004)))
    new_x=min(.89,max(-.89,new_x))
    q=sqrt((1.-new_x*new_x)/max(.0001,d.y*d.y+d.z*d.z))
    return frame@Vector((new_x,d.y*q,d.z*q))

def mix(v,w,g):return v.lerp(w,g).normalized()
head_turn=[(0,-16),(1.28,5),(2.35,27),(3.37,24),(4.36,-20),(5.55,-24),(6.60,7),(7.88,15),(9.24,-12),(10.6,-5),(11.85,22),(13.3,24),(14.55,-8),(15.4,-12),(16.5,12),(17.74,-35),(19.78,-35),(20.38,46),(20.58,53)]
dip=[(0,7),(1.4,10),(2.3,4),(3.7,7),(4.8,15),(6.8,12),(8.4,4),(10.42,7),(11.8,13),(13.4,9),(15.8,16),(17.9,5),(19.75,5),(20.41,10),(20.58,12)]
hip_offsets=[];joints=[];contact=[]
sc.frame_start=1;sc.frame_end=N;sc.render.fps=24
for i,t in enumerate(time):
    f=i+1
    ph=phase[i];moving=walking[i]
    inspect=envelope(t,[(0,0),(2,.17),(3.25,.35),(4.6,.09),(6.0,.42),(8.2,.12),(10,.36),(11.65,.82),(13.35,.63),(14.8,.14),(17,.86),(20.6,.68)])
    if follow:
        head_turn=[(0,53),(.59,59),(1.23,42),(1.69,33),(2.47,10),(3.57,4),(4.46,-12),(6.12,-22),(7.72,5),(8.44,-5),(9.04,-4),(9.65,15),(11.19,-14),(12.55,-22),(14.73,12),(16.72,5),(18.75,4),(20.33,-3),(21.4,7),(22.6,9),(25,4)]
        dip=[(0,12),(2.8,7),(5.1,12),(7.2,5),(7.94,13),(8.56,19),(9.03,19),(10.1,7),(12.2,3),(14.3,13),(16.65,7),(19.5,4),(21,0),(22.6,-3),(25,1)]
        inspect=envelope(t,[(0,.68),(1.5,.55),(4.2,.27),(9.2,.49),(14.9,.34),(17.4,.75),(20.1,.61),(21.4,.20),(25,.35)])
    if escape:
        head_turn.extend([(25.8,3),(27.1,.7),(30.8,.2),(32.9,-1.5),(34.30,-4.),(36.25,-4.9),(37.5,-4.5)])
        dip.extend([(26.0,-.6),(28.5,-.1),(30.6,.5),(33.8,.9),(35.45,1.7),(37.5,1.)])
        inspect=envelope(t,[(25,.35),(26.4,.23),(30.1,.21),(33.7,.17),(35.5,.23),(37.5,.27)])
    turn=envelope(t,head_turn);lag=envelope(t-.22,head_turn);chin=envelope(t,dip)
    hip=bones['J_Bip_C_Hips']
    # The captured shoulders, pelvis and foot rock all share the heel clock.
    # Idle and searching gestures fade back during the spoken lines.
    rise=captured('rise',ph)*moving
    shift=Vector((.76*captured('side',ph)*moving,.36*captured('surge',ph)*moving,
                  -.053+.70*rise+.011*moving-.012*inspect+.0020*sin(1.44*t)))
    if follow and not escape:
        shift.z-=.010*bell(t,8.28,9.16)
    if escape:
        transfer=envelope(t,[(25,0),(29,.05),(31,.22),(33.65,1),(34.32,1),(35.1,0)])
        shift+=Vector((.009*transfer,.016*transfer,-.005*transfer))
    pelvis_yaw=captured('pelyaw',ph)*moving*.72
    pelvis_roll=-captured('pelroll',ph)*moving*.70
    local(hip.name,quat(Z,pelvis_yaw+.08*lag)@quat(Y,pelvis_roll))
    h=yaws[i];targets={}
    for side in ('L','R'):
        rest=bones['J_Bip_'+side+'_Foot'].bone.head_local
        wx,wy,z,angle,foot_heading=plants[side][i]
        dx=wx-route[i,0]*.01;dy=wy-route[i,1]*.01
        targets[side]=Vector((cos(h)*dx-sin(h)*dy,rest.y-sin(h)*dx-cos(h)*dy,rest.z+z))
    # Lower the pelvis smoothly near full extension, leaving a little bend in
    # either knee. This also handles Spyder's different calf and boot lengths.
    rot_hip=hip.bone.matrix_local.to_quaternion()@hip.rotation_quaternion@hip.bone.matrix_local.to_quaternion().inverted()
    for side in ('L','R'):
        upper,knee,ankle=[bones['J_Bip_'+side+'_'+n].bone.head_local for n in ('UpperLeg','LowerLeg','Foot')]
        leg_length=(knee-upper).length+(ankle-knee).length-.004
        top=hip.bone.head_local+rot_hip@(upper-hip.bone.head_local)
        offset=top+shift-targets[side]
        ceiling=sqrt(max(.01,leg_length**2-offset.x**2-offset.y**2))+targets[side].z-top.z
        gap=shift.z-ceiling
        shift.z-=.5*(gap+sqrt(gap*gap+.000016))
    hip_offsets.append([round(shift.x*100,6),round(-shift.y*100,6),round(shift.z*100,6)])
    hip.location=hip.bone.matrix_local.to_3x3().inverted()@shift;hip.keyframe_insert(data_path='location',frame=f)
    rib_yaw=captured('ribyaw',ph)*moving*.77-pelvis_yaw
    rib_roll=-captured('ribroll',ph)*moving*.72-pelvis_roll
    local('J_Bip_C_Spine',quat(X,3.3+6*inspect+1.0*sin(1.22*t))@quat(Z,.50*rib_yaw+.08*lag))
    local('J_Bip_C_Chest',quat(Z,.50*rib_yaw+.12*lag)@quat(Y,rib_roll+1.*sin(.71*t)+1.2*inspect))
    local('J_Bip_C_Neck',quat(Z,.28*turn)@quat(X,.36*chin-2))
    local('J_Bip_C_Head',quat(Z,.44*turn)@quat(X,.64*chin-3)@quat(Y,2.4*sin(.64*t)+2.8*inspect))
    for side,sg in [('L',1),('R',-1)]:
        pre='J_Bip_'+side+'_';rest=bones[pre+'Foot'].bone.head_local
        wx,wy,z,angle,foot_heading=plants[side][i]
        target=targets[side]
        leg(sg,side,target,angle,float(captured(side+'knee',ph))*moving*1.0)
        foot=bones[pre+'Foot'];basis=foot.bone.matrix_local.to_quaternion()
        rot(foot.name,basis.inverted()@delta(foot.parent).to_quaternion().inverted()@quat(Z,math.degrees(foot_heading-h))@quat(X,angle)@basis)
        actual=delta(foot)@rest
        contact.append((actual-target).length)
        look=envelope(t+.10,head_turn)-turn
        glance=.18*turn+.6*look
        if not follow:
            glance+=envelope(t,[(0,0),(19.42,0),(19.63,18),(19.91,18),(20.43,0)])
        if escape:
            glance+=envelope(t,[(25,0),(29,2),(32,1),(33.75,3.0),(34.28,4.5),(35.10,0)])
        local('J_Adj_'+side+'_FaceEye',quat(Z,glance)@quat(X,.12*chin))
        local(pre+'Shoulder',quat(Y,sg*1.1+.12*rib_roll)@quat(Z,-.10*rib_yaw))
        reach=inspect*(.84 if side=='L' else .30)*(1-.79*moving)
        up=Vector(captured(side+'upper',ph)).normalized()
        fore=Vector(captured(side+'fore',ph)).normalized()
        up=mix(Vector((sg*.21,-.035,-1)).normalized(),up,.92*moving)
        fore=mix(Vector((sg*.084,-.28,-1)).normalized(),fore,.91*moving)
        up=mix(up,Vector((sg*.26,-.63,-.85)).normalized(),reach)
        fore=mix(fore,Vector((sg*.11,-.95,-.24)).normalized(),reach)
        upper,elbow,wrist=[bones[pre+n] for n in ('UpperArm','LowerArm','Hand')]
        waist=delta(hip);top=delta(upper.parent)@upper.bone.head_local
        up=clear_sleeve(up,top,(elbow.bone.head_local-upper.bone.head_local).length,.219,sg,waist)
        aim(upper.name,elbow.name,up)
        joint=delta(elbow.parent)@elbow.bone.head_local
        fore=clear_sleeve(fore,joint,(wrist.bone.head_local-elbow.bone.head_local).length,.208,sg,waist)
        aim(elbow.name,wrist.name,fore)
        local(pre+'Hand',quat(X,-4+6*reach)@quat(Z,sg*(3+5*reach)))
        pocket=1.-sm((t-(6.62 if side=='L' else 7.06))/.86)
        if follow:pocket=0.
        if pocket>0:pocket_pose(side,sg,pre,pocket)
        for j,d in enumerate(('Index','Middle','Ring','Little')):
            for k,ang in ((1,16),(2,25),(3,13)):
                local(pre+d+str(k),quat(Y,sg*((1.-.79*pocket)*ang+3*j+3*sin(t*1.17+.7*j)-(1. if j==0 else .34)*reach*12)))
    joints.append([np.array(delta(bones['J_Bip_C_'+n])).tolist() for n in ('Head','UpperChest')])
(src/(prefix+'HipOffsets.json')).write_text(json.dumps(hip_offsets,separators=(',',':')))
np.save(src/(prefix+'HeadChest.npy'),np.array(joints))
assert max(contact)<.001,max(contact)
print('STANCE_MAX_CM',max(contact)*100)
sc.frame_set(1);bpy.ops.object.select_all(action='DESELECT');arm.hide_set(False);arm.select_set(True);bpy.context.view_layer.objects.active=arm
bpy.ops.export_scene.fbx(filepath=str(src/('A_Spyder_'+prefix+'.fbx')),use_selection=True,object_types={'ARMATURE'},bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_simplify_factor=.035,add_leaf_bones=False,axis_forward='-Y',axis_up='Z')

