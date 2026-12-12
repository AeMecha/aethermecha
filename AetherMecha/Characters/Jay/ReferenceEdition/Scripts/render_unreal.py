"""Capture the saved skeletal mesh in a temporary lit Unreal studio."""
from pathlib import Path
import unreal as u

out = Path(__file__).resolve().parents[1] / 'Renders'
V = u.Vector
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
actors = u.get_editor_subsystem(u.EditorActorSubsystem)


def cmd(t):
    u.SystemLibrary.execute_console_command(world, t)


for t in ('r.EyeAdaptationQuality 0', 'r.ShadowQuality 0', 'r.AntiAliasingMethod 1',
          'r.SSR.Quality 0', 'r.DynamicGlobalIlluminationMethod 0', 'r.ReflectionMethod 0',
          'r.TextureStreaming 0'):
    cmd(t)
origin = V(85000, 85000, 0)


def spawn(cls, loc, rot=None):
    return actors.spawn_actor_from_class(cls, loc, rot or u.Rotator(), transient=True)


mesh = u.load_asset('/Game/AetherMecha/Characters/Jay/ReferenceEdition/SK_Jay_Reference')
actor = spawn(u.SkeletalMeshActor, origin)
comp = actor.skeletal_mesh_component
comp.set_skeletal_mesh_asset(mesh)
performance = u.load_asset(
    '/Game/AetherMecha/Characters/Jay/ReferenceEdition/A_Jay_Reference_Scene01')
if performance:
    comp.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE)
    comp.set_animation(performance)
    comp.set_position(2.35, False)
head = comp.get_socket_location('J_Bip_C_Head')
left = comp.get_socket_location('J_Adj_L_FaceEye')
right = comp.get_socket_location('J_Adj_R_FaceEye')
delta = (left + right) * .5 - head
delta.z = 0
fwd = delta.normal()
side = (left - right).normal()
print('JayRef_VIEW', origin, head, left, fwd)
focus = head + V(0, 0, 4)
toward = fwd * 120 + side * 40 + V(0, 0, 4)
cam = spawn(u.SceneCapture2D, focus + toward,
            u.MathLibrary.find_look_at_rotation(focus + toward, focus))
for delta_, power, col in [
    (fwd * 190 - side * 100 + V(0, 0, 155), 5., u.LinearColor(1, .94, .90, 1)),
    (fwd * 90 + side * 130 + V(0, 0, 60), 3.8, u.LinearColor(.87, .94, 1, 1)),
    (-fwd * 90 + side * 80 + V(0, 0, 130), 3.2, u.LinearColor(1, .93, .84, 1))
]:
    lamp = spawn(u.DirectionalLight, focus + delta_,
                 u.MathLibrary.find_look_at_rotation(focus + delta_, focus))
    light = lamp.light_component
    light.set_mobility(u.ComponentMobility.MOVABLE)
    light.set_cast_shadows(False)
    light.set_intensity(power)
    light.set_light_color(col)
# A broad, low frontal fill keeps eyes and cheekbones readable under the fringe.
fill = spawn(u.PointLight, focus + fwd * 100 + side * 11 + V(0, 0, 10)).light_component
fill.set_mobility(u.ComponentMobility.MOVABLE)
fill.set_intensity(150.)
fill.set_attenuation_radius(430.)
fill.set_source_radius(24.)
fill.set_cast_shadows(False)
fill.set_light_color(u.LinearColor(.91, .96, 1, 1))
bounce = spawn(u.PointLight, focus + fwd * 70 - side * 70 + V(0, 0, 24)).light_component
bounce.set_mobility(u.ComponentMobility.MOVABLE)
bounce.set_intensity(95.)
bounce.set_attenuation_radius(380.)
bounce.set_source_radius(25.)
bounce.set_cast_shadows(False)
bounce.set_light_color(u.LinearColor(.93, .96, 1., 1.))
c = cam.capture_component2d
rt = u.RenderingLibrary.create_render_target2d(world, 880, 960,
                                               u.TextureRenderTargetFormat.RTF_RGBA8_SRGB,
                                               u.LinearColor(.04, .032, .04, 1))
c.set_editor_property('texture_target', rt)
c.set_editor_property('capture_source', u.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
c.set_editor_property('fov_angle', 20.)
c.set_editor_property('capture_every_frame', False)
c.set_editor_property('capture_on_movement', False)
c.set_editor_property('primitive_render_mode',
                      u.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST)
c.set_editor_property('show_only_actors', [actor])
pp = c.get_editor_property('post_process_settings')
for name, value in [('auto_exposure_min_brightness', 0.), ('auto_exposure_max_brightness', 0.),
                    ('auto_exposure_bias', 0.), ('vignette_intensity', 0.)]:
    pp.set_editor_property('override_' + name, True)
    pp.set_editor_property(name, value)
studio_cube=u.load_asset('/Engine/MapTemplates/Sky/DaylightAmbientCubemap')
assert studio_cube
pp.set_editor_property('ambient_cubemap',studio_cube)
pp.set_editor_property('override_ambient_cubemap_intensity',True)
pp.set_editor_property('ambient_cubemap_intensity',1.25)
pp.set_editor_property('override_ambient_cubemap_tint',True)
pp.set_editor_property('ambient_cubemap_tint',u.LinearColor(.92,.95,1.,1.))
c.set_editor_property('post_process_settings', pp)
u.AssetRegistryHelpers.get_asset_registry().wait_for_completion()
u.AutomationUtilsBlueprintLibrary.finish_all_asset_compilation()
c.capture_scene()
u.AutomationUtilsBlueprintLibrary.finish_all_asset_compilation()
c.capture_scene()
u.RenderingLibrary.export_render_target(world, rt, str(out), 'Unreal_Portrait.png')
print('JayRef_RENDER', out)
