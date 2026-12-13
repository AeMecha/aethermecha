"""Night Market. Derive an isolated, single-exposure copy from the approved wide level."""

import json
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent / "Condenser04")]
from presets import b, u
from review_views import fix

P = b.P + "/Undercurrent"
G = b.P + "/NightMarket"
L = G + "/L_Wide"
folder = "Night Market / Tenancies"
raw = (
    Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
    / "MovieRenders/NightMarket"
)
raw.mkdir(parents=True, exist_ok=True)


def save_shot():
    if not b.E.does_asset_exist(L):
        assert b.LEVEL.load_level(P + "/L_Wide")
        assert u.EditorLoadingAndSavingUtils.save_map(b.EDITOR.get_editor_world(), L)
    assert b.LEVEL.load_level(L)
    assert b.EDITOR.get_editor_world().get_path_name().split(".")[0] == L
    seq = b.dup(P + "/LS_Wide", G + "/LS_Wide")
    data = {}
    actors = {}
    for a in b.ACTORS.get_all_level_actors():
        if str(a.get_folder_path()) == folder:
            b.ACTORS.destroy_actor(a)
            continue
        if isinstance(a, u.LevelSequenceActor):
            a.set_sequence(seq)
        n = a.get_actor_label()
        actors[n] = a
        if (
            isinstance(a, u.StaticMeshActor)
            and a.static_mesh_component.static_mesh
            and not a.get_editor_property("hidden")
        ):
            c = a.static_mesh_component
            data[n] = [
                str(c.static_mesh.get_name()),
                [p.to_tuple() for p in a.get_actor_bounds(False)],
                a.get_actor_location().to_tuple(),
                a.get_actor_rotation().yaw,
                c.static_mesh.get_num_triangles(0),
            ]
    (raw / "assets.json").write_text(json.dumps(data, indent=1))
    fix(seq)
    seq.set_playback_start(408)
    seq.set_playback_end(409)
    b.save(seq)
    for job in ("Wide", "WideZ", "WideProof", "WideProofZ"):
        cfg = b.dup(P + "/MRQ_" + job, G + "/MRQ_" + job)
        out = cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
        out.output_directory = u.DirectoryPath(
            "{project_dir}/Saved/MovieRenders/NightMarket/" + job
        )
        b.save(cfg)
    from tenancies import stage

    stage(b, u, actors, here, G, folder, raw)
    assert b.LEVEL.save_current_level()
    print("NIGHTMARKET_READY")


if __name__ == "__main__":
    save_shot()
