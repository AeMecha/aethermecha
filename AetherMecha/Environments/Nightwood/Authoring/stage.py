"""Build a standalone night forest and stage the full vocal performance in Sequencer."""
from pathlib import Path
import unreal as u, json, math, random, os
from math import sin, cos, pi

D = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(D / 'Authoring'))
from pond_layout import shore, bed as basin_height, rim as shore_point
B = '/Game/AetherMecha/Environments/Nightwood'
P = B + '/Performance'
mapname = B + '/L_Nightwood'
seqname = 'LS_TheDoorBeneathTheNight'
seqpath = P + '/' + seqname
E = u.EditorAssetLibrary
A = u.get_editor_subsystem(u.EditorActorSubsystem)
ed = u.get_editor_subsystem(u.LevelEditorSubsystem)
tools = u.AssetToolsHelpers.get_asset_tools()
V = u.Vector
rot = u.Rotator
R = random.Random(4489)


def load(p):
    a = u.load_asset(p)
    assert a, p
    return a


if E.does_asset_exist(mapname):
    assert ed.load_level(mapname)
    for a in A.get_all_level_actors():
        if 'NW_ForestSong' in [str(x) for x in a.tags]: A.destroy_actor(a)
else: assert ed.new_level(mapname, False)


def spawn(cls, label, p=(0, 0, 0), r=None, folder='Nightwood'):
    a = A.spawn_actor_from_class(cls, V(*p), r or rot())
    a.set_actor_label(label)
    a.tags = ['NW_ForestSong']
    a.set_folder_path(folder)
    return a


def point(x, y):
    wx, wy = x, y
    x = x / 100
    y = -y / 100
    d = math.hypot(x, y)
    old = 100 * min(1, max(0, (d - 2.2) / 5)) * (
        .26 * sin(.53 * x + .27 * y) + .21 * cos(.48 * y - .17 * x) + .09 * sin(x * 1.13 - .32 * y))

    return basin_height(wx,wy,old)


assets = {}


def obj(n, p, scale=1, yaw=0, folder='Forest', label=None):
    if n not in assets: assets[n] = load(B + '/Meshes/' + n) if not n.startswith('/') else load(n)
    a = spawn(u.StaticMeshActor, label or n, p, rot(yaw=yaw), folder)
    c = a.static_mesh_component
    c.set_static_mesh(assets[n])
    a.set_actor_scale3d(V(*(scale if isinstance(scale, tuple) else [scale] * 3)))
    return a


