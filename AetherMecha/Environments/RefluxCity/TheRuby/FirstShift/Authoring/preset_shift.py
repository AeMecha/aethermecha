"""Build the production preset and a sparse contact-sheet preset."""
import unreal as u

assets = u.EditorAssetLibrary
destination = '/Game/AetherMecha/Cinematics/RefluxCity/FirstShift'
render_folder = '/mnt/MECHA/AetherMecha/Renders/RefluxCity/TheRuby/FirstShiftFrames'
for name, width, height, step, directory in (
    ('MRQ_FirstShift1080', 1920, 1080, 1, render_folder),
    ('MRQ_FirstShiftProof', 960, 540, 12, '/tmp/jay-shift-film/Proof'),
):
    path = destination+'/'+name if step == 1 else '/Game/__FirstShiftReview/'+name
    prior = assets.load_asset(path) if assets.does_asset_exist(path) else None
    cfg = prior or u.AssetToolsHelpers.get_asset_tools().create_asset(
        name, path.rsplit('/',1)[0], u.MoviePipelinePrimaryConfig, u.MoviePipelinePrimaryConfigFactory())
    output = cfg.find_or_add_setting_by_class(u.MoviePipelineOutputSetting)
    output.output_directory = u.DirectoryPath(directory)
    output.output_resolution = u.IntPoint(width, height)
    output.file_name_format = '{frame_number}'
    output.zero_pad_frame_numbers = 6
    output.output_frame_rate = u.FrameRate(24, 1)
    output.use_custom_frame_rate = True
    output.output_frame_step = step
    output.flush_disk_writes_per_shot = True
    cfg.find_or_add_setting_by_class(u.MoviePipelineDeferredPassBase)
    cfg.find_or_add_setting_by_class(u.MoviePipelineImageSequenceOutput_JPG)
    aa = cfg.find_or_add_setting_by_class(u.MoviePipelineAntiAliasingSetting)
    aa.spatial_sample_count = aa.temporal_sample_count = 1
    aa.engine_warm_up_count = 12
    aa.render_warm_up_count = 4
    game = cfg.find_or_add_setting_by_class(u.MoviePipelineGameOverrideSetting)
    game.cinematic_quality_settings = False
    game.use_lod_zero = False
    console = cfg.find_or_add_setting_by_class(u.MoviePipelineConsoleVariableSetting)
    for key, value in {
        'r.AntiAliasingMethod':2,'r.DynamicGlobalIlluminationMethod':0,'r.ReflectionMethod':2,
        'r.Shadow.Virtual.Enable':0,'r.ShadowQuality':4,'r.Shadow.MaxResolution':2048,
        'r.Lumen.DiffuseIndirect.Allow':0,'r.Lumen.Reflections.Allow':0,'r.ScreenPercentage':100,
        'r.VolumetricFog':1,'r.VolumetricFog.GridPixelSize':8,'r.VolumetricFog.GridSizeZ':96,
        'r.MotionBlurQuality':3,'r.ContactShadows':1,'r.AmbientOcclusionLevels':2,
        'r.Streaming.PoolSize':4000,
    }.items():
        console.add_or_update_console_variable(key,float(value))
    assert assets.save_loaded_asset(cfg,False)
print('FIRST_SHIFT_PRESETS')
