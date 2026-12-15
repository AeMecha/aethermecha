"""Keep both pour caches off outside their existing intervals during MRQ preroll."""

import unreal as u

g = "/Game/AetherMecha/Cinematics/RefluxCity/RyderBar/AfterHours/"
E = u.EditorAssetLibrary


def clip():
    seq = E.load_asset(g + "LS_Rail_Action")
    n = 0
    for bind in seq.get_bindings():
        if not str(bind.get_display_name()).startswith("Azure Cloud | Cordial | "):
            continue
        section = bind.find_tracks_by_type(u.MovieSceneVisibilityTrack)[
            0
        ].get_sections()[0]
        ch = section.get_all_channels()[0]
        keys = ch.get_keys()
        if not keys:
            # Preserve authored in/out times. Inactive sections alone don't guarantee
            # hidden actors when MRQ warms a later camera up inside an earlier cut.
            start, stop = section.get_start_frame(), section.get_end_frame()
            assert 132 <= start < stop <= 210
            section.set_range(0, 340)
            ch.set_default(False)
            for frame, value in [(0, False), (start, True), (stop, False)]:
                ch.add_key(u.FrameNumber(frame), value)
        print(
            "RAIL_FLOW",
            bind.get_display_name(),
            [(k.get_time().frame_number.value, k.get_value()) for k in ch.get_keys()],
        )
        n += 1
    assert n == 2, n
    assert E.save_loaded_asset(seq, False)
    cfg = (
        E.load_asset(g + "MRQ_Service")
        if E.does_asset_exist(g + "MRQ_Service")
        else E.duplicate_asset(g + "MRQ_Print", g + "MRQ_Service")
    )
    out = cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
    out.output_directory = u.DirectoryPath(
        "{project_dir}/Saved/MovieRenders/AfterHours/Service"
    )
    out.custom_start_frame = 2112 + 210
    out.custom_end_frame = 2112 + 261
    assert E.save_loaded_asset(cfg, False)


clip()
print("RAIL_READY", "Liquid visibility and service pickup")
