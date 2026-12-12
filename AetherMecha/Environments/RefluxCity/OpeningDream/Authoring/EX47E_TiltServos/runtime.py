"""Exercise the thermal system, shutters, lighting and replaceable hands in a PIE game world."""
import unreal as u,time,traceback
L=u.get_editor_subsystem(u.LevelEditorSubsystem);engine=u.get_editor_subsystem(u.UnrealEditorSubsystem)
F='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/EX47E_TiltServos'
assert L.load_level(F+'/L_OpeningDream_EX47E_TiltServos')
def cut_signature(seq):
 return [(s.get_start_frame(),s.get_end_frame()) for t in seq.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack) for s in t.get_sections()]
def sound_signature(seq):
 return sorted((str(s.sound.get_path_name()),s.get_start_frame(),s.get_end_frame()) for t in seq.get_tracks() if isinstance(t,u.MovieSceneAudioTrack) for s in t.get_sections() if s.sound)
seq=u.load_asset(F+'/LS_OpeningDream_EX47E_TiltServos')
prior=u.load_asset('/Game/AetherMecha/Environments/RefluxCity/OpeningDream/EX47E_ShoulderMounts/LS_OpeningDream_EX47E_ShoulderMounts')
assert sorted(cut_signature(seq))==sorted(cut_signature(prior))
assert sound_signature(seq)==sound_signature(prior)
sysactor=next(a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors() if isinstance(a,u.EX47ESystems))
assert len(sysactor.get_editor_property('circuit_modules'))==9
u.EditorPythonScripting.set_keep_python_script_alive(True)
state={'time':time.monotonic()}
def finish():
 u.unregister_slate_post_tick_callback(state['handle']);L.editor_request_end_play();u.EditorPythonScripting.set_keep_python_script_alive(False)
def check(dt):
 try:
  w=engine.get_game_world()
  if time.monotonic()-state['time']>40:raise RuntimeError('PIE start timeout')
  if not w:return
  items=u.GameplayStatics.get_all_actors_of_class(w,u.EX47ESystems)
  if not items or not items[0].coolant_mid:return
  # A newly duplicated PIE actor can already own its preview MID before BeginPlay draws its first live display.
  if 'first_world_tick' not in state:
   state['first_world_tick']=time.monotonic()
  if time.monotonic()-state['first_world_tick']<1.:return
  a=items[0]
  for item in a.get_editor_property('circuit_modules'):
   c=item.static_mesh_component;slot=c.get_material_index('Coolant')
   assert slot>=0 and c.get_material(slot)==a.coolant_mid,(item.get_name(),slot)
  assert list(a.get_readout_text())==['ONLINE','94%','37%','NOMINAL','63%']
  a.set_cooling(u.LinearColor(.9,.2,.01,1),4.25,-.2,.81,False)
  assert abs(a.coolant_mid.get_scalar_parameter_value('FlowSpeed')+.2)<1e-4
  assert abs(a.coolant_mid.get_scalar_parameter_value('ThermalLoad')-.81)<1e-4
  accents=a.get_editor_property('circuit_accent_lights');assert len(accents)==4 and all(light.light_component.intensity>.70 for light in accents)
  roof=[lamp for lamp in a.get_components_by_class(u.SpotLightComponent) if lamp.get_name().endswith('RoofHeadlight')]
  assert len(roof)==2 and all(lamp.is_visible() and lamp.intensity==76. and abs(lamp.get_relative_transform().translation.z-148.2)<.05 for lamp in roof)
  a.set_readouts(False,.86,.71,False,.29)
  assert list(a.get_readout_text())==['OFFLINE','86%','71%','CHECK','29%']
  a.set_monitor_aim(-9.,6.)
  r=a.monitor_panel.root_component.get_relative_transform().rotation.rotator()
  assert abs(r.yaw+9.)<.01 and abs(r.roll-6.)<.01
  a.set_monitor_aim(0.,0.)
  c=a.monitor_panel.static_mesh_component;screen=c.get_material(c.get_material_index('Display'))
  tex=screen.get_texture_parameter_value('Readout')
  print('EX47 MONITOR',tex.get_class().get_name(),tex.get_name())
  if __import__('os').environ.get('EX47_TEST_DISPLAY'):
   assert isinstance(tex,u.CanvasRenderTarget2D),(tex,screen)
   assert tex.size_x==1024 and tex.size_y==640
  rots=[]
  for f in [0,.25,.5,.75,1.]:
   a.set_canopy_open(f)
   base=a.chassis.get_actor_transform()
   for j,(cyl,rod) in enumerate(zip(a.get_editor_property('cylinders'),a.get_editor_property('piston_rods'))):
    low=cyl.get_actor_location();high=rod.get_actor_location();span=(high-low).length()
    axis=(high-low)/span;second=cyl.get_actor_rotation().quaternion().rotate_vector(u.Vector(0,0,-1))
    assert 76.<span<132 and (axis-second).length()<.0001,(f,span,axis,second)
   rots.append(round(float(span),3))
  assert rots==sorted(rots),rots
  second=a.get_editor_property('searchlights')[1].spot.get_actor_rotation();a.aim_searchlight(0,27,-17,410,26,True)
  assert max(abs(x-y) for x,y in zip(a.get_editor_property('searchlights')[1].spot.get_actor_rotation().to_tuple(),second.to_tuple()))<.001
  sh=a.get_editor_property('searchlights')[0].spot.light_component
  assert abs(sh.intensity-410)<.01 and abs(sh.outer_cone_angle-26)<.01
  a.aim_searchlight(0,0,0,0,17,False);assert not sh.is_visible()
  hands=u.GameplayStatics.get_all_actors_of_class(w,u.EX47EHand);assert len(hands)==2
  for hand in hands:
   parts=hand.get_components_by_class(u.StaticMeshComponent);assert len(parts)==15 and all(p.static_mesh for p in parts)
   hand.set_grip(0);v=parts[3].get_relative_transform().rotation;hand.set_grip(1)
   assert abs(v.angular_distance(parts[3].get_relative_transform().rotation))>.05
  print('EX47 SUCCESS runtime MIDs, monitor, 30 linked phalanges, independent beam and canopy strokes',rots,'cut count',len(cut_signature(seq)),'audio sections',len(sound_signature(seq)));finish()
 except Exception:u.log_error(traceback.format_exc());finish()
state['handle']=u.register_slate_post_tick_callback(check);L.editor_request_begin_play()
