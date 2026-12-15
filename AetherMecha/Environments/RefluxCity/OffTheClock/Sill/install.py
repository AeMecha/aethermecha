"""Install only the Sill pickup. Keep Cinder's exterior and drone bindings."""

exec((__import__("pathlib").Path(__file__).resolve().parent / "start.py").read_text())
fresh = not b.E.does_asset_exist(G + "/LS_Pickup")
seq, actors = c.clone(G0 + "/Cinder", "Supper", "Supper", "Pickup")
world = b.EDITOR.get_editor_world()
with gzip.open(raw / "Carry.json.gz", "rt") as stream:
    data = json.load(stream)
stop = data["stop"]
seq.set_playback_end(stop)
seq.set_view_range_end(stop / 24)
seq.set_work_range_end(stop / 24)
for tr in list(seq.get_tracks()):
    if isinstance(tr, (u.MovieSceneCameraCutTrack, u.MovieSceneAudioTrack)):
        seq.remove_track(tr)
vis = {"Passing": [[0, True], [258, False]], "Locked": [[0, False], [258, True]]}
for name, row in data["objects"].items():
    ob = actors[name]
    k = track(ob)
    for typ in (u.MovieSceneVisibilityTrack, u.MovieSceneSkeletalAnimationTrack):
        for tr in k.find_tracks_by_type(typ):
            k.remove_track(tr)
    if name == "Ryder":
        actor_animation("Pickup", name, ob, k, data, stop)
    move(k, ob, name, row, vis, stop, None)


def lens(label, loc, target, mm):
    if label not in actors:
        return make_camera(seq, label, loc, target, mm)
    ob = actors[label]
    ob.set_actor_location_and_rotation(
        V(*loc), u.MathLibrary.find_look_at_rotation(V(*loc), V(*target)), False, True
    )
    cc = ob.get_cine_camera_component()
    cc.current_focal_length = mm
    fs = cc.focus_settings
    fs.manual_focus_distance = math.dist(loc, target)
    cc.focus_settings = fs
    return track(ob)


views = [
    (0, track(actors["Supper 01"])),
    (25, track(actors["Supper 02"])),
    (75, track(actors["Supper 03"])),
    (116, lens("Right side up", (-84, 551, 102), (0, 450, 104), 24.5)),
    (150, lens("Supper 05", (78, 173, 100), (-7, 327, 115), 29)),
    (207, lens("One arm", (-265, 141, 131), (-123, 238, 120), 25)),
    (283, track(actors["Supper 06"])),
]
ct = seq.add_track(u.MovieSceneCameraCutTrack)
for (start, k), end in zip(views, [i for i, _ in views[1:]] + [stop]):
    cut(seq, ct, k, start, end)
if "Sill spill" not in actors:
    light("Sill spill", (0, 401, 11), (-7, 269, 0), (1, 0.45, 0.145), 4.6, 103, 5, 280)
# Reduce the directional amber on the close-up. Preserve the corridor lights.
for label, rgb in [
    ("Return slot", (0.54, 0.485, 0.43)),
    ("Service landing", (0.79, 0.51, 0.36)),
    ("Landing spill", (0.84, 0.55, 0.42)),
]:
    actors[label].light_component.set_light_color(u.LinearColor(*rgb, 1))
# Keep the return air at ankle level. Derive from Cinder on every rebuild.
for k in seq.get_bindings() if fresh else []:
    who = seq.locate_bound_objects(k, world)
    if not who:
        continue
    label = who[0].get_actor_label()
    dust = label.startswith("Filter dust ")
    if not (dust or label.startswith("Return air ")):
        continue
    for tr in k.find_tracks_by_type(u.MovieScene3DTransformTrack):
        for sec in tr.get_sections():
            channels = sec.get_all_channels()
            z = channels[2]
            for key in z.get_keys():
                key.set_value(
                    key.get_value() * (0.155 if dust else 0.44) + (0 if dust else 0.54)
                )
            if dust:
                for ch in channels[6:9]:
                    ch.set_default(0.68)

c.save(seq)
for name, i, j in [("Return", 0, stop)]:
    setting("Pickup", name, j - i, 1280, 3, i)
    cfg = load(G + "/MRQ_" + name)
    cfg.find_setting_by_class(
        u.MoviePipelineOutputSetting
    ).output_directory = u.DirectoryPath(
        "{project_dir}/Saved/MovieRenders/Sill/" + name
    )
    b.save(cfg)
print("HOME_READY", G, stop)

# The overhead fixture is visible in only the last angle. Local overrides
# on this copy protect the preceding corridor material response.
seq, actors = c.clone(G, "Pickup", "Pickup", "Crossing")
sk = actors["Ryder"].skeletal_mesh_component
M = u.MaterialEditingLibrary
found = []
for j, slot in enumerate(sk.skeletal_mesh_asset.materials):
    label = str(slot.material_slot_name)
    if label not in ["Ryder_Fade", "Ryder_CropFiber"]:
        continue
    source = G0 + "/Meridian/MI_Meridian_" + label
    dest = G + "/MI_Sill_" + label
    inst = load(dest) if b.E.does_asset_exist(dest) else b.dup(source, dest)
    rgb = (0.56, 0.342, 0.216) if label.endswith("Fade") else (0.67, 0.412, 0.251)
    M.set_material_instance_vector_parameter_value(inst, "Tint", u.LinearColor(*rgb, 1))
    M.set_material_instance_scalar_parameter_value(inst, "Roughness", 0.86)
    M.set_material_instance_scalar_parameter_value(inst, "Specular", 0.035)
    M.update_material_instance(inst)
    b.save(inst)
    sk.set_material(j, inst)
    found.append(label)
assert len(found) == 2, found
c.save(seq)
setting("Crossing", "Ceiling", 45, 1280, 3, 283)
cfg = load(G + "/MRQ_Ceiling")
cfg.find_setting_by_class(
    u.MoviePipelineOutputSetting
).output_directory = u.DirectoryPath("{project_dir}/Saved/MovieRenders/Sill/Ceiling")
b.save(cfg)
print("HOME_READY", "Crossing", found)
