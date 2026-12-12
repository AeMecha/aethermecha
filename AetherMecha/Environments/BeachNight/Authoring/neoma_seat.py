"""The beach long-sit in the character's bind coordinates, in metres."""
from math import cos, radians, sin, sqrt
from mathutils import Matrix, Quaternion, Vector
from coast import height
from shore_camera import NEOMA

def sand(x,y):
    yaw=radians(174.)
    wx=NEOMA[0]+100*(cos(yaw)*x+sin(yaw)*y)
    wy=NEOMA[1]+100*(-sin(yaw)*x+cos(yaw)*y)
    return .01*(height(wx,wy)-height(*NEOMA))

def frame(along,side):
    z=along.normalized()
    x=(side-z*z.dot(side)).normalized()
    return Matrix((x,z.cross(x),z)).transposed().to_quaternion()

def pose_legs(arm,scene,vertical,update):
    knees={}
    for side,sign in [('L',1),('R',-1)]:
        thigh,calf,foot=[arm.pose.bones['J_Bip_'+side+'_'+n] for n in ('UpperLeg','LowerLeg','Foot')]
        a=thigh.head.copy()
        roll=Quaternion((0,1,0),radians(sign*4.))
        splay=Quaternion((0,0,1),radians(sign*(9. if sign==1 else 11.)))
        pitch=Quaternion((1,0,0),radians(-63. if sign==1 else -59.))
        footrot=splay@roll@pitch
        sole=scene.objects[side+' Heel-to-toe outsole']
        offsets=[footrot@(sole.matrix_world@v.co-foot.bone.head_local) for v in sole.data.vertices]
        l1,l2=thigh.bone.length,calf.bone.length
        span2=l1*l1+l2*l2+2*l1*l2*cos(radians(9. if sign==1 else 12.))
        x=sign*(.113 if sign==1 else .122)
        y=-.758
        for _ in range(4):
            z=max(sand(x+v.x,y+v.y)-v.z for v in offsets)-vertical+.0005
            y=a.y-sqrt(span2-(x-a.x)**2-(z-a.z)**2)
        ankle=Vector((x,y,z))
        d=(ankle-a).length
        axis=(ankle-a)/d
        pole=Vector((sign*.20,0,1))
        perp=(pole-axis*pole.dot(axis)).normalized()
        length=(l1*l1-l2*l2+d*d)/(2*d)
        knee=a+axis*length+perp*sqrt(l1*l1-length*length)
        hinge=(knee-a).cross(ankle-knee).normalized()
        for b,along in [(thigh,knee-a),(calf,ankle-knee),(foot,None)]:
            q=footrot if along is None else frame(along,hinge)@frame(b.bone.tail_local-b.bone.head_local,Vector((1,0,0))).inverted()
            rest=b.bone.matrix_local.to_quaternion()
            parent=b.parent.matrix.to_quaternion()@b.parent.bone.matrix_local.to_quaternion().inverted()
            b.rotation_quaternion=rest.inverted()@parent.inverted()@q@rest
            update()
        knees[side]=(a,knee)
    return knees
