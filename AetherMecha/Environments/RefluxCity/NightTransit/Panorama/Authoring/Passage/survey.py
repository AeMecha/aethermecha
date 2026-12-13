from pathlib import Path
import sys, json

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "Condenser04"))
from presets import u, b, F

assert b.LEVEL.load_level(F + "/L_Condenser04")
w = b.EDITOR.get_editor_world()
seq = u.load_asset(F + "/LS_Condenser04")
bound = {
    a.get_name(): str(k.get_display_name())
    for k in seq.get_bindings()
    if not k.get_parent().is_valid()
    for a in seq.locate_bound_objects(k, w)
}
data = []
for a in b.ACTORS.get_all_level_actors():
    p = a.get_actor_location()
    c, d = a.get_actor_bounds(False)
    actor = a.get_name()
    sm = (
        a.static_mesh_component.static_mesh
        if isinstance(a, u.StaticMeshActor)
        else None
    )
    data.append(
        dict(
            name=a.get_actor_label(),
            asset=sm.get_name() if sm else a.get_class().get_name(),
            position=p.to_tuple(),
            c=c.to_tuple(),
            d=d.to_tuple(),
            bound=actor in bound,
            hidden=a.get_editor_property("hidden"),
        )
    )
    if a.get_actor_label() == "Night stock":
        print("EXPOSURE", a.get_editor_property("settings").auto_exposure_bias)
print("SURVEY_DONE", len(data), len(bound), seq.get_playback_end())
tmp = (
    Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
    / "MovieRenders/Passage"
)
tmp.mkdir(exist_ok=True, parents=True)
(tmp / "Survey.json").write_text(json.dumps(data))
