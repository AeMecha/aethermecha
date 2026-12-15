exec((__import__("pathlib").Path(__file__).resolve().parent / "start.py").read_text())
assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(
    G0 + "/Accord/L_Supper"
)
actors = {ob.get_actor_label(): ob for ob in A.get_all_level_actors()}
out = {}
for k, o in actors.items():
    pt = o.get_actor_location()
    data = [o.get_class().get_name(), [round(x, 2) for x in pt.to_tuple()]]
    if isinstance(o, u.Light):
        l = o.light_component
        data.extend(
            [
                round(l.intensity, 2),
                str(l.light_color),
                o.get_actor_rotation().to_tuple(),
            ]
        )
    if isinstance(o, u.StaticMeshActor):
        sm = o.static_mesh_component
        data.extend(
            [[round(v, 1) for v in x.to_tuple()] for x in o.get_actor_bounds(False)]
        )
        data.append([m.get_name() if m else "" for m in sm.get_materials()])
    out[k] = data
(raw / "actors.json").write_text(json.dumps(out))
print("HOME_READY", len(out))
