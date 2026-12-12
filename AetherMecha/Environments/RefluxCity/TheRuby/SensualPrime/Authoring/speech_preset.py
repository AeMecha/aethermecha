from pathlib import Path
import unreal as u,json
b='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/Edit/MRQ_SensualPrime';e=u.EditorAssetLibrary
cfg=e.load_asset(b+'Speech') if e.does_asset_exist(b+'Speech') else e.duplicate_asset(b+'1080',b+'Speech')
out=cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
out.use_custom_playback_range=True;out.custom_start_frame=0;out.custom_end_frame=1542
out.output_directory=u.DirectoryPath('/tmp/rubyprime/Performance1080')
assert e.save_loaded_asset(cfg,False)
