"""Movie Render Queue presets for the leading coach's exterior shots."""
from pathlib import Path
import sys
import unreal as u

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from assets import B, E, save


def build():
    for name, start, end in [('Cab', 0, 116), ('Departure', 667, 720)]:
        dst = B + '/MRQ_NightTransit_' + name
        config = (E.load_asset(dst) if E.does_asset_exist(dst)
                  else E.duplicate_asset(B + '/MRQ_NightTransit_Master', dst))
        output = config.find_or_add_setting_by_class(u.MoviePipelineOutputSetting)
        output.output_directory = u.DirectoryPath(str(here.parent / 'Frames' / name))
        output.output_resolution = u.IntPoint(3840, 2160)
        output.use_custom_playback_range = True
        # The outgoing shot provides history for the cut to the departure at 677.
        output.custom_start_frame = start
        output.custom_end_frame = end
        jpeg = config.find_setting_by_class(u.MoviePipelineImageSequenceOutput_JPG)
        if jpeg:
            config.remove_setting(jpeg)
        config.find_or_add_setting_by_class(u.MoviePipelineImageSequenceOutput_PNG)
        cv = config.find_or_add_setting_by_class(u.MoviePipelineConsoleVariableSetting)
        for key, val in {'r.VolumetricFog.GridPixelSize': 10, 'r.VolumetricFog.GridSizeZ': 80,
                         'r.Lumen.Reflections.DownsampleFactor': 2, 'r.Lumen.ScreenProbeGather.DownsampleFactor': 32,
                         'r.Streaming.PoolSize': 1000}.items():
            cv.add_or_update_console_variable(key, float(val))
        save(config)


if __name__ == '__main__':
    build()
