from pathlib import Path
import json,gzip,unreal as u
D='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief';E=u.EditorAssetLibrary
path=D+'/A_Rail_LineInsert';a=E.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(D+'/A_Rail_KeeperReport',path)
with gzip.open(Path(__file__).resolve().parents[1]/'Source/Relief/LineInsert.json.gz','rt') as f:tracks=json.load(f)
c=a.controller;c.open_bracket('Acting for the held prop',False)
for b,rows in tracks.items():
 if not (any(s in b for s in ('Arm','Hand','Index','Middle','Ring','Little','Thumb','Chest','Neck','Head'))):continue
 args=(b,[u.Vector(*r[:3]) for r in rows],[u.Quat(*r[3:7]) for r in rows],[u.Vector(*r[7:]) for r in rows],False)
 if not c.set_bone_track_keys(*args):c.add_bone_curve(b,False);assert c.set_bone_track_keys(*args)
c.close_bracket(False);assert E.save_loaded_asset(a,False)
print('EX47 SUCCESS')
