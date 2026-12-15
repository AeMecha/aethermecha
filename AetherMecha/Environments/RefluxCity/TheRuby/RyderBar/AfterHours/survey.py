import unreal as u, json
from pathlib import Path

x = Path("/mnt/MECHA/UnrealProjects/AetherMecha/Saved/MovieRenders/AfterHours")
r = "/Game/AetherMecha/Cinematics/RefluxCity/"
b = r + "RyderBar"
c = r + "SensualPrime"
a = u.get_editor_subsystem(u.EditorActorSubsystem)
l = u.get_editor_subsystem(u.LevelEditorSubsystem)
load = u.EditorAssetLibrary.load_asset
info = {}


def path(z):
    return z.get_path_name().split(".")[0] if z else None


for name in [
    "Characters/Ryder/SK_Ryder",
    "Cinematics/RefluxCity/OffTheClock/Accord/SK_Ryder_Accord",
    "Cinematics/RefluxCity/OffTheClock/Tact/SK_Ryder_Tact",
]:
    m = load("/Game/AetherMecha/" + name)
    info[name] = {
        "rig": path(m.skeleton),
        "morph": list(map(str, m.get_all_morph_target_names())),
        "palette": {
            str(s.material_slot_name): path(s.material_interface) for s in m.materials
        },
    }
anim = load(b + "/Performance/A_Ryder_AzureCloud")
info["anim"] = [
    path(anim.get_editor_property("skeleton")),
    [str(d) for d in dir(anim) if "skeleton" in d or "bone" in d or "curve" in d],
]
assert l.load_level(c + "/L_TheRuby_SensualPrime")
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
for seq in [
    load(b + "/Edit/LS_Ryder_AzureCloud"),
    load(c + "/Edit/LS_SensualPrime_WithSpyder"),
    load(c + "/Edit/LS_SensualPrime"),
]:
    tracks = []
    for t in seq.get_tracks():
        for s in t.get_sections():
            if (
                isinstance(t, u.MovieSceneSubTrack)
                or isinstance(t, u.MovieSceneCameraCutTrack)
                and (
                    seq.get_playback_end() <= 340 or 2100 <= s.get_start_frame() <= 2452
                )
            ):
                tracks.append(
                    (
                        str(t.get_display_name()),
                        s.get_start_frame(),
                        s.get_end_frame(),
                        path(s.get_sequence())
                        if isinstance(t, u.MovieSceneSubTrack)
                        else "cut",
                    )
                )
    missing = [
        str(k.get_display_name())
        for k in seq.get_bindings()
        if not seq.locate_bound_objects(k, world)
    ]
    info[seq.get_name()] = [
        seq.get_playback_start(),
        seq.get_playback_end(),
        tracks,
        len(seq.get_bindings()),
        len(missing),
        missing[:10],
    ]
info["set"] = {}
for ob in a.get_all_level_actors():
    p = ob.get_actor_location()
    n = ob.get_actor_label()
    if (
        "Azure Cloud |" in n
        or (3800 < p.x < 4050 and 1020 < p.y < 1400 and p.z < 300)
        or isinstance(ob, u.PostProcessVolume)
    ):
        info["set"][n] = [
            ob.get_class().get_name(),
            [round(i, 1) for i in (p.x, p.y, p.z)],
            str(ob.get_actor_scale3d()),
            path(ob.static_mesh_component.static_mesh)
            if isinstance(ob, u.StaticMeshActor)
            else "",
        ]
(x / "survey.json").write_text(json.dumps(info, indent=1))
print("RAIL_READY", len(info["set"]))
