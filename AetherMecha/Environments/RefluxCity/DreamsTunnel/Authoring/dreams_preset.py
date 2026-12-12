import unreal as u
from pathlib import Path

folder = '/Game/AetherMecha/Environments/RefluxCity/DreamsTunnel/Performance'
n = 'MRQ_RefluxScope'
E = u.EditorAssetLibrary
cfg = E.load_asset(folder + '/' + n) if E.does_asset_exist(
    folder + '/' + n) else u.AssetToolsHelpers.get_asset_tools().create_asset(
        n, folder, u.MoviePipelinePrimaryConfig, u.MoviePipelinePrimaryConfigFactory())
o = cfg.find_or_add_setting_by_class(u.MoviePipelineOutputSetting)
o.output_directory = u.DirectoryPath('/mnt/MECHA/AetherMecha/Renders/RefluxCity/DreamsTunnel/Frames')
o.output_resolution = u.IntPoint(2560, 1080)
o.file_name_format = '{frame_number}'
o.zero_pad_frame_numbers = 6
o.output_frame_rate = u.FrameRate(24, 1)
o.use_custom_frame_rate = True
o.flush_disk_writes_per_shot = True
for x in list(cfg.get_all_settings()):
    if isinstance(x, u.MoviePipelineImageSequenceOutputBase) and not isinstance(
            x, u.MoviePipelineImageSequenceOutput_JPG):
        cfg.remove_setting(x)
cfg.find_or_add_setting_by_class(u.MoviePipelineDeferredPassBase)
cfg.find_or_add_setting_by_class(u.MoviePipelineImageSequenceOutput_JPG)
aa = cfg.find_or_add_setting_by_class(u.MoviePipelineAntiAliasingSetting)
aa.spatial_sample_count = 1
aa.temporal_sample_count = 1
aa.engine_warm_up_count = 12
aa.render_warm_up_count = 4
aa.override_anti_aliasing = False
game = cfg.find_or_add_setting_by_class(u.MoviePipelineGameOverrideSetting)
game.cinematic_quality_settings = False
game.use_lod_zero = False
c = cfg.find_or_add_setting_by_class(u.MoviePipelineConsoleVariableSetting)
for k, v in {
        'r.AntiAliasingMethod': 2,
        'r.DynamicGlobalIlluminationMethod': 0,
        'r.ReflectionMethod': 0,
        'r.Shadow.Virtual.Enable': 0,
        'r.ShadowQuality': 4,
        'r.Shadow.MaxResolution': 2048,
        'r.Lumen.DiffuseIndirect.Allow': 0,
        'r.Lumen.Reflections.Allow': 0,
        'r.ScreenPercentage': 100,
        'r.VolumetricFog': 1,
        'r.VolumetricFog.GridPixelSize': 8,
        'r.VolumetricFog.GridSizeZ': 96,
        'r.MotionBlurQuality': 3,
        'r.ContactShadows': 1,
        'r.AmbientOcclusionLevels': 2,
        'r.Streaming.PoolSize': 4000
}.items():
    c.add_or_update_console_variable(k, float(v))
E.save_loaded_asset(cfg, False)
print('PRESET_SAVED')
