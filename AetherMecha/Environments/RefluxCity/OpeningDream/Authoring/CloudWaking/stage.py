"""Stage Jay's waking-hand performance over the approved forest cut in Sequencer."""
import json
import math
from pathlib import Path
import unreal as u

project = '/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
old = project + '/ForestDrift'
folder = project + '/CloudWaking'
render_dir = Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/CloudWaking')
render_dir.mkdir(exist_ok=True)
bind = json.loads((Path(__file__).resolve().parents[2] / 'Source/Jay_bind.json').read_text())
assets = u.EditorAssetLibrary
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
worlds = u.get_editor_subsystem(u.UnrealEditorSubsystem)

def obtain(source, path):
    if assets.does_asset_exist(path):
        return u.load_asset(path)
    result = assets.duplicate_asset(source.get_path_name(), path)
    assert result, path
    return result

def save(obj):
    assert assets.save_loaded_asset(obj, False), obj.get_path_name()

def ease(value):
    x = min(1., max(0., value))
    return x*x*x*(10.+x*(6.*x-15.))

# Angles at the base, middle and last joint, and the delay of each digit.
gesture = {
    'Little': ((19., 34., 14.), .10),
    'Ring': ((21., 35., 16.), 0.),
    'Middle': ((16., 29., 12.), .17),
    'Index': ((11., 20., 8.), .33),
    'Thumb': ((4., 9., 6.), .38),
    'Hand': ((-4.3,), .01),
}

def draw(t, delay, joint):
    # A light first response to waking, then one stronger gathering of the
    # fingers. The distal joints trail on the curl and soften first on release.
    lead = delay + joint*.065
    first = ease((t-2.38-lead)/1.50)
    release = ease((t-4.24-delay*.55+joint*.060)/1.65)
    main = ease((t-7.35-lead)/1.53)
    settle = ease((t-9.50-delay*.65+joint*.07)/2.03)
    return .59*first - .44*release + .85*main - settle

def local_axis(quat, axis):
    v = u.Quat(-quat.x, -quat.y, -quat.z, quat.w) * u.Quat(*axis, 0.) * quat
    return v.x, v.y, v.z

def rotation(axis, degrees):
    k = math.radians(degrees)/2.
    s = math.sin(k)
    return u.Quat(*(s*v for v in axis), math.cos(k))

assert level.load_level(old + '/L_OpeningDream_ForestDrift')
prior = u.load_asset(old + '/LS_OpeningDream_ForestDrift')
world = worlds.get_editor_world()
names = {}
for binding in prior.get_bindings():
    if not binding.get_parent().is_valid():
        obs = prior.locate_bound_objects(binding, world)
        if len(obs) == 1 and isinstance(obs[0], u.Actor):
            names[binding.get_id().export_text()] = obs[0].get_name()
assets.make_directory(folder)
map_name = folder+'/L_OpeningDream_CloudWaking'
if not assets.does_asset_exist(map_name):
    assert u.EditorLoadingAndSavingUtils.save_map(world, map_name)
assert level.load_level(map_name)
world = worlds.get_editor_world()
actors = u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
by_id = {a.get_name():a for a in actors}
by_label = {a.get_actor_label():a for a in actors}
seq = obtain(prior, folder+'/LS_OpeningDream_CloudWaking')
cuts = next(t for t in seq.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack)).get_sections()
for binding in list(seq.get_bindings()):
    if binding.get_parent().is_valid() or seq.locate_bound_objects(binding, world):
        continue
    fresh = seq.add_possessable(by_id[names[binding.get_id().export_text()]])
    matching = [s for s in cuts if s.get_camera_binding_id().export_text()==seq.get_binding_id(binding).export_text()]
    binding.move_binding_contents(fresh)
    for cut in matching:
        cut.set_camera_binding_id(seq.get_binding_id(fresh))
    binding.remove()

# Give the fingertips room at the lower frame edge as the first flex develops.
camera_label = '01 | Borrowed light'
def pitch_channel(binding):
    tr = next(t for t in binding.get_tracks() if isinstance(t,u.MovieScene3DTransformTrack))
    return tr.get_sections()[0].get_all_channels()[4]

