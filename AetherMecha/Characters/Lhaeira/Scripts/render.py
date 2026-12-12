from pathlib import Path

exec(Path(__file__).with_name("studio.py").read_text())
if early:
    for n, v in [('Likeness_front', (0, -1, .025)), ('Likeness_profile', (1, -.07, .02))]:
        shot(n, (0, 0, 1.487), v, .42, (520, 520))
else:
    for n, v in [('Front', (0, -1, .008)), ('Profile', (1, -.025, .008)), ('Back', (0, 1, .008))]:
        shot(n, (0, .01, .835), v, 1.78, (850, 1100))
    face = bpy.data.objects['Face']
    k = next(k for k in face.data.shape_keys.key_blocks if k.name.endswith('Fcl_MTH_A'))
    k.value = .53
    shot('Face', (0, -.015, 1.481), (.29, -1, .065), .39, (900, 750))
    k.value = 0
    shot('Pendant', (0, -.104, 1.276), (.06, -1, .045), .172, (850, 780))
    arm.data.pose_position = 'REST'
    bpy.context.view_layer.update()
    shot('Hand', (.598, -.021, 1.294), (.18, -.29, 1), .244, (900, 680))
