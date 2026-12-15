"""Reopen the independent map and sample the saved UE animation at 24 Hz."""

import unreal as u

g = "/Game/AetherMecha/Cinematics/RefluxCity/OffTheClock/Sill/"
for name, count in [("Pickup", 360), ("Crossing", 360)]:
    assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(g + "L_" + name)
    seq = u.load_asset(g + "LS_" + name)
    assert (
        seq.get_playback_start() == 0
        and seq.get_playback_end() == count
        and seq.get_display_rate().numerator == 24 * seq.get_display_rate().denominator
    )
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    actors = {
        a.get_actor_label(): a
        for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
    }
    if name == "Crossing":
        comp = actors["Ryder"].skeletal_mesh_component
        assert (
            sum(
                comp.get_material(i).get_name().startswith("MI_Sill_Ryder_")
                for i in range(comp.get_num_materials())
                if comp.get_material(i)
            )
            == 2
        )
    if name == "Pickup":
        assert (
            actors["Receipt"]
            .static_mesh_component.static_mesh.get_path_name()
            .startswith(g.replace("Sill", "Accord") + "SM_RM_Receipt.")
        )
    hair = actors["Jay full hair"]
    assert (
        hair.get_component_by_class(u.GroomComponent)
        .get_editor_property("groom_asset")
        .get_name()
        == "GR_Jay_LayeredSweep"
    )
    assert (
        hair.get_attach_parent_actor() == actors["Jay"]
        and str(hair.get_attach_parent_socket_name()) == "J_Bip_C_Head"
    )
    assert (
        actors["On the table"].static_mesh_component.static_mesh.get_name()
        == "SM_RM_OffDuty"
    )
    assert (
        hair.get_component_by_class(u.GroomComponent).get_material(0).get_name()
        == "M_HoneyOak"
    )
    refs = {}
    for k in seq.get_bindings():
        who = seq.locate_bound_objects(k, world)
        assert len(who) == 1, str(k.get_display_name())
        label = who[0].get_actor_label()
        assert label not in refs, label
        refs[label] = k
    gates = sorted(
        [s.get_start_frame(), s.get_end_frame()]
        for s in seq.find_tracks_by_type(u.MovieSceneCameraCutTrack)[0].get_sections()
    )
    frames = [0, 25, 75, 116, 150, 207, 283] + [count]
    assert gates == [list(x) for x in zip(frames, frames[1:])]
    sounds = {}
    for tr in seq.find_tracks_by_type(u.MovieSceneAudioTrack):
        (sec,) = tr.get_sections()
        sound = sec.get_sound()
        sounds[sound.get_name()[3:]] = [
            sec.get_start_frame(),
            round(sound.duration, 5),
            round(sec.get_all_channels()[0].get_default(), 4),
        ]
    (anim,) = (
        refs["Ryder"]
        .find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0]
        .get_sections()
    )
    assert anim.params.animation.get_name() == "A_Ryder_Pickup"
    assert abs(anim.params.animation.get_play_length() - 15) < 0.001
    assert sounds == {}, sounds
    assert len([k for k in refs if k.startswith("Shutter ")]) == 16
    print("HOME_READY", len(refs), gates, sounds)
