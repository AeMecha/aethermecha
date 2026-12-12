"""A short studio screen test, using Jay's existing recorded Scene 01 and the project's mouth cues."""
from pathlib import Path
import bpy, addon_utils, sys, os, json, math
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'Scripts'))
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable('bl_ext.user_default.vrm', default_set=True)
assert bpy.ops.import_scene.vrm(filepath=str(root / 'Exports/Jay_Reference.vrm')) == {'FINISHED'}
from studio import arm, sc, rotate, cam, aim
from math import sin, exp, pi

src = Path(os.getenv('JAY_AUDIO_DIR', str(root / 'Base/Scene01'))) / 'Scene01.mouth.json'
data = json.loads(src.read_text())
cues = data['mouthCues']
face = next(o for o in sc.objects if o.type == 'MESH' and o.data.shape_keys)
keys = face.data.shape_keys.key_blocks


def key(suffix):
    return next(k for k in keys if k.name.endswith(suffix))


visemes = [key('Fcl_MTH_' + s) for s in 'AIUEO']
blink = key('Fcl_EYE_Close')
shapes = {
    'A': [0, 0, 0, 0, 0],
    'B': [.06, .24, 0, 0, 0],
    'C': [.22, .04, 0, .42, 0],
    'D': [.62, 0, 0, .06, 0],
    'E': [.13, 0, 0, 0, .58],
    'F': [0, 0, .55, 0, .12],
    'G': [0, .21, .04, .09, 0],
    'H': [.16, .13, 0, .19, 0],
    'X': [0] * 5
}
import numpy as np

knots = {0.: [0] * 5}
for c in cues:
    a, b = c['start'], c['end']
    transition = min(.045, (b - a) * .38)
    if a > 0 and a > last + .06: knots[last + .045] = [0] * 5
    knots[a + transition] = knots[b - transition] = shapes[c['value']]
    last = b
knots[cues[-1]['end']] = [0] * 5
times = sorted(knots)
values = np.array([knots[t] for t in times])
sc.render.fps = 24
sc.frame_start = 1
sc.frame_end = math.ceil(24 * data['metadata']['duration'])
for i in range(sc.frame_start, sc.frame_end + 1):
    t = (i - 1) / 24
    for idx, k in enumerate(visemes):
        k.value = np.interp(t, times, values[:, idx])
        k.keyframe_insert(data_path='value', frame=i)
    blink.value = max(
        exp(-((t - b) / w)**2)
        for b, w in [(1.26, .065), (3.81, .069), (7.33, .079), (9.71, .064), (12.63, .067)])
    blink.keyframe_insert(data_path='value', frame=i)
    for bone, ax, deg in [
        ('J_Bip_C_UpperChest', (0, 1, 0), .75 * sin(t * 1.43)),
        ('J_Bip_C_Neck', (1, 0, 0), 1.8 * sin(t * 1.12 - .5) + 1.0 * sin(t * 2.7)),
        ('J_Bip_C_Head', (0, 0, 1), -5.3 + 5.7 * sin(t * .52) + 1.25 * sin(t * 1.67)),
        ('J_Adj_L_FaceEye', (0, 0, 1), 2.6 * sin(t * .71) + .85 * sin(t * 2.61)),
        ('J_Adj_R_FaceEye', (0, 0, 1), 2.6 * sin(t * .71) + .85 * sin(t * 2.61))
    ]:
        rotate(bone, ax, deg)
        arm.pose.bones[bone].keyframe_insert(data_path='rotation_quaternion', frame=i)
sc.frame_set(1)
if os.getenv('JAY_EXPORT_DIALOGUE'):
    # Export the evaluated arm rig in the same FBX basis used for the native character.
    # Save the exact 24 fps facial curves alongside it for the native morph names.
    curves = {k.name: [] for k in visemes + [blink]}
    for i in range(sc.frame_start, sc.frame_end + 1):
        sc.frame_set(i)
        for k in visemes + [blink]:
            curves[k.name].append(round(k.value, 6))
    (root / 'Exports/Scene01_faces.json').write_text(
        json.dumps(dict(fps=24, curves=curves), separators=(',', ':')))
    sc.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.fbx(filepath=str(root / 'Exports/A_Jay_Reference_Scene01.fbx'),
                             use_selection=True,
                             object_types={'ARMATURE'},
                             add_leaf_bones=False,
                             axis_forward='-Y',
                             axis_up='Z',
                             bake_anim=True,
                             bake_anim_use_all_actions=False,
                             bake_anim_use_nla_strips=False,
                             bake_anim_simplify_factor=0.)
    print('DIALOGUE_ACTION_BAKED')
    sys.exit(0)
# Check the exported surfaces at each speaking pose before rendering the screen test.
from scarf_fit import ScarfFit

body = next(o for o in sc.objects if o.type == 'MESH' and not o.data.shape_keys)
fit = ScarfFit(face, body)
minimum = (float('inf'), 0)
for frame in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(frame)
    try:
        gap = fit.clearance()
    except ValueError as error:
        raise ValueError(f'Scarf contact on dialogue frame {frame}') from error
    minimum = min(minimum, (gap, frame))
assert minimum[0] > .8, minimum
(root / 'Renders/Dialogue_scarf_fit.json').write_text(
    json.dumps(dict(poses=sc.frame_end - sc.frame_start + 1,
                    triangle_intersections=0,
                    min_sampled_mm=minimum[0],
                    closest_frame=minimum[1]),
               indent=2))
sc.frame_set(sc.frame_start)
# Charcoal studio, warm key, desaturated blue edge. World strength still lights the shadow cheek.
nodes = sc.world.node_tree.nodes
world_output = next(n for n in nodes if n.type == 'OUTPUT_WORLD')
back = nodes.new('ShaderNodeBackground')
back.inputs[0].default_value = (.021, .028, .036, 1)
back.inputs[1].default_value = .8
mix = nodes.new('ShaderNodeMixShader')
rays = nodes.new('ShaderNodeLightPath')
link = sc.world.node_tree.links.new
link(rays.outputs['Is Camera Ray'], mix.inputs[0])
link(nodes['Background'].outputs[0], mix.inputs[1])
link(back.outputs[0], mix.inputs[2])
link(mix.outputs[0], world_output.inputs[0])
for light in bpy.data.lights:
    if light.name == 'Fill':
        light.energy = 35
        light.color = (.70, .82, 1.)
    if light.name == 'Softbox':
        light.energy = 121
        light.color = (1, .85, .74)
    if light.name == 'Hair separation':
        light.energy = 93
        light.color = (.76, .85, 1.)
cam.data.type = 'PERSP'
cam.data.lens = 66
for i, p in [(1, (.19, -1.03, 1.62)), (sc.frame_end, (.13, -.92, 1.61))]:
    cam.location = p
    aim(cam, (0, -.025, 1.555))
    cam.keyframe_insert(data_path='location', frame=i)
    cam.keyframe_insert(data_path='rotation_euler', frame=i)
sc.render.use_persistent_data = True
sc.cycles.samples = 12
sc.render.resolution_x = 960
sc.render.resolution_y = 720
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'JPEG'
sc.render.image_settings.quality = 96
work = Path(os.getenv('JAY_WORK', '/tmp/jay-reference')) / 'screen-test'
work.mkdir(parents=True, exist_ok=True)
sc.render.filepath = str(work / 'frame_')
bpy.ops.render.render(animation=True)
