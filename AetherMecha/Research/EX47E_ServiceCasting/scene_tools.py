"""Shared isolated Unreal scene builder for the EX-47E service casting."""

from pathlib import Path
import sys, hashlib, json
import unreal as u

ROOT = Path(__file__).resolve().parent
sys.path.insert(
    0,
    str(
        ROOT.parents[1] / "Environments/RefluxCity/NightTransit/Panorama/Authoring/LookDevelopment"
    ),
)
import build_looks as b

F = "/Game/AetherMecha/Research/EX47E_ServiceCasting"
PREV = "/Game/AetherMecha/Research/EX47E_Finishes"
OUT = ROOT.parents[1] / "Renders/Research/EX47E_ServiceCasting"
E, M = b.E, b.M
V = u.Vector
E.make_directory(F)


def clone_level(old, new):
    assert b.LEVEL.load_level(PREV + "/L_C_" + old)
    if not E.does_asset_exist(F + "/L_" + new):
        assert u.EditorLoadingAndSavingUtils.save_map(b.EDITOR.get_editor_world(), F + "/L_" + new)
    assert b.LEVEL.load_level(F + "/L_" + new)
    actors = b.ACTORS.get_all_level_actors()
    leg = next(
        a.static_mesh_component
        for a in actors
        if a.get_actor_label() == "Lantern loader | ShinStarboard"
    )
    label = "Raking reflection inspection" if old == "Grazing" else "Shin / close product camera"
    return leg, next(a for a in actors if a.get_actor_label() == label)


def bind(view, name, cam):
    seq = b.asset(F, "LS_" + name, u.LevelSequence, u.LevelSequenceFactoryNew)
    for track in seq.get_tracks():
        seq.remove_track(track)
    for bd in seq.get_bindings():
        bd.remove()
    seq.set_display_rate(u.FrameRate(24, 1))
    seq.set_playback_start(-48)
    seq.set_playback_end(5)
    binding = seq.add_possessable(cam)
    cut = seq.add_track(u.MovieSceneCameraCutTrack).add_section()
    cut.set_range(-48, 5)
    cut.set_camera_binding_id(seq.get_binding_id(binding))
    b.save(seq)
    cfg = b.dup(PREV + "/MRQ_C_" + view, F + "/MRQ_" + name)
    cfg.find_setting_by_class(u.MoviePipelineOutputSetting).output_directory = u.DirectoryPath(
        "{project_dir}/Saved/MovieRenders/EX47E_ServiceCasting/" + name
    )
    b.save(cfg)
    assert b.LEVEL.save_current_level()


def matched_state():
    rows = []
    for actor in b.ACTORS.get_all_level_actors():
        row = [
            actor.get_actor_label(),
            actor.get_class().get_name(),
            actor.get_actor_transform().export_text(),
        ]
        if isinstance(actor, u.Light):
            light = actor.light_component
            row += [
                str(light.intensity),
                [getattr(light.light_color, k) for k in ("r", "g", "b", "a")],
            ]
        if isinstance(actor, u.CineCameraActor):
            c = actor.get_cine_camera_component()
            row += [
                c.current_aperture,
                c.current_focal_length,
                c.focus_settings.export_text(),
                c.post_process_settings.export_text(),
                c.filmback.export_text(),
            ]
        if isinstance(actor, u.StaticMeshActor) and row[0] != "Lantern loader | ShinStarboard":
            comp = actor.static_mesh_component
            if comp.static_mesh:
                row += [
                    comp.static_mesh.get_path_name(),
                    [
                        str(comp.get_material(i).get_path_name()) if comp.get_material(i) else None
                        for i in range(comp.get_num_materials())
                    ],
                ]
        rows.append(row)
    payload = json.dumps(sorted(rows, key=lambda r: r[:3]), indent=2)
    return hashlib.sha256(payload.encode()).hexdigest()
