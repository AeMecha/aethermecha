from pathlib import Path
import unreal as u
folder='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/Edit';E=u.EditorAssetLibrary
out=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/BoardingBay')
for name,base in [('Proof','Proof'),('Review','Review'),('CleanTail','CleanTail'),('PlatformPerformance','PlatformPerformance'),('ForestLook','ForestLook'),('CityStill','CityStill'),('CityTitle','CityTitle'),('Loader','PlatformPerformance'),('Final','Final')]:
 path=folder+'/MRQ_Lantern_'+name;cfg=E.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(folder+'/MRQ_Opening_'+base,path)
 o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting);o.output_directory=u.DirectoryPath(str(out/('Frames'+name)))
 if name=='Loader':
  o.use_custom_playback_range=True;o.custom_start_frame=630;o.custom_end_frame=984
 assert E.save_loaded_asset(cfg,False)
