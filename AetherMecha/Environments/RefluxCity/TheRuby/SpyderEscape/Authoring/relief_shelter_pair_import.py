"""Build the standalone performance takes on the existing survivors' native skeletons."""
from pathlib import Path
import gzip,json,unreal as u
from relief_shelter_pairs import MARKS,START,END,WOMEN
from relief_vroid_cast import D
E=u.EditorAssetLibrary
src=Path(__file__).resolve().parents[1]/'Source/Relief'
for i in MARKS:
    name='RefugePair'+str(i);dest=D+'/A_LockNine_'+name
    an=E.load_asset(dest) if E.does_asset_exist(dest) else E.duplicate_asset(D+('/A_ExchangeShift_' if i in WOMEN else '/A_RefugeShift')+str(i),dest)
    c=an.controller;c.open_bracket('Refuge partners',False)
    c.remove_all_bone_tracks(False);c.set_number_of_frames(u.FrameNumber(END-START-1),False)
    with gzip.open(src/(name+'.json.gz'),'rt') as stream:tracks=json.load(stream)
    for bone,rows in tracks.items():
        c.add_bone_curve(bone,False)
        assert c.set_bone_track_keys(bone,[u.Vector(*r[:3]) for r in rows],
            [u.Quat(*r[3:7]) for r in rows],[u.Vector(*r[7:]) for r in rows],False),bone
    c.close_bracket(False);assert E.save_loaded_asset(an,False)

