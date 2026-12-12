"""A handheld announcement, with an independent breath, gaze, gesture and weight track."""
from pathlib import Path
from math import sin,cos,pi,radians,sqrt
from mathutils import Quaternion,Vector,Matrix
import bpy,math
root=Path(__file__).resolve().parents[1];sc=bpy.context.scene
arm=next(o for o in sc.objects if o.type=='ARMATURE');bones=arm.pose.bones
arm.animation_data_clear()
for b in bones:b.matrix_basis=Matrix.Identity(4);b.rotation_mode='QUATERNION'
R=lambda a,d:Quaternion(a,radians(d))
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def ramp(t,a,b):return smooth((t-a)/(b-a))
def env(t,a,b,tau=.55):return ramp(t,a-tau,a)* (1.-ramp(t,b,b+tau))
def spline(t,keys):
 for (a,x),(b,y) in zip(keys,keys[1:]):
  if t<b:return x+(y-x)*ramp(t,a,b)
 return keys[-1][1]
def bind(n):return bones[n].bone.matrix_local
def delta(b):
 l=b.bone.matrix_local;q=l@b.matrix_basis@l.inverted()
 return delta(b.parent)@q if b.parent else q
def local(n,q):
 b=bones[n];p=bind(n).to_quaternion();b.rotation_quaternion=p.inverted()@q@p;b.keyframe_insert(data_path='rotation_quaternion',frame=f)
def world(n,q,parent):
 b=bones[n];p=bind(n).to_quaternion();b.rotation_quaternion=p.inverted()@parent.inverted()@q@p;b.keyframe_insert(data_path='rotation_quaternion',frame=f)
def chain(prefix,parts,tip,pole,q):
 top,mid,hand=[bones[prefix+k] for k in parts]
 par=delta(top.parent);a=par@top.bone.head_local
 l=(mid.bone.head_local-top.bone.head_local).length;m=(hand.bone.head_local-mid.bone.head_local).length
 axis=(tip-a).normalized();d=max(abs(l-m)+.001,min((tip-a).length,l+m-.0008));along=(l*l-m*m+d*d)/(2*d)
 joint=a+axis*along+(pole-axis*pole.dot(axis)).normalized()*sqrt(max(0,l*l-along*along))
 q0=(mid.bone.head_local-top.bone.head_local).normalized().rotation_difference((joint-a).normalized())
 q1=(hand.bone.head_local-mid.bone.head_local).normalized().rotation_difference((tip-joint).normalized())
 if parts[-1]=='Hand':
  # Keep the metacarpals in line with the forearm. Roll originates in the forearm.
  distal=(tip-joint).normalized()
  palm=(bones[prefix+'Middle1'].bone.head_local-hand.bone.head_local).normalized()
  radial=bones[prefix+'Index1'].bone.head_local-bones[prefix+'Little1'].bone.head_local
  radial=(radial-palm*radial.dot(palm)).normalized()
  desired=(q-distal*q.dot(distal)).normalized()
  neutral=palm.rotation_difference(distal)
  transported=neutral@radial
  roll=math.atan2(distal.dot(transported.cross(desired)),transported.dot(desired))
  hand_rot=Quaternion(distal,roll)@neutral
  fore_rad=q1@radial;fore_rad=(fore_rad-distal*fore_rad.dot(distal)).normalized()
  twist=math.atan2(distal.dot(fore_rad.cross(desired)),fore_rad.dot(desired))
  q1=Quaternion(distal,twist*.90)@q1
  q=hand_rot
 world(top.name,q0,par.to_quaternion());world(mid.name,q1,q0);world(hand.name,q,q1)