def emi(name, c):
    md = B + '/Materials'
    m = E.load_asset(md + '/' +
                     name) if E.does_asset_exist(md + '/' + name) else tools.create_asset(
                         name, md, u.Material, u.MaterialFactoryNew())
    lib = u.MaterialEditingLibrary
    lib.delete_all_material_expressions(m)
    m.set_editor_property('shading_model', u.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property('two_sided', True)
    a = lib.create_material_expression(m, u.MaterialExpressionConstant3Vector, -250, 0)
    a.set_editor_property('constant', u.LinearColor(*c, 1))
    lib.connect_material_property(a, '', u.MaterialProperty.MP_EMISSIVE_COLOR)
    lib.recompile_material(m)
    E.save_loaded_asset(m, False)
    return m


sky = emi('M_NightHorizon', (.020, .009, .069))
moon = emi('M_VeiledMoon', (1.6, 1.48, 3.2))
sphere = '/Engine/BasicShapes/Sphere'
spawn(u.PlayerStart, 'Audience entry', (4150, 4350, 180), folder='Performance')
soil = obj('SM_NW_PondFloor', (0, 0, -.5), folder='Forest/Ground', label='Loam and fallen leaves')
soil.static_mesh_component.set_material(0, load(B + '/Materials/MI_NW_DampLoam'))
for name, label in [('SM_NW_PondMirror','Stillwater | rippled surface'),
                    ('SM_NW_PondVines','Stillwater | emergent neon vines')]:
    detail = obj(name, (0,0,0), folder='Forest/Stillwater pond', label=label)
    detail.set_actor_enable_collision(False)
for j, (angle, distance, size) in enumerate([
        (-2.77,1.02,.20),(-2.68,1.03,.10),(-1.85,.99,.15),(-1.76,1.04,.27),
        (-1.63,1.06,.13),(-.54,1.02,.19),(-.46,1.02,.11),(.35,1.05,.23),
        (.41,1.02,.12),(.94,1.02,.13),(2.21,1.01,.18),(2.32,1.05,.09)]):
    x,y = shore_point(angle,distance)
    stone = obj('SM_MossStone'+str(j%3+1), (x,y,point(x,y)-3), (size,size*.87,size*.58),
                j*47., 'Forest/Stillwater pond', 'Wet bank stone '+str(j+1))

# Sedge-like fern clumps grow in pockets of wet soil along the back and side banks.
for j, angle in enumerate((-3.0,-2.88,-2.38,-2.31,-1.95,-1.87,-1.22,-1.15,-.92,-.83,-.74,
                            -.23,-.17,.31,.41,.47,.72,2.37,2.43,2.62)):
    x,y = shore_point(angle,1.02+.022*sin(j*2.4))
    obj('SM_Fern'+str(j%3+1),(x,y,point(x,y)-1.5),.45+.39*(.5+.5*sin(j*4.2)),
        j*71.,'Forest/Stillwater pond','Bank fern '+str(j+1))
a = obj(sphere, (0, 0, 0), 790, folder='Forest/Sky', label='Blue hour')
a.static_mesh_component.set_material(0, sky)
a.static_mesh_component.set_cast_shadow(False)
a.set_actor_enable_collision(False)
a = obj(sphere, (-1650, -11500, 2700), 8.9, folder='Forest/Sky', label='Moon over the canopy')
a.static_mesh_component.set_material(0, moon)
a.static_mesh_component.set_cast_shadow(False)
trees = []
# The near side leaves a camera lane, while several layers of trunks continue behind her.
for i, (x, y, s) in enumerate([(-380, -190, 1.19), (470, -285, 1.32), (-590, 300, .94),
                               (580, 270, 1.09), (-360, -780, .95), (155, -880, 1.08),
                               (810, -850, .83)]):
    trees.append((x, y))
    obj('SM_GladeCrown' + str(i % 3 + 1), (x, y, point(x, y) - 13), s, R.uniform(0, 360),
        'Forest/Old growth')
for j in range(157):
    radius = R.uniform(850, 3900)
    theta = R.random() * 2 * pi
    x = radius * cos(theta)
    y = radius * sin(theta)
    if y > 0 and abs(x) < 410 and y < 1150: continue
    if any(math.hypot(x - a, y - b) < 220 for a, b in trees): continue
    trees.append((x, y))
    name = 'SM_GladeFir' + str(R.randrange(1, 3)) if j % 3 else 'SM_GladeCrown' + str(
        R.randrange(1, 4))
    obj(name, (x, y, point(x, y) - 15), R.uniform(.72, 1.5), R.uniform(0, 360), 'Forest/Tree line')
# Every canopy variant has its own skin of conduits following its exact bark rings.
# Match the complete transform, including each tree's randomized scale and heading.
feature_tree = None
for tree in list(A.get_all_level_actors()):
    if str(tree.get_folder_path()) not in ('Forest/Old growth', 'Forest/Tree line'):
        continue
    location = tree.get_actor_location()
    if math.hypot(location.x, location.y) > 1880:
        continue
    trunk = tree.static_mesh_component.static_mesh.get_name().removeprefix('SM_')
    trunk = trunk.replace('GladeCrown', 'OldCanopy').replace('GladeFir', 'BlackFir')
    growth = obj('SM_NW_Vines_' + trunk, (location.x, location.y, location.z),
                 folder='Forest/Nanobot vines',
                 label='Bark conduits | ' + tree.get_actor_label())
    growth.set_actor_transform(tree.get_actor_transform(), False, True)
    growth.set_actor_enable_collision(False)
    if abs(location.x + 380) < 1 and abs(location.y + 190) < 1:
        feature_tree = growth
assert feature_tree
# The small, densely branched trees occupy the gap between the fern bed and high crown.
for i, (x,y,scale,heading) in enumerate([
        (-540,-510,1.04,37), (485,-650,1.15,148), (-875,80,1.18,72),
        (860,130,1.06,224), (-200,-1320,1.38,55), (370,-1080,1.04,187),
        (-1390,-740,1.40,322), (1270,-940,1.31,173), (-1170,620,1.29,16),
        (1240,730,1.49,117), (-1840,-1580,1.70,102), (1830,-1260,1.54,235)]):
    obj('SM_GladeBroadleaf', (x,y,point(x,y)-3), scale, heading,
        'Forest/Understory trees', 'Broadleaf understory ' + str(i+1))

# Select a real lit junction facing onto the glade for the close tracking shot.
landmarks = json.loads((D / 'Source/vine_nodes.json').read_text())
tr = feature_tree.get_actor_transform()
candidates = []
for pos, normal in landmarks:
    p = tr.transform_location(V(*pos))
    n = tr.rotation.rotate_vector(V(*normal))
    if 50 < p.z < 200:
        towards = V(-p.x, -p.y, 0).normal()
        candidates.append((n.dot(towards) - abs(p.z - 104) * .0018, p, n))
_, bark_point, bark_normal = max(candidates, key=lambda c: c[0])
roots = obj('SM_NW_ForestRunners', (0, 0, -.5),
            folder='Forest/Nanobot vines',
            label='Vascular network | clearing')
roots.set_actor_enable_collision(False)
for j in range(243):
    rad = R.uniform(146, 1500)
    th = R.random() * 2 * pi
    x = rad * cos(th)
    y = rad * sin(th)
    if y > 0 and abs(x) < 75 and rad < 410: continue
    size = R.uniform(.52, 1.60) * min(1., rad / 240)
    yaw = R.uniform(0, 360)
    if shore(x,y) < 1.02: continue
    obj('SM_Fern' + str(j % 3 + 1), (x, y, point(x, y) - 1.6), size, yaw,
        'Forest/Ferns')
for j in range(44):
    rad = R.uniform(220, 1970)
    th = R.random() * 2 * pi
    x = rad * cos(th)
    y = rad * sin(th)
    if y > 0 and abs(x) < 225 and rad < 680: continue
    s = R.uniform(.13, .68)
    yaw = R.uniform(0, 360)
    if shore(x,y) < 1.01: continue
    obj('SM_MossStone' + str(j % 3 + 1), (x, y, point(x, y) + 1), s, yaw,
        'Forest/Stones')
for x, y, s, yaw in [(-296, -205, .82, -18), (520, -605, .77, 61), (-730, -830, .98, -46),
                     (655, 523, .8, 71)]:
    obj('SM_FallenTrunk1', (x, y, point(x, y) + 7), s, yaw, 'Forest/Deadwood')


# Pools of moonlight and low lantern-colored motes break up the forest depth.
def lamp(label, kind, p, aim, energy, color, radius=0, soft=0, shadows=True):
    r = u.MathLibrary.find_look_at_rotation(V(*p), V(*aim))
    a = spawn(kind, label, p, r, 'Forest/Lighting')
    l = a.light_component
    l.set_mobility(u.ComponentMobility.MOVABLE)
    l.set_intensity(energy)
    l.set_light_color(u.LinearColor(*color, 1))
    l.set_cast_shadows(shadows)
    if radius:
        l.set_editor_property('intensity_units', u.LightUnits.LUMENS)
        l.set_intensity(energy)
        l.set_editor_property('attenuation_radius', radius)
    if soft and kind == u.PointLight: l.set_editor_property('source_radius', soft)
    if kind == u.RectLight:
        l.set_editor_property('source_width', soft)
        l.set_editor_property('source_height', soft * .82)
    return l


moon_key = lamp('Moon | canopy break',
                u.DirectionalLight, (-420, -530, 970), (0, 0, 0),
                .57, (.38, .16, .92),
                shadows=True)
moon_key.set_editor_property('light_source_angle', 2.4)
moon_key.set_editor_property('contact_shadow_length', .07)
lamp('Night sky bounce',
     u.DirectionalLight, (700, 560, 550), (0, 0, 0),
     .18, (.29, .19, .57),
     shadows=False)
# A separate light channel lets a soft, warm eye light reach the singer while the ground stays dark.
hero_channel = u.LightingChannels(channel0=False, channel1=True, channel2=False)
for label, pos, aim, power, hue, span in [
    ('Lhaeira | moonlit face', (-128, 178, 205), (0, 0, 130), 240, (.93, .74, .84), 104),
    ('Lhaeira | eye catchlight', (67, 162, 153), (0, 0, 143), 49, (.61, .49, .88), 63)
]:
    light = lamp(label, u.RectLight, pos, aim, power, hue, 420, span, False)
    light.set_editor_property('lighting_channels', hero_channel)
    light.set_volumetric_scattering_intensity(0.)
rim = lamp('Amethyst edge', (u.RectLight), (123, -175, 214), (0, 0, 117), 380, (.59, .12, .93), 490,
           105, False)
rim.set_volumetric_scattering_intensity(.22)
top = lamp('Break in the branches', u.SpotLight, (-92, 87, 348), (0, -14, 0), 395, (.47, .25, .86),
           580, 0, True)
top.set_editor_property('inner_cone_angle', 12.)
top.set_editor_property('outer_cone_angle', 23.)
top.set_editor_property('contact_shadow_length', .12)
top.set_editor_property('source_radius', 16.)
top.set_volumetric_scattering_intensity(.17)
for j, (x, y, z, hue, energy) in enumerate([(-370, -455, 122, (.52, .12, .96), 1050),
                                            (520, -480, 90, (.31, .14, .84), 990),
                                            (-430, -910, 175, (.56, .17, .96), 1800),
                                            (-175, -270, 30, (.49, .06, .88), 190),
                                            (850, 120, 180, (.49, .08, .77), 630),
                                            (-180, -1330, 270, (.25, .10, .95), 2600),
                                            (620, -1120, 245, (.49, .18, .85), 2200)]):
    light = lamp('Violet glade ' + str(j + 1), u.PointLight, (x, y, z), (0, 0, 0), energy, hue, 890,
                 68, False)
    light.set_volumetric_scattering_intensity(.45)
for j, (pos, aim, power) in enumerate([((-310, -690, 1030), (110, -430, 0), 23000),
                                       ((540, -995, 1160), (25, -526, 0), 17700)]):
    light = lamp('Moon shafts ' + str(j + 1), u.SpotLight, pos, aim, power, (.36, .20, .83), 1820,
                 0, True)
    light.set_editor_property('inner_cone_angle', 6.)
    light.set_editor_property('outer_cone_angle', 15.)
    light.set_volumetric_scattering_intensity(1.16)
fog = spawn(u.ExponentialHeightFog, 'Midnight mist', (0, 0, -40),
            folder='Forest/Lighting').component
for k, val in [('enable_volumetric_fog', True), ('volumetric_fog_distance', 7000.),
               ('fog_density', .047), ('fog_height_falloff', .18),
               ('fog_inscattering_luminance', u.LinearColor(.088, .024, .16, 1)),
               ('start_distance', 52.), ('fog_max_opacity', .82)]:
    fog.set_editor_property(k, val)
# Mist hangs in separate bands behind the performer; the violet backlights reveal their depth.
haze_banks = []
masses = [(-285, -630, 107, .72, .30, .14), (292, -740, 163, .87, .34, .19),
          (-105, -1060, 251, 1.10, .37, .16), (480, -1260, 198, 1.08, .29, .18),
          (-610, -1460, 216, 1.20, .31, .22)]
# Overlapping native volumes extend around all sides and up into the crown layer.
for ring, count, radius, pocket_size in [(0, 7, 1430, 1.65), (1, 11, 3000, 2.45)]:
    for index in range(count):
        angle = 2 * pi * index / count + .34 * ring
        x = radius * cos(angle)
        y = radius * sin(angle)
        z = point(x, y) + 185 + 175 * (.5 + .5 * sin(2.4 * index + ring))
        masses.append((x, y, z, pocket_size, .29, .17))
for i, (x, y, z, scale, radial, height) in enumerate(masses):
    bank = spawn(u.LocalFogVolume,
                 'Suspended haze ' + str(i + 1), (x, y, z),
                 folder='Forest/Mist banks')
    c = bank.get_component_by_class(u.LocalFogVolumeComponent)
    c.set_mobility(u.ComponentMobility.MOVABLE)
    bank.set_actor_scale3d(V(scale, scale, scale))
    c.set_editor_property('radial_fog_extinction', radial)
    c.set_editor_property('height_fog_extinction', height)
    c.set_editor_property('height_fog_falloff', 3.)
    c.set_editor_property('fog_albedo', u.LinearColor(.54, .29, .86, 1))
    c.set_editor_property('fog_emissive', u.LinearColor(.011, .002, .024, 1))
    c.set_editor_property('fog_phase_g', .24)
    haze_banks.append((bank, x, y, z))
# Skim the featured tree across the grain to reveal the mycelium against real bark.
side = V(-bark_normal.y, bark_normal.x, 0)
grazing = bark_point + bark_normal * 88 + side * 107 + V(0, 0, 41)
wood_light = lamp('Bark relief', u.RectLight, (grazing.x, grazing.y, grazing.z),
                  (bark_point.x, bark_point.y, bark_point.z), 540, (.62, .40, .86), 275, 68, False)
wood_light.set_volumetric_scattering_intensity(.16)
post = spawn(u.PostProcessVolume, 'Moonlight exposure', folder='Forest/Lighting')
post.set_editor_property('unbound', True)
pp = post.get_editor_property('settings')
for k, v in [('dynamic_global_illumination_method', u.DynamicGlobalIlluminationMethod.NONE),
             ('reflection_method', u.ReflectionMethod.NONE), ('auto_exposure_min_brightness', 4.0),
             ('auto_exposure_max_brightness', 4.0), ('auto_exposure_bias', 0.),
             ('bloom_intensity', .66), ('vignette_intensity', .26), ('motion_blur_amount', .22),
             ('ambient_occlusion_intensity', .87)]:
    pp.set_editor_property('override_' + k, True)
    pp.set_editor_property(k, v)
post.set_editor_property('settings', pp)
motes = []
embers = random.Random(1075)
# Layer the motes in depth and leave an open lane in front of her mouth and eyes.
for i in range(132):
    if i < 58:
        x, y, z = embers.uniform(-260, 260), embers.uniform(-210, 175), embers.uniform(9, 222)
    else:
        x, y, z = embers.uniform(-830, 830), embers.uniform(-1040, 330), embers.uniform(15, 360)
    if abs(x) < 53 and y > 0 and z > 94:
        x += 67 if x >= 0 else -67
    size = embers.uniform(.034, .091) * (.84 if y > 0 else 1.)
    a = obj('SM_NW_Ember', (x, y, z),
            size,
            folder='Forest/Ember drift',
            label='Amber spore ' + str(i + 1))
    a.static_mesh_component.set_cast_shadow(False)
    a.static_mesh_component.set_mobility(u.ComponentMobility.MOVABLE)
    a.set_actor_enable_collision(False)
    motes.append((a, x, y, z))
char = spawn(u.SkeletalMeshActor, 'Lhaeira | forest song', (0, 0, 0), folder='Performance')
comp = char.skeletal_mesh_component
comp.set_skeletal_mesh_asset(load('/Game/AetherMecha/Characters/Lhaeira/SK_Lhaeira'))
comp.set_editor_property('lighting_channels',
                         u.LightingChannels(channel0=True, channel1=True, channel2=False))
for i, slot in enumerate(comp.get_skeletal_mesh_asset().materials):
    key = str(slot.material_slot_name).removeprefix('LH_')
    if key in ('Face', 'Body', 'Iris', 'DentalSilver'):
        comp.set_material(i, load(B + '/Materials/MI_NW_Lhaeira' + key))
comp.set_editor_property('visibility_based_anim_tick_option',
                         u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
anim = load(P + '/A_Lhaeira_DoorBeneathTheNight')
comp.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE)
comp.set_animation(anim)
# A single continuous song and performance. Camera cuts switch between moving cinema cameras.
tim = json.loads((D / 'Source/timing.json').read_text())
end = math.ceil(24 * tim['duration'])
seq = E.load_asset(seqpath) if E.does_asset_exist(seqpath) else tools.create_asset(
    seqname, P, u.LevelSequence, u.LevelSequenceFactoryNew())
for track in list(seq.get_tracks()):
    seq.remove_track(track)
for b in list(seq.get_bindings()):
    b.remove()
seq.set_display_rate(u.FrameRate(24, 1))
seq.set_playback_start(0)
seq.set_playback_end(end)
binding = seq.add_possessable(char)
st = binding.add_track(u.MovieSceneSkeletalAnimationTrack)
ss = st.add_section()
ss.set_range(0, end)
param = ss.params
param.animation = anim
ss.params = param
aud = seq.add_track(u.MovieSceneAudioTrack)
sect = aud.add_section()
sect.set_sound(load(P + '/SW_TheDoorBeneathTheNight'))
sect.set_range(0, end)


def transform_section(actor, beg, finish):
    b = seq.add_possessable(actor)
    sec = b.add_track(u.MovieScene3DTransformTrack).add_section()
    sec.set_range(beg, finish)
    ch = sec.get_all_channels()
    sc = actor.get_actor_scale3d()
    for k, val in enumerate((sc.x, sc.y, sc.z), 6):
        ch[k].set_default(val)
    return b, ch


def add(ch, j, frame, val):
    ch[j].add_key(u.FrameNumber(int(frame)),
                  float(val),
                  interpolation=u.MovieSceneKeyInterpolation.LINEAR)


for i, (a, x, y, z) in enumerate(motes):
    b, ch = transform_section(a, 0, end)
    base_scale = a.get_actor_scale3d().x
    speed = .25 + .015 * (i % 13)
    for f in [*range(0, end, 41), end]:
        t = f / 24
        phase = t * speed + i * 2.39996
        vals = (x + 14 * sin(phase) + 5 * cos(.53 * phase), y + 9 * cos(.8 * phase + i),
                z + 15 * sin(.61 * phase + i) + 6 * cos(.37 * phase))
        for j, val in enumerate(vals):
            add(ch, j, f, val)
        brightness = (.70 + .26 * sin(.87 * phase)**2 + .24 *
                      (.5 + .5 * cos(.34 * phase))**5) * base_scale
        for j in (6, 7, 8):
            add(ch, j, f, brightness)

for i, (bank, x, y, z) in enumerate(haze_banks):
    _, ch = transform_section(bank, 0, end)
    for f in [*range(0, end, 96), end]:
        t = f / 24
        for channel, value in enumerate(
            (x + 38 * sin(t * .063 + i), y + 23 * cos(t * .044 + i), z + 12 * sin(t * .052 + i))):
            add(ch, channel, f, value)

# Each gust passes from one side of the clearing to the other and then breaks up.
# The upper plume crosses the eye line, the following lower streamer wraps the body.
crests = [4., 23., 45., 69., 93., 119., 153., 181., 202., 233., 257., 283., 309., 328., 346.]
for layer in range(2):
    actor = obj('/Engine/BasicShapes/Cube', (0, 0, 0),
                folder='Forest/Passing violet fog',
                label=['Violet veil | face and shoulders', 'Violet veil | trailing bank'][layer])
    component = actor.static_mesh_component
    component.set_material(0, load(B + '/Materials/MI_NW_SingerMist'))
    component.set_cast_shadow(False)
    component.set_mobility(u.ComponentMobility.MOVABLE)
    component.set_editor_property('translucency_sort_priority', 2 + layer)
    component.set_editor_property('visible_in_ray_tracing', False)
    actor.set_actor_enable_collision(False)
    _, channels = transform_section(actor, 0, end)
    for f in [*range(0, end, 8), end]:
        t = f / 24.
        i = min(range(len(crests)), key=lambda k: abs(t - crests[k] - layer * 1.8))
        width = 6.7 + 1.65 * (1 + sin(i * 2.11))
        passing = (t - crests[i] - layer * 1.8) / width
        presence = max(0., 1. - min(1., abs(passing))**2)
        direction = 1. if i % 3 else -1.
        x = direction * (255 * max(-1., min(1., passing)) + 13 * sin(t * .44 + i))
        y = (46 if layer == 0 else 12) + 16 * sin(t * .125 + layer)
        z = (140 if layer == 0 else 76) + 13 * sin(t * .29 + i + layer)
        extent = (168, 68, 61) if layer == 0 else (192, 86, 69)
        swell = max(.002, presence**.64)
        coords = [x, y, z, 0., 0., 0., *(v * swell / 50. for v in extent)]
        for j in (0, 1, 2, 6, 7, 8):
            add(channels, j, f, coords[j])

# Large wind-borne sheets remain visible among the trunks when the singer's smaller veil clears.
woodland_banks = [(-375, -385, 66, 430, 226, 86), (380, -528, 118, 485, 228, 112),
                  (-115, -855, 290, 580, 315, 155), (-700, 245, 92, 370, 340, 99),
                  (830, 270, 205, 405, 385, 165), (70, 1260, 150, 620, 370, 133),
                  (640, -1350, 430, 620, 370, 182), (-825, -1690, 295, 710, 410, 188)]
for i in range(12):
    angle = 2 * pi * i / 12 + .19
    radius = 2200 + 450 * sin(i * 2.1)
    x, y = radius * cos(angle), radius * sin(angle)
    woodland_banks.append(
        (x, y, point(x, y) + 185 + 255 * (.5 + .5 * sin(i * 1.9)), 790, 540, 165 + 100 * (i % 2)))
for i, (x, y, z, rx, ry, rz) in enumerate(woodland_banks):
    suffix = 'GroundMist' if z < 220 else 'HighMist'
    bank = obj('/Engine/BasicShapes/Cube', (x, y, z), (rx / 50, ry / 50, rz / 50),
               folder='Forest/Wind through the trees',
               label='Purple woodland drift ' + str(i + 1))
    c = bank.static_mesh_component
    c.set_material(0, load(B + '/Materials/MI_NW_' + suffix))
    c.set_cast_shadow(False)
    c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_editor_property('visible_in_ray_tracing', False)
    c.set_editor_property('translucency_sort_priority', -3 if z > 220 else -2)
    bank.set_actor_enable_collision(False)
    _, ch = transform_section(bank, 0, end)
    for f in [*range(0, end, 96), end]:
        t = f / 24.
        phase = t * .049 + i * 1.91
        for j, val in enumerate((x + 75 * sin(phase) + 28 * cos(phase * .73),
                                 y + 48 * cos(phase * .83), z + 19 * sin(phase * 1.33))):
            add(ch, j, f, val)

# This broad, shallow bank follows the same terrain function as the forest mesh.
# Its density field advects continuously, including when the singer's face veil clears.
bed = obj('/Engine/BasicShapes/Cube', (0, 0, 12), (82., 82., 2.7),
          folder='Forest/Mist banks', label='Violet shroud | forest bed')
bed.set_actor_enable_collision(False)
c = bed.static_mesh_component
c.set_material(0, load(B + '/Materials/MI_NW_ForestBed'))
c.set_cast_shadow(False)
c.set_editor_property('visible_in_ray_tracing', False)
c.set_editor_property('translucency_sort_priority', -1)

contact_data = json.loads((D / 'Source/boot_contacts.json').read_text())
for name, track in contact_data['tracks'].items():
    shadow = obj('/Engine/BasicShapes/Plane', (0, 0, -.38),
                 folder='Performance/Foot contact',
                 label='Leaf litter contact | ' + name)
    shadow.static_mesh_component.set_material(0, load(B + '/Materials/M_NW_BootContact'))
    shadow.static_mesh_component.set_cast_shadow(False)
    shadow.static_mesh_component.set_mobility(u.ComponentMobility.MOVABLE)
    shadow.set_actor_enable_collision(False)
    b, ch = transform_section(shadow, 0, end)
    for f in [*range(0, end, 3), end]:
        x, y, yaw, gap = track[min(len(track) - 1, round(f * contact_data['fps'] / 24))]
        # The tight contact lobe disappears as a foot lifts. The moon still casts its shadow.
        amount = max(.01, min(1., 1 - max(0., gap) / 7.0))
        for c, val in [(0, x), (1, y), (2, -.38), (5, yaw), (6, .18 * amount), (7, .32 * amount)]:
            add(ch, c, f, val)
cuts = seq.add_track(u.MovieSceneCameraCutTrack)
# Heading is measured from the front singing position. Each take moves through a short arc.
presets = {
    'glade': (-25, 3, 545, 395, 87, 141, 82, 35, 12),
    'approach': (18, -5, 402, 308, 146, 144, 113, 48, -7),
    'face': (-15, 6, 161, 145, 149, 146, 141, 67, 3),
    'profile': (47, 30, 190, 182, 141, 152, 141, 73, -4),
    'steps': (-25, 12, 368, 323, 92, 106, 81, 36, 6),
    'orbit': (-42, -8, 385, 323, 140, 157, 101, 45, -6),
    'portrait': (19, 4, 225, 188, 147, 153, 135, 62, -5),
    'pendant': (-25, -10, 178, 194, 118, 149, 129, 67, 2),
    'rise': (24, -2, 425, 358, 78, 159, 97, 40, 5),
    'wide': (6, 30, 565, 582, 158, 192, 99, 43, 12),
    'close': (-7, -22, 147, 156, 146, 152, 143, 72, 2),
    'withdraw': (-4, -4, 389, 685, 165, 278, 96, 37, 9),
    'stillwater': (0, 0, 585, 580, 205, 192, 47, 39, 0),
    'rootpulse': (0, 0, 160, 140, 30, 40, 4, 62, 0),
    'heartwood': (0, 0, 204, 192, 110, 125, 110, 46, 0),
    'canopy': (-42, -66, 450, 530, 246, 310, 96, 39, 22),
    'across': (67, 89, 290, 346, 113, 145, 115, 57, -12),
    'veinlight': (-38, -9, 147, 167, 128, 150, 139, 69, 5),
    'footfall': (31, 4, 279, 292, 44, 80, 48, 42, -8)
}
design = [(0, 'glade'), (10, 'approach'), (18, 'face'), (29, 'portrait'), (40, 'orbit'),
          (45, 'rootpulse'), (50, 'profile'), (60, 'footfall'), (72, 'portrait'), (82, 'rise'),
          (89, 'face'), (99, 'orbit'), (109, 'profile'), (119, 'canopy'), (129, 'steps'),
          (141, 'portrait'), (151, 'close'), (161, 'rise'), (172, 'across'), (184, 'face'),
          (195, 'orbit'), (206, 'portrait'), (217, 'steps'), (229, 'veinlight'), (241, 'pendant'),
          (251, 'canopy'), (261, 'rise'), (272, 'orbit'), (282, 'face'), (293, 'portrait'),
          (304, 'stillwater'), (314, 'steps'), (318, 'heartwood'), (325, 'close'), (336, 'portrait'),
          (346, 'withdraw')]
grid = tim['beats']


def nearest(t):
    return min(grid, key=lambda x: abs(x - t))


frames = [0] + [round(nearest(t) * 24) for t, _ in design[1:]] + [end]
shotdata = []
for i, (_, name) in enumerate(design):
    beg, finish = frames[i:i + 2]
    a0, a1, r0, r1, z0, z1, target, focal, offset = presets[name]
    singer_detail = design[i][0] in (184, 325)
    if singer_detail:
        # A gentle push-in brings the silver canines and moving locks into focus on these phrases.
        r0, r1, focal = 135, 113, 80
        a0, a1, z0, z1 = (-8, 5, 146, 144) if name == 'face' else (13, -5, 148, 145)
    twist = 3 * sin(i * 1.33) if i else 0
    camera = spawn(u.CineCameraActor,
                   'Take %02d | %s' % (i + 1, name),
                   folder='Performance/Cameras')
    cc = camera.get_cine_camera_component()
    film = cc.filmback
    film.sensor_width = 36
    film.sensor_height = 15.1875
    cc.filmback = film
    cc.current_focal_length = focal * .80
    cc.current_aperture = 3.5 if name in ('face', 'profile', 'close', 'veinlight', 'portrait',
                                          'rootpulse', 'heartwood') else 5.
    fs = cc.focus_settings
    fs.focus_method = u.CameraFocusMethod.MANUAL
    fs.manual_focus_distance = (r0 + r1) * .5
    cc.focus_settings = fs
    b, ch = transform_section(camera, beg, finish)
    cut = cuts.add_section()
    cut.set_range(beg, finish)
    cut.set_camera_binding_id(seq.get_binding_id(b))
    cam_component = seq.add_possessable(cc)
    cam_component.set_parent(b)
    focus_track = cam_component.add_track(u.MovieSceneFloatTrack)
    focus_track.set_property_name_and_path('ManualFocusDistance',
                                           'FocusSettings.ManualFocusDistance')
    focus_section = focus_track.add_section()
    focus_section.set_range(beg, finish)
    focus_channel = focus_section.get_all_channels()[0]
    last_yaw = None
    for j in range(17):
        t = j / 16
        s = t * t * (3 - 2 * t)
        a = math.radians(a0 + (a1 - a0) * s + twist)
        radius = r0 + (r1 - r0) * s
        z = z0 + (z1 - z0) * s
        loc = V(sin(a) * radius, cos(a) * radius, z)
        aim = V(offset + 2 * sin(pi * s), 0, target + 2.2 * sin(pi * s))
        if name == 'glade':
            aim = V(-71 + 80 * s, 52 * (1 - s), 72 + 22 * s)
        elif name == 'rootpulse':
            loc = V(161 - 22 * s, 208 - 15 * s, 36 + 7 * s)
            aim = V(89 - 15 * s, 64 - 14 * s, 2.5 + 2 * s)
        elif name == 'stillwater':
            loc = V(220 - 57*s, 97 - 14*s, 207 - 15*s)
            aim = V(69 + 15*s, -493 - 23*s, 35 + 10*s)
        elif name == 'withdraw':
            aim = V(9 + 8*s, -14 - 72*s, 92 - 8*s)
        elif name == 'heartwood':
            side = V(-bark_normal.y, bark_normal.x, 0)
            aim = bark_point + side * (13 - 15 * s) + V(0, 0, 7 * s)
            loc = bark_point + bark_normal * (126 - 4 * s) + side * (142 - 39 * s) + V(
                0, 0, 10 + 8 * s)
        elif name == 'pendant':
            aim.z = 115 + 23 * s
        elif name == 'footfall':
            aim.z = 25 + 43 * s
        f = round(beg + (finish - 1 - beg) * t)
        if singer_detail:
            pose = u.AnimPoseExtensions.get_anim_pose_at_time(anim, f/24., u.AnimPoseEvaluationOptions())
            head = u.AnimPoseExtensions.get_bone_pose(pose, 'J_Bip_C_Head', u.AnimPoseSpaces.WORLD).translation
            aim = V(head.x*.68, head.y+5., head.z+2.8)
        rr = u.MathLibrary.find_look_at_rotation(loc, aim)
        # Heading from look-at is wrapped to [-180,180]. Sequencer interpolates
        # numeric keys, so crossing the seam must take the short arc.
        yaw = rr.yaw if last_yaw is None else last_yaw + math.remainder(rr.yaw-last_yaw,360.)
        last_yaw = yaw
        for c, val in enumerate([loc.x, loc.y, loc.z, rr.roll, rr.pitch, yaw]):
            add(ch, c, f, val)
        focus = (loc - aim).length()
        if name == 'glade':
            focus -= 59 * (1 - s)**3
        focus_channel.add_key(u.FrameNumber(int(f)),
                              focus,
                              interpolation=u.MovieSceneKeyInterpolation.LINEAR)
        if j == 0: camera.set_actor_location_and_rotation(loc, rr, False, True)
    shotdata.append([beg, finish, name])
actor = spawn(u.LevelSequenceActor, 'The Door Beneath the Night | play', folder='Performance')
actor.set_sequence(seq)
settings = actor.get_editor_property('playback_settings')
settings.set_editor_property('auto_play', True)
settings.set_editor_property('hide_hud', True)
settings.set_editor_property('hide_player', True)
actor.set_editor_property('playback_settings', settings)
E.save_loaded_asset(seq, False)
assert ed.save_current_level()
(D / 'Source/cuts.json').write_text(json.dumps(shotdata))
print('STAGED', mapname, len(trees), len(shotdata), end)
