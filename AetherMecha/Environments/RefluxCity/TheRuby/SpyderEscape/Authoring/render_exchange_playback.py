"""Save/restore the map's autoplay setting across a non-default MRQ shot render."""
import os
from pathlib import Path
import unreal as u

state=Path(os.environ['RUNNER_PLAYBACK_STATE'])
restore=os.environ['RUNNER_PLAYBACK_MODE']=='restore'
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert levels.load_level('/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/L_Reflux_PumpExchange')
actors=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
player=next(a for a in actors if a.get_actor_label()=='Play | Lock Nine')
prefs=player.playback_settings
if restore:
    value=state.read_text().strip()=='1'
else:
    state.write_text('1' if prefs.auto_play else '0')
    value=False
if prefs.auto_play!=value:
    player.modify();prefs.auto_play=value;player.set_editor_property('playback_settings',prefs)
    assert levels.save_current_level()
print('LOCK NINE PLAYBACK READY')

