from pathlib import Path
import sys,os
a=Path(__file__).resolve().parent;sys.path.insert(0,str(a))
import unreal as u
src=a.parent/'Source/Relief';dst='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief'
task=u.AssetImportTask();task.filename=str(src/'T_Rail_IssuedColor.png');task.destination_name='T_Rail_IssuedColor';task.destination_path=dst;task.automated=task.replace_existing=task.save=True
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
assert u.EditorAssetLibrary.does_asset_exist(dst+'/T_Rail_IssuedColor')
os.environ['SWARM_PICKUPS']='1'
for script in ['relief_vroid_import.py','relief_effects_import.py']:
 exec(compile((a/script).read_text(),str(a/script),'exec'),{'__file__':str(a/script),'__name__':'__main__'})
print('EX47 SUCCESS')

