"""Use the Night Transit pressure glass on the original leading Azure Gate coach."""
from pathlib import Path
import unreal as u
E=u.EditorAssetLibrary
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
A=u.get_editor_subsystem(u.EditorActorSubsystem)
station='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/AzureGate'
dest='/Game/AetherMecha/Cinematics/RefluxCity/StoryCut'
assert L.load_level(station+'/L_OpeningDream_AzureGate')
car=next(a for a in A.get_all_level_actors() if a.get_actor_label()=='Azure Gate local')
mesh=car.static_mesh_component
slot=mesh.get_material_index('Windshield')
glass=E.load_asset('/Game/AetherMecha/Cinematics/RefluxCity/NightTransit/M_NightPressureGlass')
assert glass and slot>=0
car.modify();mesh.modify();mesh.set_material(slot,glass)
assert L.save_current_level()
key=dest+'/MRQ_StationGlass'
preset=E.load_asset(key) if E.does_asset_exist(key) else E.duplicate_asset(station+'/MRQ_Platform',key)
output=preset.find_setting_by_class(u.MoviePipelineOutputSetting)
output.output_directory=u.DirectoryPath(str(Path(__file__).resolve().parents[1]/'Pickups/Glass'))
output.output_resolution=u.IntPoint(3840,1608)
output.use_custom_playback_range=True;output.custom_start_frame=966;output.custom_end_frame=1284
assert E.save_loaded_asset(preset,False)
print('BUBBLE GLASS READY',mesh.get_material(slot).get_path_name())