old_cam = next(b for b in prior.get_bindings() if str(b.get_display_name())==camera_label)
new_cam = next(b for b in seq.get_bindings() if by_label[camera_label] in seq.locate_bound_objects(b,world))
original_pitch = {k.get_time().frame_number.value:k.get_value() for k in pitch_channel(old_cam).get_keys()}
for key in pitch_channel(new_cam).get_keys():
    f = key.get_time().frame_number.value
    t = f/24.
    tilt = 1.75*ease((t-.65)/2.75)*(1.-.24*ease((t-4.85)/2.55))
    key.set_value(original_pitch[f]-tilt)

jay = by_label['Jay | before Reflux']
b = next(b for b in seq.get_bindings() if jay in seq.locate_bound_objects(b,world))
section = next(t for t in b.get_tracks() if isinstance(t,u.MovieSceneSkeletalAnimationTrack)).get_sections()[0]
source = u.load_asset(project+'/Performance/A_Jay_Above_Reflux_FirstLight')
clip = obtain(source,folder+'/A_Jay_WakingHand')
assert section.params.animation in (source,clip) and section.get_start_frame()==0
assert len(cuts)==19 and seq.get_playback_end()==1944
opt = u.AnimPoseEvaluationOptions()
opt.should_retarget = False
opt.evaluate_curves = False
ev = u.AnimPoseExtensions
data = {}
for digit,(bends,lag) in gesture.items():
    for j,angle in enumerate(bends):
        name = 'J_Bip_L_'+digit+('' if digit=='Hand' else str(j+1))
        rest = u.Quat(*bind[name][2][3:7])
        if digit == 'Thumb':
            # The thumb crosses the palm diagonally; the other fingers hinge
            # about their own slightly splayed knuckles.
            direction = (.49,.872,0.)
        elif digit == 'Hand':
            direction = (0.,1.,0.)
        else:
            child = name[:-1]+str(j+2) if j<2 else name+'_end'
            a,e = bind[name][2],bind[child][2]
            dx,dy = e[0]-a[0],e[1]-a[1]
            size = math.hypot(dx,dy)
            direction = (-dy/size,dx/size,0.)
        data[name] = (digit,j,angle,lag,local_axis(rest,direction),local_axis(rest,(0.,0.,-1.)),[],[],[])

count = round(source.get_play_length()*24)+1
for i in range(count):
    pose = ev.get_anim_pose_at_time(source,i/24.,opt)
    for name,(digit,j,angle,lag,axis,opposition,positions,rotations,scales) in data.items():
        old_t = ev.get_bone_pose(pose,name,u.AnimPoseSpaces.LOCAL)
        amount = draw(i/24.,lag,j) if i<294 else 0.
        q = old_t.rotation
        if amount > .0000001:
            r = rotation(axis,angle*amount)
            if digit=='Thumb':
                r = r*rotation(opposition,(7.5,3.,1.)[j]*amount)
            q = q*r
        positions.append(old_t.translation)
        rotations.append(q)
        scales.append(old_t.scale3d)

ctrl = clip.controller
ctrl.open_bracket('Jay gradually draws in the fingers of his left hand', False)
try:
    for name,track in data.items():
        assert ctrl.set_bone_track_keys(name,*track[-3:],False), name
finally:
    ctrl.close_bracket(False)
save(clip)
p = section.params
p.animation = clip
section.params = p
jay.skeletal_mesh_component.set_animation(clip)
by_label['Opening Dream | master sequence'].set_sequence(seq)
assert all(seq.locate_bound_objects(b,world) for b in seq.get_bindings())
save(seq)
assert level.save_current_level()
cfg = obtain(u.load_asset(project+'/CloudUpdraft/MRQ_Open'),folder+'/MRQ_OpeningHand')
settings = cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
settings.custom_start_frame=0
settings.custom_end_frame=294
settings.output_directory=u.DirectoryPath(str(render_dir/'Opening'))
save(cfg)
print('WAKING HAND READY', clip.get_path_name(), len(data), count)
