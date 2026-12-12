from pathlib import Path
import unreal as u
E=u.EditorAssetLibrary;f='/Game/AetherMecha/Cinematics/DistantSoul/Undergrowth'
root='/mnt/MECHA/AetherMecha/Renders/DistantSoul/Undergrowth'
for setname,source in [('Tunnel','/Game/AetherMecha/Environments/RefluxCity/DreamsTunnel/Performance/MRQ_RefluxScope'),('Forest','/Game/AetherMecha/Environments/Nightwood/Performance/MRQ_Nightwood1080')]:
 for proof in [False]:
  name='MRQ_DistantSoul_'+setname+('Proof' if proof else '')
  path=('/Game/__DistantSoulReview' if proof else f)+'/'+name
  cfg=E.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(source,path)
  out=cfg.find_or_add_setting_by_class(u.MoviePipelineOutputSetting)
  out.output_directory=u.DirectoryPath(('/tmp/ds-undergrowth/Proof' if proof else root+'/Plates')+'/'+setname)
  out.output_resolution=u.IntPoint(960,406) if proof else u.IntPoint(2560,1080);out.output_frame_step=24 if proof else 1
  out.file_name_format='{frame_number}';out.zero_pad_frame_numbers=6
  assert E.save_loaded_asset(cfg,False)
print('DUET_PRESETS')
