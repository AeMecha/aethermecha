"""Read the actual master, component channels and fixtures before lighting changes."""

import unreal as u
from pathlib import Path
import gc

raw = (
    Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
    / "MovieRenders/LockNight"
)
root = "/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape"


def survey():
    assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(
        root + "/L_Reflux_PumpExchange"
    )
    lv = u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
    seq = u.load_asset(root + "/Edit/LS_LockNine_Standalone")
    cfg = u.load_asset(root + "/Edit/MRQ_LockNine_Standalone1080")
    with (
        open(raw / "fixtures.txt", "w") as f,
        open(raw / "hardware.txt", "w") as h,
        open(raw / "timing.txt", "w") as o,
    ):
        for a in lv:
            n = a.get_actor_label()
            if isinstance(a, u.Light):
                c = a.light_component
                p = a.get_actor_location()
                print(
                    n,
                    a.get_class().get_name(),
                    tuple(round(x) for x in p.to_tuple()),
                    tuple(round(x, 2) for x in c.get_light_color().to_tuple()[:3]),
                    round(c.intensity, 2),
                    c.cast_shadows,
                    round(getattr(c, "attenuation_radius", 0)),
                    file=f,
                )
            elif isinstance(a, u.StaticMeshActor):
                c = a.static_mesh_component
                print(
                    n,
                    c.static_mesh and c.static_mesh.get_name(),
                    ",".join(
                        t.get_name() if t else "none" for t in c.get_materials()[:6]
                    ),
                    file=h,
                )
            elif isinstance(a, u.ExponentialHeightFog):
                print(n, a.component.get_editor_property("fog_density"), file=f)
        print(len(lv), seq.get_playback_end(), file=o)
        for t in seq.get_tracks():
            print(t.get_class().get_name(), t.get_display_name(), file=o)
            for s in t.get_sections():
                print(
                    s.get_start_frame(),
                    s.get_end_frame(),
                    s.get_sequence().get_name()
                    if hasattr(s, "get_sequence")
                    else "audio",
                    file=o,
                )
        for opt in cfg.get_all_settings():
            print(opt.get_class().get_name(), file=o)
            for p in (
                "temporal_sample_count",
                "spatial_sample_count",
                "output_resolution",
                "engine_warm_up_count",
                "render_warm_up_count",
                "shutter_timing",
                "file_name_format",
                "anti_aliasing_method",
            ):
                if hasattr(opt, p):
                    print(p, getattr(opt, p), file=o)
        cv = cfg.find_setting_by_class(u.MoviePipelineConsoleVariableSetting)
        if cv:
            for i in cv.get_console_variables():
                print(i, file=o)


survey()
gc.collect()
print("NINE_READY survey")
