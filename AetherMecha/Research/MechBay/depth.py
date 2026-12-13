"""Comp-only camera depth. The three beauty presets stay free of extra passes."""
import unreal as u
f='/Game/AetherMecha/Research/MechBay'
e=u.EditorAssetLibrary
cfg=u.load_asset(f+'/MRQ_Depth') if e.does_asset_exist(f+'/MRQ_Depth') else e.duplicate_asset(f+'/MRQ_A',f+'/MRQ_Depth')
d=cfg.find_setting_by_class(u.MoviePipelineDeferredPassBase)
p=u.MoviePipelinePostProcessPass();p.enabled=True;p.material=u.load_asset('/MovieRenderPipeline/Materials/MovieRenderQueue_WorldDepth')
assert p.material
d.additional_post_process_materials=[p]
out=cfg.find_setting_by_class(u.MoviePipelineOutputSetting);out.output_directory=u.DirectoryPath('{project_dir}/Saved/MovieRenders/MechBay/Depth');out.file_name_format='{render_pass}.{frame_number}'
aa=cfg.find_setting_by_class(u.MoviePipelineAntiAliasingSetting);aa.temporal_sample_count=1
assert e.save_loaded_asset(cfg,False)
