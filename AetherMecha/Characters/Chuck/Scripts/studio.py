"""Neutral studio views and close-ups, kept outside the editable character scene."""
import bpy, os, math
from mathutils import Vector, Quaternion
from pathlib import Path

root = Path(__file__).resolve().parents[1]
out = root / 'Renders'
out.mkdir(exist_ok=True)
work = Path(os.environ.get('JAY_WORK', '/tmp/jay-reference'))
early = bool(os.getenv('JAY_LIKENESS'))
sc = bpy.context.scene
arm = next(o for o in sc.objects if o.type == 'ARMATURE')


def rotate(n, ax, angle):
    b = arm.pose.bones[n]
    R = (arm.matrix_world @ b.bone.matrix_local).to_quaternion()
    b.rotation_mode = 'QUATERNION'
    b.rotation_quaternion = R.inverted() @ Quaternion(Vector(ax), math.radians(angle)) @ R


def upright():
    for side, sign in [('L', 1), ('R', -1)]:
        rotate('J_Bip_' + side + '_UpperArm', (0, 1, 0), sign * 70)
        rotate('J_Bip_' + side + '_LowerArm', (0, 0, 1), -sign * 8)
        rotate('J_Bip_' + side + '_UpperLeg', (0, 1, 0), -sign * 5.1)
        rotate('J_Bip_' + side + '_Foot', (0, 1, 0), sign * 5.1)
        for digit in ['Index', 'Middle', 'Ring', 'Little']:
            for joint, angle in [(1, 6), (2, 9), (3, 5)]:
                rotate('J_Bip_' + side + '_' + digit + str(joint), (0, 1, 0), sign * angle)
    bpy.context.view_layer.update()


upright()


def aim(o, target):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat('-Z', 'Y').to_euler()


def light(n, p, power, size, color):
    l = bpy.data.lights.new(n, 'AREA')
    l.energy = power
    l.shape = 'DISK'
    l.size = size
    l.color = color
    o = bpy.data.objects.new(n, l)
    sc.collection.objects.link(o)
    o.location = p
    aim(o, (0, 0, .94))


light('Softbox', (-1.65, -2.4, 2.58), 167, 1.6, (1, .89, .84))
light('Fill', (1.9, -1.25, 1.8), 69, 1.65, (.91, .95, 1))
light('Hair separation', (.5, 1.65, 2.35), 200, 1.65, (1, .82, .79))
world = bpy.data.worlds.new('Neutral charcoal studio')
world.use_nodes = True
sc.world = world
world.node_tree.nodes['Background'].inputs[0].default_value = (.20, .22, .235, 1)
world.node_tree.nodes['Background'].inputs[1].default_value = .54
cam = bpy.data.objects.new('Product camera', bpy.data.cameras.new('Product camera'))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.type = 'ORTHO'
sc.render.engine = 'CYCLES'
sc.cycles.samples = 12
try:
    devices = bpy.context.preferences.addons['cycles'].preferences
    devices.compute_device_type = 'OPTIX'
    devices.refresh_devices()
    gpu = [d for d in devices.devices if d.type == 'OPTIX']
    if gpu:
        for d in devices.devices:
            d.use = d.type == 'OPTIX'
        sc.cycles.device = 'GPU'
except (TypeError, RuntimeError):
    pass
sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'


def shot(n, focus, view, scale, size):
    cam.data.ortho_scale = scale
    cam.location = Vector(focus) + Vector(view).normalized() * 2.5
    aim(cam, focus)
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.resolution_percentage = 100
    sc.render.filepath = str((work if early else out) / (n + '.png'))
    bpy.ops.render.render(write_still=True)

for label,angle in [('Front',0),('Profile',90),('Back',180),('ThreeQuarter',-32)]:
    t=math.radians(angle);shot(label,(0,0,.89),(math.sin(t),-math.cos(t),.04),1.96,(530,840))
shot('Face',(0,-.01,1.592),(-.46,-1,.08),.42,(700,660))
