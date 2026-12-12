from pathlib import Path
import unreal as u
b='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
folder=b+'/Finish'
root=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/CinematicFinish')
E=u.EditorAssetLibrary;tools=u.AssetToolsHelpers.get_asset_tools()
for name,lo,hi in [('Cockpit',761,812),('Departure',1176,1248),('City',1512,1572),('Cache',1536,1537),('Master',0,1992),('RailFinal',1176,1284),('Alarm',1944,1992)]:
    asset='MRQ_Dream_'+name;path=folder+'/'+asset
    cfg=u.load_asset(path) if E.does_asset_exist(path) else tools.create_asset(asset,folder,u.MoviePipelinePrimaryConfig,u.MoviePipelinePrimaryConfigFactory())
    add=cfg.find_or_add_setting_by_class
    out=add(u.MoviePipelineOutputSetting);out.output_directory=u.DirectoryPath(str(root/name));out.file_name_format='{frame_number}';out.zero_pad_frame_numbers=6;out.output_resolution=u.IntPoint(3840,1608) if name in ('Master','RailFinal','Alarm') else u.IntPoint(1920,804)
    out.use_custom_frame_rate=True;out.output_frame_rate=u.FrameRate(24,1);out.use_custom_playback_range=True;out.custom_start_frame=lo;out.custom_end_frame=hi;out.flush_disk_writes_per_shot=True
    add(u.MoviePipelineDeferredPassBase)
    if name=='Cache':add(u.MoviePipelineImageSequenceOutput_PNG)
    else:
        exr=add(u.MoviePipelineImageSequenceOutput_EXR);exr.compression=u.EXRCompressionFormat.PIZ
        add(u.MoviePipelineColorSetting).disable_tone_curve=True
    aa=add(u.MoviePipelineAntiAliasingSetting);aa.spatial_sample_count=1;aa.temporal_sample_count=4 if name!='Cache' else 1
    aa.engine_warm_up_count=32;aa.render_warm_up_count=12;aa.render_warm_up_frames=True
    game=add(u.MoviePipelineGameOverrideSetting);game.cinematic_quality_settings=False;game.use_lod_zero=False;game.texture_streaming=u.MoviePipelineTextureStreamingMethod.NONE
    c=add(u.MoviePipelineConsoleVariableSetting)
    for k,v in {'r.DynamicGlobalIlluminationMethod':1,'r.ReflectionMethod':1,'r.Lumen.DiffuseIndirect.Allow':1,'r.Lumen.Reflections.Allow':1,'r.Lumen.TraceMeshSDFs':1,'r.Shadow.Virtual.Enable':1,'r.ShadowQuality':5,'r.Shadow.MaxResolution':2048,'r.AntiAliasingMethod':2,'r.TemporalAASamples':16,'r.ScreenPercentage':100,'r.Streaming.PoolSize':3800,'r.VolumetricFog':1,'r.VolumetricFog.GridPixelSize':6,'r.VolumetricFog.GridSizeZ':128,'r.VolumetricFog.HistoryWeight':.76,'r.LocalFogVolume.GlobalStartDistance':10,'r.LocalFogVolume.RenderIntoVolumetricFog':1,'r.DepthOfFieldQuality':3,'r.Tonemapper.Sharpen':.12,'r.LumenScene.SurfaceCache.CardCaptureRefreshFraction':.2,'r.Lumen.ScreenProbeGather.Temporal.MaxFramesAccumulated':12}.items():
        c.add_or_update_console_variable(k,float(v))
    if name=='Cache':c.add_or_update_console_variable('r.Lumen.Visualize',5.)
    assert E.save_loaded_asset(cfg,False)
print('FINISH_PRESETS_SAVED')