sc.frame_start=1;sc.frame_end=1+24*68;sc.render.fps=24
for f in range(1,sc.frame_end+1,3):
 t=(f-1)/24;w=t-6.5
 breath=sin(t*1.36)+.28*sin(2.31*t+.6);laugh=env(w,12.08,14.35,.36);lift=ramp(t,3.2,6.20)*(1-ramp(w,54.95,57.3))
 beat=sum(amp*math.exp(-((w-t0)/width)**2) for t0,amp,width in [(1.2,.8,.5),(3.6,1,.4),(7.4,.8,.55),(10.5,1,.55),(16.9,.8,.46),(21.6,.6,.42),(25.3,.8,.53),(29.4,1,.55),(30.6,.7,.4),(33.4,.55,.65),(37.2,1,.8),(40,.7,.5),(46.6,.5,.6),(48.6,1,.65),(51.8,.68,.7),(54.3,1.3,.42)])
 turn=spline(w,[(-7,18),(-2,4),(1,-9),(5,8),(9,-6),(13,4),(19,-12),(24,2),(28,10),(31,-3),(34,5),(38,-15),(42,-8),(47,8),(51,-2),(54,6),(57,-24),(62,-19)])
 weight=spline(w,[(-7,-.028),(-3,.018),(2,.032),(8,-.018),(15,-.035),(24,.029),(32,-.023),(39,.032),(49,-.022),(54,.021),(61,.012)])
 shift=Vector((weight+.004*sin(t*.75),.014*(1-ramp(t,1.8,4.1)),-.025-.012*abs(weight)/.035+.0016*breath))
 hip=bones['J_Bip_C_Hips'];hip.location=bind(hip.name).to_3x3().inverted()@shift;hip.keyframe_insert(data_path='location',frame=f)
 local(hip.name,R(Z,-2+weight*75)@R(Y,-weight*53))
 local('J_Bip_C_Spine',R(X,1.2+.65*breath+.85*beat)@R(Z,.13*turn)@R(Y,weight*55))
 local('J_Bip_C_Chest',R(X,-2+.8*breath+2.1*laugh*sin(w*15))@R(Z,.20*turn)@R(Y,1.1*sin(t*.48)))
 local('J_Bip_C_Neck',R(Z,.27*turn)@R(X,1.5+1.6*beat))
 local('J_Bip_C_Head',R(Z,.51*turn+1.2*sin(t*1.08))@R(X,-2.8+3.7*beat+3.1*laugh*sin(w*13)+.4*breath)@R(Y,-2.5+2.4*sin(.46*t)))
 for s,sign in [('L',1),('R',-1)]:
  pref='J_Bip_'+s+'_'
  local('J_Adj_'+s+'_FaceEye',R(Z,.24*turn+.9*sin(t*2.0))@R(X,-.6+beat))
  local(pref+'Shoulder',R(Y,sign*(1.2-2.4*beat-1.9*laugh*sin(w*14)))@R(Z,-sign*(1+1.6*lift)))
  foot=bones[pref+'Foot'].bone.head_local.copy();foot.x+=sign*.074;foot.y+=-.074 if sign==1 else .044
  step=ramp(t,.55 if sign==1 else 1.40,1.33 if sign==1 else 2.24);foot.y+=.105*(1-step);foot.z+=.031*sin(pi*step)
  chain(pref,('UpperLeg','LowerLeg','Foot'),foot,Vector((sign*.08,-1,.02)),R(Z,sign*7))
  if s=='R':
   high=delta(bones['J_Bip_C_Head'])@Vector((-.107,-.251,1.383))
   wrist=Vector((-.310,-.142,.997)).lerp(high,lift)
   wrist.x-=.086*sin(pi*lift);wrist.y-=.090*sin(pi*lift)
   rot=Vector((.20,.97,.18)).lerp(Vector((.16,.99,.09)),lift)
   pole=Vector((-.93,-.14,-.66))
  else:
   show=env(w,.1,4.6,.85)*.68+env(w,7.1,10.4,1.)*.51+env(w,16.2,20.6,.95)*.72+env(w,26.4,30.4,.95)*.73+env(w,34.1,37.7,.88)*.68+env(w,40.1,46.1,.9)*.58+env(w,51.1,54.7,1.02)*.94
   wrist=Vector((.347+.097*show+.016*sin(t*1.41)*show,-.138-.164*show-.029*beat,1.01+.262*show+.053*beat+.017*breath*show))+shift
   rot=Vector((-.36-.32*show,-.88+.42*show,.21+.48*show))
   pole=Vector((.96,-.11,-.54))
  chain(pref,('UpperArm','LowerArm','Hand'),wrist,pole,rot)
  for i,fi in enumerate(['Index','Middle','Ring','Little']):
   for j in (1,2,3):
    flex=((56,68,43)[j-1]+i*2.0 if s=='R' else (16,19,11)[j-1]+(1-show)*8+i*(2+j)-show*7+2*sin(t+i*.6))
    local(pref+fi+str(j),R(Z,sign*((2-i)*1.7 if j==1 else 0))@R(Y,sign*flex))
  for j in (1,2,3):local(pref+'Thumb'+str(j),R(Z,sign*(21 if j==1 else 7))@R(Y,sign*(20 if s=='R' else 10)))
sc.frame_set(1);bpy.ops.object.select_all(action='DESELECT');arm.hide_set(False);arm.select_set(True);bpy.context.view_layer.objects.active=arm
bpy.ops.export_scene.fbx(filepath=str(root/'Exports/A_Chuck_OnMic.fbx'),use_selection=True,object_types={'ARMATURE'},bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_simplify_factor=.15,add_leaf_bones=False,axis_forward='-Y',axis_up='Z')
