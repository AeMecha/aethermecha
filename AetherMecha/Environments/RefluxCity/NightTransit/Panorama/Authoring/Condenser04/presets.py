from pathlib import Path
import sys
import unreal as u

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "LookDevelopment"), str(HERE.parent / "LookDevelopment/Surfaces")]
import build_looks as b
from review_views import FOLDER as OLD

F = b.P + "/Condenser04"


def presets():
    for job in ("Before", "Wide", "Drive", "Gallery", "Elevation", "Preview", "Path"):
        cfg = b.dup(OLD + "/Review/MRQ_AfterWide", F + "/MRQ_" + job)
        out = cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
        out.output_directory = u.DirectoryPath("{project_dir}/Saved/MovieRenders/Condenser04/" + job)
        out.custom_start_frame, out.custom_end_frame = (
            (360, 444) if job == "Preview" else ((408, 420) if job == "Path" else (399, 409))
        )
        out.file_name_format = "{frame_number}"
        cfg.find_or_add_setting_by_class(u.MoviePipelineImageSequenceOutput_EXR)
        # The paired PNG and EXR here use the production display treatment.
        # With the UE tone curve enabled, EXR contains tone-curved linear display values.
        if job == "Path":
            deferred = cfg.find_setting_by_class(u.MoviePipelineDeferredPassBase)
            if not isinstance(deferred, u.MoviePipelineDeferredPass_PathTracer):
                cfg.remove_setting(deferred)
            pt = cfg.find_or_add_setting_by_class(u.MoviePipelineDeferredPass_PathTracer)
            pt.reference_motion_blur = True
            aa = cfg.find_setting_by_class(u.MoviePipelineAntiAliasingSetting)
            out.output_resolution = u.IntPoint(1920, 1080)
            aa.engine_warm_up_count = 4
            aa.render_warm_up_count = 2
            # Limit simultaneous Vulkan geometry allocations per engine tick.
            aa.spatial_sample_count = 2
            aa.temporal_sample_count = 24
            cv = cfg.find_setting_by_class(u.MoviePipelineConsoleVariableSetting)
            cv.add_or_update_console_variable("r.PathTracing.MaxBounces", 6.0)
            for key, v in [
                ("r.DynamicGlobalIlluminationMethod", 0),
                ("r.ReflectionMethod", 0),
                ("r.Lumen.DiffuseIndirect.Allow", 0),
                ("r.Lumen.Reflections.Allow", 0),
                ("r.Shadow.Virtual.Enable", 0),
                ("r.Streaming.PoolSize", 750),
                ("r.VolumetricFog.GridPixelSize", 12),
                ("r.PathTracing.Denoiser", 1),
            ]:
                cv.add_or_update_console_variable(key, float(v))
        b.save(cfg)
    # Retain untone-mapped HDR independently of the native cinema reference PNG.
    for base in ("Wide", "Preview", "Before"):
        name = base + "Linear"
        cfg = b.dup(F + "/MRQ_" + base, F + "/MRQ_" + name)
        cfg.find_setting_by_class(u.MoviePipelineOutputSetting).output_directory = u.DirectoryPath(
            "{project_dir}/Saved/MovieRenders/Condenser04/" + name
        )
        cfg.find_or_add_setting_by_class(u.MoviePipelineColorSetting).disable_tone_curve = True
        png = cfg.find_setting_by_class(u.MoviePipelineImageSequenceOutput_PNG)
        if png:
            cfg.remove_setting(png)
        b.save(cfg)
    print("CONDENSER_PRESETS_READY")


if __name__ == "__main__":
    presets()
