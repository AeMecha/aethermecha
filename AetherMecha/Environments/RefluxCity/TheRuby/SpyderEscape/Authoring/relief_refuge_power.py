"""The shelter loses mains power. A separate red circuit carries the survivors to the exit."""
import unreal as u

from relief_cues import SHELTER, TOTAL

# Source frames in the refuge performance. The camera shake has decayed when
# the breaker trips. Wall banks pick up successively from the shutter to the exit.
TRIP = SHELTER + 25
FIRST_BANK = TRIP + 8


def install(seq, world, actors):
    library = u.EditorAssetLibrary
    base = '/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief/'
    red_lens = library.load_asset(base + 'M_Line_WatchRed')
    assert red_lens
    owners = {}
    for binding in seq.get_possessables():
        if not binding.get_parent().is_valid():
            owners.setdefault(str(binding.get_display_name()), []).append(binding)

    def owner(actor):
        for binding in owners.get(actor.get_actor_label(), []):
            if actor in seq.locate_bound_objects(binding, world):
                return binding
        binding = seq.add_possessable(actor)
        owners.setdefault(actor.get_actor_label(), []).append(binding)
        return binding

    def component_binding(actor, component):
        parent = owner(actor)
        for child in parent.get_child_possessables():
            if component in seq.locate_bound_objects(child, world):
                return child
        child = seq.add_possessable(component)
        child.set_parent(parent)
        return child

    def section_after_trip(track):
        for section in track.get_sections():
            if section.get_start_frame() == TRIP:
                track.remove_section(section)
            elif section.get_start_frame() < TRIP and section.get_end_frame() > TRIP:
                section.set_end_frame(TRIP)
        section = track.add_section()
        section.set_range(TRIP, TOTAL)
        return section

    def scalar(channel, frame, value):
        channel.add_key(u.FrameNumber(frame), float(value), interpolation=u.MovieSceneKeyInterpolation.LINEAR)

    def property_track(binding, cls, name):
        for track in binding.find_tracks_by_type(cls):
            if str(track.get_property_name()) == name:
                return track
        track = binding.add_track(cls)
        track.set_property_name_and_path(name, name)
        return track

    def light(actor, on, lumens, tint):
        comp = actor.light_component
        binding = component_binding(actor, comp)
        intensity = property_track(binding, u.MovieSceneFloatTrack, 'Intensity')
        ch = section_after_trip(intensity).get_all_channels()[0]
        scalar(ch, TRIP, 0)
        if not lumens:
            return
        color = property_track(binding, u.MovieSceneColorTrack, 'LightColor')
        for channel, value in zip(section_after_trip(color).get_all_channels(), (*tint, 1.)):
            channel.set_default(value)
            scalar(channel, TRIP, value)
        for frame, level in ((on-1, 0.), (on, .28), (on+2, .76), (on+5, 1.)):
            scalar(ch, frame, lumens*level)

    def fixture(actor, on):
        binding = owner(actor)
        tracks = binding.find_tracks_by_type(u.MovieSceneVisibilityTrack)
        track = tracks[0] if tracks else binding.add_track(u.MovieSceneVisibilityTrack)
        vis = section_after_trip(track).get_all_channels()[0]
        vis.add_key(u.FrameNumber(TRIP), False)
        if on is None:
            return
        vis.add_key(u.FrameNumber(on), True)
        comp = actor.static_mesh_component
        child = component_binding(actor, comp)
        tr = next((t for t in child.find_tracks_by_type(u.MovieScenePrimitiveMaterialTrack)
                   if t.get_material_info().material_slot_index == 0), None)
        if tr is None:
            tr = child.add_track(u.MovieScenePrimitiveMaterialTrack)
            info = u.ComponentMaterialInfo()
            info.material_type = u.ComponentMaterialType.INDEXED_MATERIAL
            info.material_slot_index = 0
            info.material_slot_name = comp.get_material_slot_names()[0]
            tr.set_material_info(info)
        section_after_trip(tr).get_all_channels()[0].add_key(u.FrameNumber(TRIP), red_lens)

    wall = (1., .015, .007)
    bounce = (1., .046, .025)
    local = {
        'Refuge | floor spill': 290,
        'Refuge | door edge on an open hand': 92,
        'Refuge | the woman listens': 115,
        'Door | blue emergency return': 105,
        'Service | grate return in the next bay': 95,
        'Service | light off the passage': 98,
        'Service | worn lamp above the rail': 160,
        'Service | rim beyond the second door': 135,
        'Lock Nine standalone | return from shutter jamb': 148,
        'Lock Nine standalone | landing service light': 140,
        'Lock Nine standalone | light from second doorway': 110,
        'Lock Nine standalone | soft return at the inspection window': 53,
        'Lock Nine standalone | rail light across their fingers': 80,
    }
    switches = 0
    for actor in actors:
        name = actor.get_actor_label()
        y = actor.get_actor_location().y
        on = FIRST_BANK + (0 if y < 3160 else 2 if y < 3420 else 4 if y < 3800 else 6)
        if name in ('Refuge | ceiling strip', 'Service exit | door indexing light'):
            fixture(actor, None)
        elif name == 'Refuge | inset tile light':
            active = int(round(y)) in (2910,3290,3670)
            fixture(actor, on if active else None)
        elif name == 'Service exit | recessed amber lamp':
            fixture(actor, on)
        elif name.startswith('Refuge | amber spillage'):
            light(actor, on, 625 if actor.get_actor_location().x < 0 else 430, wall)
        elif name.startswith(('Refuge | overhead bounce', 'Shutter | raking light on the ripple')):
            light(actor, on, 0., wall)
        elif name.startswith('Service | warm spill'):
            light(actor, on, 145., wall)
        elif name in local:
            light(actor, on, local[name], bounce)
        else:
            continue
        switches += 1
    assert switches >= 40, switches

    # A very short drop in exposure lets the electric failure read across
    # the wet floor and the residual indirect light as the fixtures extinguish.
    fade_tracks = seq.find_tracks_by_type(u.MovieSceneFadeTrack)
    track = fade_tracks[0] if fade_tracks else seq.add_track(u.MovieSceneFadeTrack)
    for sec in track.get_sections():
        if sec.get_start_frame() == TRIP-3:
            track.remove_section(sec)
    sec = track.add_section()
    sec.set_range(TRIP-3, FIRST_BANK+6)
    ch = sec.get_all_channels()[0]
    for f, value in ((TRIP-3,0.),(TRIP-1,.18),(TRIP,.99),(FIRST_BANK-2,.99),
                     (FIRST_BANK-1,.90),(FIRST_BANK+1,.32),(FIRST_BANK+4,0.)):
        scalar(ch, f, value)

    # Let the audience see the backups catch in the same wide before cutting
    # to Sera. Her sleeve gesture begins after this short settling beat.
    track = seq.find_tracks_by_type(u.MovieSceneCameraCutTrack)[0]
    wide = next(s for s in track.get_sections() if s.get_start_frame() == SHELTER)
    sleeve = next(s for s in track.get_sections() if s.get_start_frame() in (940,948))
    sleeve.set_start_frame(948)
    wide.set_end_frame(948)
    camera = owners['Lock Nine standalone | pressure through the refuge'][0]
    for binding in [camera, *camera.get_child_possessables()]:
        for camera_track in binding.get_tracks():
            for camera_section in camera_track.get_sections():
                if camera_section.get_start_frame() == SHELTER and camera_section.get_end_frame() == 940:
                    camera_section.set_end_frame(948)
    print('Refuge power transfer staged', switches, 'fixtures and sources at frame', TRIP)

