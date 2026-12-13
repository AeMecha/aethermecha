"""Author the reversible B look on its own map, bound sequence and MRQ preset."""
from pathlib import Path
import sys

import unreal as u

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_looks as b

BASE = b.D + '/B_Ethereal'
LOOK = b.D + '/B_Ethereal_Refined'
MAP = LOOK + '/L_Refined'
LIGHT_FOLDER = 'Ethereal refinement / practical returns'


def surface(name, parent, color, metal, floor, spread, direction, relief, repeat):
    mi = b.dup(BASE + '/MI_' + parent, LOOK + '/MI_' + name)
    b.M.set_material_instance_vector_parameter_value(mi, 'Albedo', b.COLOR(*color, 1))
    for key, value in [('Metal', metal), ('Minimum roughness', floor), ('Roughness spread', spread),
                       ('Brush directionality', direction), ('Relief scale', relief), ('Repeat', repeat)]:
        b.M.set_material_instance_scalar_parameter_value(mi, key, value)
    b.M.update_material_instance(mi)
    b.save(mi)
    return mi


def vessels(actors):
    oxide = surface('RetortSkin', 'Cladding', (.12, .16, .19), .64, .32, .34, .09, .28, 3.6)
    iron = surface('RolledEdge', 'Nickel', (.33, .38, .40), .88, .23, .30, .39, .19, 3.1)
    seam = surface('PatinatedJoint', 'Cladding', (.25, .21, .15), .77, .34, .28, .19, .25, 2.2)
    paint = surface('SaddleEnamel', 'Enamel', (.042, .069, .080), .12, .34, .31, .03, .20, 2.)
    for name in ('Retorts', 'Far works / exhaust crowns', 'South abutment / main return saddle'):
        slots = {'Oxide': oxide, 'Iron': iron, 'Brass': seam} if name != 'South abutment / main return saddle' else {'Edge': iron, 'Paint': paint}
        comp = actors[name].static_mesh_component
        for slot, finish in slots.items():
            index = comp.get_material_index(slot)
            assert index >= 0, (name, slot)
            comp.set_material(index, finish)


def returns():
    specs = [
        ('Near retort / cyan edge', (11820, 9520, 2400), (10200, 9920, 1770), (.12, .52, .71), 405, 340, 1630, 3500, .17),
        ('Distant crown / blue return', (9740, 14950, 3520), (10700, 16550, 2900), (.10, .32, .72), 315, 380, 2050, 4200, .27),
        ('Lower gallery / reflected water light', (9900, 780, -2480), (11100, 2700, -1720), (.055, .57, .74), 185, 1700, 420, 4600, .28),
        ('Undertrack / far return', (19300, -560, -3300), (18300, 2130, -2110), (.05, .38, .70), 400, 2250, 750, 5300, .36),
    ]
    for spec in specs:
        light = b.lamp(*spec)
        light.get_owner().set_folder_path(LIGHT_FOLDER)


def optics(volume):
    src = u.load_asset(BASE + '/M_DistrictAir')
    dst = b.dup(BASE + '/M_DistrictAir', LOOK + '/M_DistrictAirRefined')
    code = b.M.get_material_property_input_node(src, b.PROP.MP_EMISSIVE_COLOR).get_editor_property('code')
    marker = 'float3 color=Scene.rgb;'
    assert code.count(marker) == 1
    fragment = Path(__file__).with_name('district_scattering.ush').read_text()
    b.M.get_material_property_input_node(dst, b.PROP.MP_EMISSIVE_COLOR).set_editor_property('code', code.replace(marker, marker+'\n'+fragment))
    b.M.recompile_material(dst)
    b.save(dst)
    settings = volume.get_editor_property('settings')
    grain_scale = settings.get_editor_property('film_grain_scale')
    grain_scale.import_text('(X=0.84,Y=0.84)')
    for key, value in [('film_shoulder', .36), ('vignette_intensity', .095),
                       ('bloom_convolution_size', .164), ('bloom_convolution_scatter_dispersion', .60),
                       ('bloom_convolution_intensity', .98), ('film_grain_intensity', .085),
                       ('film_grain_intensity_shadows', .32), ('film_grain_intensity_midtones', .72),
                       ('film_grain_intensity_highlights', .20), ('film_grain_scale', grain_scale),
                       ('scene_fringe_intensity', 0.), ('lens_flare_intensity', 0.)]:
        settings.set_editor_property('override_' + key, True)
        settings.set_editor_property(key, value)
    layers = settings.weighted_blendables
    assert sum(entry.object in (src, dst) for entry in layers.array) == 1
    layers.array = [entry for entry in layers.array if entry.object not in (src, dst)]
    settings.weighted_blendables = layers
    volume.set_editor_property('settings', settings)
    volume.add_or_update_blendable(dst, 1.)



def build():
    assert b.LEVEL.load_level(BASE + '/L_Review')
    if not b.E.does_asset_exist(MAP):
        assert u.EditorLoadingAndSavingUtils.save_map(b.EDITOR.get_editor_world(), MAP)
    assert b.LEVEL.load_level(MAP)
    world = b.EDITOR.get_editor_world()
    assert world.get_path_name().split('.')[0] == MAP
    for actor in b.ACTORS.get_all_level_actors():
        if str(actor.get_folder_path()) == LIGHT_FOLDER:
            b.ACTORS.destroy_actor(actor)
    actors = {a.get_actor_label(): a for a in b.ACTORS.get_all_level_actors()}
    vessels(actors)
    returns()
    optics(actors['Night stock'])
    seq = b.dup(BASE + '/LS_Review', LOOK + '/LS_Refined')
    for actor in actors.values():
        if isinstance(actor, u.LevelSequenceActor):
            actor.set_sequence(seq)
    assert u.LevelSequenceEditorBlueprintLibrary.open_level_sequence(seq)
    u.get_editor_subsystem(u.LevelSequenceEditorSubsystem).fix_actor_references()
    assert all(seq.locate_bound_objects(binding, world) for binding in seq.get_bindings() if not binding.get_parent().is_valid())
    b.save(seq)
    u.LevelSequenceEditorBlueprintLibrary.close_level_sequence()
    assert b.LEVEL.save_current_level()
    preset = b.dup(BASE + '/MRQ_Review', LOOK + '/MRQ_Refined')
    setting = preset.find_setting_by_class(u.MoviePipelineOutputSetting)
    setting.output_directory = u.DirectoryPath('{project_dir}/Saved/MovieRenders/UpperLineLooks/B_Ethereal_Refined')
    b.save(preset)
    print('ETHEREAL_REFINEMENT_SAVED', MAP)


if __name__ == '__main__':
    build()
