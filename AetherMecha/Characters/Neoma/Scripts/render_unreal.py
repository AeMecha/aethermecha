"""Capture the saved skeletal mesh in a temporary lit Unreal studio."""
from pathlib import Path
import unreal as u

out = Path(__file__).resolve().parents[1] / 'Renders'
V = u.Vector
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
actors = u.get_editor_subsystem(u.EditorActorSubsystem)


def cmd(t):
    u.SystemLibrary.execute_console_command(world, t)


for t in ('r.EyeAdaptationQuality 0', 'r.AntiAliasingMethod 1', 'r.SSR.Quality 0',
          'r.DynamicGlobalIlluminationMethod 0', 'r.ReflectionMethod 0', 'r.TextureStreaming 0'):
    cmd(t)
origin = V(85000, 85000, 0)


def spawn(cls, loc, rot=None):
    return actors.spawn_actor_from_class(cls, loc, rot or u.Rotator(), transient=True)


mesh = u.load_asset('/Game/AetherMecha/Characters/Neoma/SK_Neoma')
actor = spawn(u.SkeletalMeshActor, origin)
comp = actor.skeletal_mesh_component
comp.set_skeletal_mesh_asset(mesh)
head = comp.get_socket_location('J_Bip_C_Head')
left = comp.get_socket_location('J_Adj_L_FaceEye')
right = comp.get_socket_location('J_Adj_R_FaceEye')
delta = (left + right) * .5 - head
delta.z = 0
fwd = delta.normal()
side = (left - right).normal()
print('NM_VIEW', origin, head, left, fwd)
focus = head + V(0, 0, 5.5)
toward = fwd * 120 + side * 40 + V(0, 0, 4)
cam = spawn(u.SceneCapture2D, focus + toward, u.MathLibrary.find_look_at_rotation(focus + toward, focus))
# A neutral wall gives an outline to dark or shadowed surfaces in the capture.
wall_pos=focus-fwd*85
wall=spawn(u.StaticMeshActor,wall_pos,u.MathLibrary.find_look_at_rotation(wall_pos,focus))
wc=wall.static_mesh_component
wc.set_mobility(u.ComponentMobility.MOVABLE)
wc.set_static_mesh(u.load_asset('/Engine/BasicShapes/Cube'))
wall_material=wc.create_dynamic_material_instance(0,u.load_asset('/Engine/BasicShapes/BasicShapeMaterial'))
wall_material.set_vector_parameter_value('Color',u.LinearColor(.23,.21,.22,1))
wall.set_actor_scale3d(V(.025,4.,4.))
wc.set_editor_property('cast_shadow', False)
for offset,power,col in [
    (fwd*130-side*70+V(0,0,70),5000,u.LinearColor(1,.91,.85,1)),
    (fwd*110+side*90+V(0,0,8),3200,u.LinearColor(.87,.93,1,1)),
    (fwd*95+V(0,0,-28),1000,u.LinearColor(1,.96,.92,1)),
    (-fwd*17+side*87+V(0,0,75),3700,u.LinearColor(1,.94,.81,1))]:
    pos=focus+offset
    light=spawn(u.RectLight,pos,u.MathLibrary.find_look_at_rotation(pos,focus)).light_component
    light.set_mobility(u.ComponentMobility.MOVABLE)
    light.set_intensity(power*.00165)
    light.set_cast_shadows(False)
    light.set_light_color(col)
    light.set_editor_property('source_width',74.)
    light.set_editor_property('source_height',88.)
c = cam.capture_component2d
rt = u.RenderingLibrary.create_render_target2d(world, 880, 960, u.TextureRenderTargetFormat.RTF_RGBA8,
                                               u.LinearColor(.04, .032, .04, 1))
c.set_editor_property('texture_target', rt)
c.set_editor_property('capture_source', u.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
c.set_editor_property('fov_angle', 16.5)
c.set_editor_property('capture_every_frame', False)
c.set_editor_property('capture_on_movement', False)
c.set_editor_property('primitive_render_mode', u.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST)
c.set_editor_property('show_only_actors', [actor,wall])
pp = c.get_editor_property('post_process_settings')
for name, value in [('auto_exposure_min_brightness', 0.), ('auto_exposure_max_brightness', 0.),
                    ('auto_exposure_bias', 0.), ('vignette_intensity', 0.)]:
    pp.set_editor_property('override_' + name, True)
    pp.set_editor_property(name, value)
c.set_editor_property('post_process_settings', pp)
u.AssetRegistryHelpers.get_asset_registry().wait_for_completion()
u.AutomationUtilsBlueprintLibrary.finish_all_asset_compilation()
c.capture_scene()
u.AutomationUtilsBlueprintLibrary.finish_all_asset_compilation()
c.capture_scene()
u.RenderingLibrary.export_render_target(world, rt, str(out), 'Unreal_Portrait.png')
print('NM_RENDER', out)
