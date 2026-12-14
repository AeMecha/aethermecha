"""Resume the MRQ job at a whole camera cut, leaving the existing render preset intact."""

import unreal as u
from pathlib import Path
import gc

G = "/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Nightglass"
E = u.EditorAssetLibrary
folder = (
    Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
    / "MovieRenders/LockNight"
)
begin = int((folder / "Resume.frame").read_text())
assert begin in (585, 630, 707, 779, 1022, 1097)
dst = G + "/MRQ_FromCut"
cfg = (
    E.load_asset(dst)
    if E.does_asset_exist(dst)
    else E.duplicate_asset(G + "/MRQ_Exchange", dst)
)
out = cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
assert out.custom_end_frame == 1705 and out.output_frame_step == 1
out.custom_start_frame = begin
assert E.save_loaded_asset(cfg, False)
gc.collect()
print("NINE_READY restart", begin)
