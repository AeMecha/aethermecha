"""The fallen keeper's reverse uses his actual mesh, animation clock, and visor."""
import json
from pathlib import Path
import unreal as u
from relief_vroid_cast import guard_mesh
def stage(g):
 spawn,mesh,skel,anim,sample,visible,load,light,intensity,seq,D=[g[k] for k in ('spawn','mesh','skel','anim','sample','visible','load','light','intensity','seq','D')]
 V=u.Vector;origin=V(14500,0,2);first,last=587,605
 portrait=skel('Breach | inside the rail',guard_mesh(1),origin.to_tuple())
 comp=portrait.skeletal_mesh_component;comp.set_bounds_scale(12.);comp.set_editor_property('visibility_based_anim_tick_option',u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
 perf=D+'/A_Rail_KeeperTerror';b=seq.add_possessable(portrait);anim(b,portrait,[(0,625,perf)]);comp.set_position(595/24,False)
 take=load(perf);bind=json.loads((Path(__file__).resolve().parents[1]/'Source/Relief/VR_ShiftWatch.json').read_text())['J_Bip_C_Head'][2][3:7]
 inverse=u.Quat(-bind[0],-bind[1],-bind[2],bind[3]);marks={}
 for f in range(first-1,last+2):
  pose=u.AnimPoseExtensions.get_anim_pose_at_time(take,f/24,u.AnimPoseEvaluationOptions())
  def xf(n):return u.AnimPoseExtensions.get_bone_pose(pose,n,u.AnimPoseSpaces.WORLD)
  q=xf('J_Bip_C_Head').rotation*inverse
  eyes=(xf('J_Adj_L_FaceEye').translation+xf('J_Adj_R_FaceEye').translation)*.5+origin
  face=q.rotate_vector(V(0,1,0));up=q.rotate_vector(V(0,0,1));right=q.rotate_vector(V(1,0,0))
  marks[f]=(eyes,face,up,right)
 eye,fw,up,right=marks[595]
 source=eye+fw*64+up*40-right*38
 lamp=light('Breach | grate across the pupils',source.to_tuple(),(.68,.77,.79),0,190,eye.to_tuple())
 lamp.light_component.set_editor_property('source_radius',3.2);intensity(lamp,[(0,0),(586,0),(587,48),(593,52),(600,42),(604,37),(605,0)])
 # A soft, low return from the floodwater reaches beneath the rim of the helmet.
 fill=light('Breach | water bounced into the visor',(eye+fw*53-up*21+right*7).to_tuple(),(.47,.64,.69),23,129)
 fill.light_component.set_editor_property('source_radius',22.);fill.light_component.set_cast_shadows(False)
 light('Breach | failing safety lamp',(eye+fw*28-up*17+right*39).to_tuple(),(.99,.24,.09),9,155)
 floor=mesh('Breach | wet paving under the helmet','/Engine/BasicShapes/Cube',(origin.x,origin.y,-3),'/Game/AetherMecha/Cinematics/RefluxCity/SpyderTunnel/Set/M_Sump_Paving');floor.set_actor_scale3d(V(7,8,.08))
 for j in range(2):
  ob=mesh('Breach | moving grate shadow '+str(j),'/Engine/BasicShapes/Cylinder')
  comp=ob.static_mesh_component;comp.set_editor_property('render_in_main_pass',False);comp.set_editor_property('render_in_depth_pass',False);comp.set_cast_shadow(True)
  def cross(t,j=j):
   k=max(0,min(1,(t*24-589-j)/14));p=eye+(source-eye)*.56+right*(-19+34*k+j*4);axis=up+right*(.34+j*.19);rot=u.MathLibrary.make_rot_from_z(axis)
   return (*p.to_tuple(),rot.roll,rot.pitch,rot.yaw,.033,.031,.22)
  g['sample'](ob,cross,1,586,605)
 def camera(t):
  n=max(first,min(last,round(t*24)));e,normal,above,side=marks[n]
  # Stay outside the raised forearm on the open side of the face. Damp the follow
  # so the head still has room to flinch independently during the close-up.
  anchor=eye*.36+e*.64;direction=fw*.42+normal*.58
  return (anchor+direction*82+side*17+above*5).to_tuple(),(anchor+direction*1.8-above*2.1).to_tuple()
 def up_vector(t):
  return marks[max(first,min(last,round(t*24)))][2]
 return camera,up_vector

