"""MRQ presets for the staged focus pull and the continuous return gaze."""
from pathlib import Path
import unreal as u
folder='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/Edit'
out=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/StationAir')
e=u.EditorAssetLibrary
for shot,first,end in [('PlatformPerformance',1056,1284),('ForestLook',1824,1944)]:
    path=folder+'/MRQ_Opening_'+shot
    cfg=e.load_asset(path) if e.does_asset_exist(path) else e.duplicate_asset(folder+'/MRQ_Opening_Review',path)
    o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
    o.output_directory=u.DirectoryPath(str(out/('Frames'+shot)));o.use_custom_playback_range=True;o.custom_start_frame=first;o.custom_end_frame=end
    aa=cfg.find_setting_by_class(u.MoviePipelineAntiAliasingSetting)
    aa.temporal_sample_count=4;aa.spatial_sample_count=1;aa.engine_warm_up_count=24;aa.render_warm_up_count=8
    if shot=="PlatformPerformance":
        cv=cfg.find_or_add_setting_by_class(u.MoviePipelineConsoleVariableSetting)
        for k,v in [("r.VolumetricFog.GridPixelSize",8),("r.VolumetricFog.GridSizeZ",88),("r.LocalFogVolume.GlobalStartDistance",10),("r.VolumetricFog.HistoryWeight",.70),("r.Shadow.MaxResolution",1024),("r.Streaming.PoolSize",480)]:cv.add_or_update_console_variable(k,float(v))
    assert e.save_loaded_asset(cfg,False)

