"""Save a studio-light alternate of this level for repeatable, same-lens portrait comparison."""
import os
from pathlib import Path
import unreal as u
root='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
# Capture in render_neutral_portrait.py's private project; package-relative camera bindings are preserved.
assert Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==Path(os.environ['OPENING_NEUTRAL_PROJECT']).resolve()
sub=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert sub.load_level(root+'/L_OpeningDream')
colors={'Moving cyan on his cheek':(1.,.96,.91),'Kiln reflection on the fringe':(.83,.87,.94),'Violet back edge':(.83,.85,.90),'Transit reflection in the eyes':(.95,.96,1.)}
for actor in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
 if actor.get_actor_label()=='Transit reflection in the eyes':
  actor.light_component.set_visibility(False);continue
 color=colors.get(actor.get_actor_label())
 if color: actor.light_component.set_light_color(u.LinearColor(*color,1))
assert sub.save_current_level()
e=u.EditorAssetLibrary
preset=root+'/Edit/MRQ_Opening_PortraitReview'
cfg=e.load_asset(preset) if e.does_asset_exist(preset) else e.duplicate_asset(root+'/Edit/MRQ_Opening_Review',preset)
o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
o.use_custom_playback_range=True;o.custom_start_frame=449;o.custom_end_frame=457
o.output_directory=u.DirectoryPath('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/KilnGate/Review/'+os.environ['OPENING_TAKE'])
assert e.save_loaded_asset(cfg,False)
print('NEUTRAL_READY',os.environ['OPENING_TAKE'])
