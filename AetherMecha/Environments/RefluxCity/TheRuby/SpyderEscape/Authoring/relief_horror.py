"""Blackout, eyeline and matching reverse. The keeper is the same filmed rig and performance used on the line."""
import math
import unreal as u
from relief_vroid_cast import bone_name,guard_mesh,watch_take
def stage_reverse(g):
 spawn,mesh,skel,anim,sample,light,intensity,attach,cache,load,seq,D,N=[g[k] for k in ('spawn','mesh','skel','anim','sample','light','intensity','attach','cache','load','seq','D','N')]
 V=u.Vector;P='/Game/AetherMecha/Cinematics/RefluxCity/SpyderTunnel/Set/'
 from relief_cues import ramp,REVERSE_REPORTS
 actor=skel('Reverse | keeper nine', guard_mesh(0),(5400,0,0));performance=D+'/A_Rail_LineInsert'
 anim(seq.add_possessable(actor),actor,[(0,N,performance)])
 c=actor.skeletal_mesh_component;an=load(performance)
 pose=u.AnimPoseExtensions.get_anim_pose_at_time(an,0.,u.AnimPoseEvaluationOptions())
 def bone(n):return u.AnimPoseExtensions.get_bone_pose(pose,bone_name(n),u.AnimPoseSpaces.WORLD)
 def fit(kind,n,offset,yaw=0):
  xf=bone(n);o=mesh('Reverse | '+kind,D+'/SM_Rail_'+kind)
  rule=u.AttachmentRule.KEEP_RELATIVE;o.attach_to_component(c,bone_name(n),rule,rule,rule,False)
  inv=u.Quat(-xf.rotation.x,-xf.rotation.y,-xf.rotation.z,xf.rotation.w);tr=u.Transform();tr.scale3d=V(*(1/k for k in xf.scale3d.to_tuple()));tr.translation=inv.rotate_vector(V(*offset))*tr.scale3d;tr.rotation=inv*yaw
  o.set_actor_relative_transform(tr,False,False);return o
 hand=bone('R-Hand').translation;left=bone('L-Hand').translation
 rp=bone('R-Finger21').translation;lp=bone('L-Finger21').translation;axis=(lp-rp)/(lp-rp).length();yaw=u.MathLibrary.make_rot_from_yz(axis+V(0,0,-.18),V(0,0,1)).quaternion()
 import json
 from pathlib import Path
 prop=json.loads((Path(__file__).resolve().parents[1]/'Source/Relief/LineProp.json').read_text())
 rifle=mesh('Reverse | Issued',D+'/SM_Rail_Issued')
 def move_prop(t):
  row=prop[min(720,max(0,round(t*24)))];r=u.Quat(*row[3:]).rotator()
  return (5400+row[0],row[1],row[2],r.roll,r.pitch,r.yaw)
 sample(rifle,move_prop,1,199,266)
 from relief_afterheat import atmosphere_clock
 atmosphere_clock(g,actor)
 for n,y,d in [('Side note',-155,250),('Black return',-260,450)]:
  o=mesh('Reverse | '+n,'/Engine/BasicShapes/Cube',(5400,y,159),D+'/M_Line_Gunmetal');o.set_actor_scale3d(V(4,.1,4))
 # The flash catches the same drain-gallery ironwork seen on the line.
 def scenery(label,shape,p,scale,rot,material):
  o=mesh('Reverse | '+label,'/Engine/BasicShapes/'+shape,p,material);o.set_actor_scale3d(V(*scale));o.set_actor_rotation(rot,False);return o
 for x,y in [(5296,8),(5365,-92)]:
  scenery('flanged wet pillar','Cube',(x,y,113),(.17,.32,2.26),u.Rotator(yaw=36),D+'/M_Rail_OxideBlack')
 for h in (53,88,172):
  scenery('behind the muzzle | steam line','Cylinder',(5325,-47,h),(.071,.071,2.22),u.MathLibrary.make_rot_from_z(V(1,-.78,0)),P+'M_Sump_Iron')
 scenery('service lamp housing','Cube',(5343,-59,163),(.13,.31,.24),u.Rotator(yaw=41),D+'/M_Rail_OxideBlack')
 scenery('lamp filament','Cube',(5348,-54,163),(.02,.06,.07),u.Rotator(yaw=41),D+'/M_Line_Warm')
 gallery=light('Blackout | discharges against the wet iron',(5329,1,130),(.74,.42,.22),0,240,(5321,-54,125))
 intensity(gallery,[(0,0),(206,8)]+[(f+d,p) for f in REVERSE_REPORTS for d,p in [(-1,8),(0,456),(1,111),(2,11)]]+[(235,0)])
 from relief_gas import stage as discharge
 discharge(g,rifle,REVERSE_REPORTS)
 shutter=[(0,0),(212,0),(213,540),(214,132),(215,0),(216,255),(217,12),(218,0),(227,0),(228,470),(229,160),(230,0),(719,0)]
 shutter=[(0,0),(205,0)]+[(f+a,v*k) for f,k in zip(REVERSE_REPORTS,(1.,.74,.87,.82,1.,.68)) for a,v in [(-1,0),(0,660),(1,115),(2,0)]]+[(235,0)]
 ob=light('Blackout | reflected report',(5414,69,144),(1,.46,.15),0,250);intensity(ob,shutter)
 for name,pos,col,power in [('red off the rail',(5360,49,180),(.98,.17,.078),51),('cold edge under the brow',(5421,31,169),(.30,.43,.55),20),('helmet rim',(5419,-18,181),(.25,.40,.53),31)]:
  o=light('Reverse | '+name,pos,col,0,160);intensity(o,[(0,0),(234,0),(235,power*.60),(245,power),(263,power),(266,0),(273,0),(275,power*.84),(285,power*.62),(298,0),(719,0)])
 ob=light('Blackout | sidelight across the metalwork',(5438,37,166),(.33,.53,.63),0,178)
 intensity(ob,[(0,0),(205,0),(206,74),(234,70),(235,0),(719,0)])
 accent=light('Reverse | reflected spill into cheek',(5358,79,166),(.37,.48,.56),0,193,(5394,2,152));intensity(accent,[(0,0),(205,0),(206,78),(234,75),(235,0)])
 skull=mesh('Reverse | Crimstalker cranium',P+'SM_Stalker_Skull');skull.static_mesh_component.set_default_custom_primitive_data_float(0,1)
 def lift(t):
  k=ramp(t,261/24,275/24);late=ramp(t,269/24,275/24);return (6300-1.4*k,-8+20*k+9*late,154+2*k+1.5*late,1.4*k,0,-7+9*k)
 sample(skull,lift,1);jaw=mesh('Reverse | the grinding jaw',P+'SM_Stalker_Jaw');attach(jaw,skull)
 sample(jaw,lambda t:(0,0,0,-2.8+14*ramp(t,11.03,11.88)+3*ramp(t,12.03,12.40),0,0),2)
 for piece in (skull,jaw):
  c=piece.static_mesh_component
  for slot in c.get_material_slot_names():
   name=str(slot).lower()
   if 'ash' in name:c.set_material(c.get_material_index(slot),load(D+'/M_Rail_WeatheredBone'))
   if name in ('tendon','tongue','throat','gum','gingiva'):c.set_material(c.get_material_index(slot),load(D+'/M_Rail_WetMaroon'))
 lattice=mesh('Reverse | skin staples and fractured ceramic',D+'/SM_Rail_CranialLattice');attach(lattice,skull)
 for part,par,mat in [('FallingSaliva',jaw,'JawAlloy'),('Fangs',skull,'Mercury'),('JawFilm',jaw,'JawAlloy'),('Gingiva',skull,'Gingiva')]:
  obj=spawn(u.GeometryCacheActor,'Reverse | '+part);co=obj.get_geometry_cache_component();gc=load(P+'GC_Crimstalker_'+part);co.set_geometry_cache(gc);co.set_material(0,load(D+'/M_Rail_WetMaroon') if part=='Gingiva' else load(P+'M_Stalker_'+mat));co.set_cast_shadow(False);attach(obj,par)
  b=seq.add_possessable(obj);s=b.add_track(u.MovieSceneGeometryCacheTrack).add_section();s.set_range(254,306);p=s.params;p.geometry_cache_asset=gc
  if part=='Fangs':p.start_frame_offset=u.FrameNumber(650*seq.get_tick_resolution().numerator//(24*seq.get_tick_resolution().denominator))
  if part=='FallingSaliva':
   obj.set_actor_relative_location(V(-4.4,15.7,-18.5),False,False);obj.set_actor_relative_scale3d(V(.76,.76,.76))
  s.params=p
 mp=seq.add_track(u.MovieSceneMaterialParameterCollectionTrack);mp.set_editor_property('mpc',load(P+'MPC_Crimstalker'));s=mp.add_section();s.set_range(264,300);s.add_scalar_parameter_key('HuntFrame',u.FrameNumber(264000),656.,u.MovieSceneKeyInterpolation.LINEAR)
 light('Reverse | blood-red pipe reflection',(6265,44,180),(1,.043,.022),4,160,(6300,8,159))
 flash=light('Reverse | the teeth in the first flash',(6323,40,155),(1,.52,.19),0,140);intensity(flash,[(0,0),(203,0),(204,95),(205,14),(207,0),(719,0)])
 flash=light('Reverse | last light across the cheek',(5370,60,146),(1,.35,.12),0,171);intensity(flash,[(0,0),(274,0),(276,62),(279,20),(284,0),(291,0),(293,74),(296,0),(719,0)])
 light('Reverse | wet jaw glint',(6320,42,140),(.46,.55,.59),2.3,124,(6300,10,145))
 light('Reverse | glancing silver',(6329,13,181),(.35,.46,.50),3.3,122,(6303,8,163))
 light('Reverse | narrow jaw return',(6282,43,142),(.65,.12,.075),.95,85,(6300,12,146))


 # Frame this actual performer's features and the prop socket, including his reaction turn.
 from relief_breach_stage import mark
 from relief_cues import soldier
 muzzle=V(5400,0,0)+rp-axis*1.4+V(0,0,6.1)+yaw.rotate_vector(V(0,74,0))
 def camera(lo,t,v):
  if lo==199:
   return (6326-3*v,74-4*v,150-2*v),(6300,8,148)
  if lo==206:
   return (5246+3*v,153-3*v,154+1.2*v),(5391,40-.8*v,138+.7*v)
  eye=V(*mark(0,'eye',t))-V(*soldier(0,t));unturn=u.Rotator(yaw=-174).quaternion()
  target=V(5400,0,0)+unturn.rotate_vector(eye)+V(-2,-1,-4.1)
  if lo==274:
   return (target+V(-39+6*v,50-4*v,1)).to_tuple(),(target+V(0,0,1.5)).to_tuple()
  return (target+V(37-12*v,96-9*v,4-1.9*v)).to_tuple(),target.to_tuple()
 return camera
